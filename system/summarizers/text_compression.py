#!/usr/bin/env python3
"""
テキスト圧縮ツール

パープレキシティまたは非冗長性に基づいてテキストを圧縮
"""

import argparse
import sys
from pathlib import Path
from typing import List, Dict, Any, Optional

# 設定ファイルからの手法設定読み込み
try:
    from .compression_config import get_compression_methods, get_available_methods, get_method_config, ensure_server_running
except ImportError:
    # 直接実行時の場合
    from compression_config import get_compression_methods, get_available_methods, get_method_config, ensure_server_running


def compress_by_threshold(
    sentences: List[Dict[str, Any]], 
    score_key: str, 
    threshold: float
) -> Dict[str, Any]:
    """閾値ベースでテキストを圧縮
    
    Args:
        sentences: 文とスコアのリスト
        score_key: スコアのキー名
        threshold: 閾値（0.0-1.0、この値以上の文を保持）
        
    Returns:
        dict: 圧縮結果と統計情報
    """
    total_sentences = len(sentences)
    kept_sentences = []
    removed_sentences = []
    
    for sentence_data in sentences:
        sentence = sentence_data['sentence']
        score = sentence_data[score_key]
        
        # 統一された品質スコア（高い方が良い）
        if score >= threshold:
            kept_sentences.append(sentence)
        else:
            removed_sentences.append({
                'sentence': sentence,
                score_key: score
            })
    
    # 圧縮テキスト作成
    compressed_text = ''.join(kept_sentences)
    
    # 統計情報
    original_length = sum(len(s['sentence']) for s in sentences)
    compressed_length = len(compressed_text)
    actual_ratio = compressed_length / original_length if original_length > 0 else 0
    
    return {
        'compressed_text': compressed_text,
        'original_sentences': total_sentences,
        'kept_sentences': len(kept_sentences),
        'removed_sentences': len(removed_sentences),
        'compression_ratio': actual_ratio,
        'removed_details': removed_sentences
    }


def compress_by_ratio(
    sentences: List[Dict[str, Any]], 
    score_key: str, 
    target_ratio: float
) -> Dict[str, Any]:
    """圧縮率ベースでテキストを圧縮（動的閾値調整）
    
    Args:
        sentences: 文とスコアのリスト
        score_key: スコアのキー名
        target_ratio: 目標圧縮率（0.0-1.0）
        
    Returns:
        dict: 圧縮結果と統計情報
    """
    if not sentences:
        return {
            'compressed_text': '',
            'original_sentences': 0,
            'kept_sentences': 0,
            'removed_sentences': 0,
            'compression_ratio': 0,
            'removed_details': []
        }
    
    # 目標文字数計算
    original_length = sum(len(s['sentence']) for s in sentences)
    target_length = int(original_length * target_ratio)
    
    # スコアでソート（高い方から降順）
    sorted_sentences = sorted(sentences, key=lambda x: x[score_key], reverse=True)
    
    # 累積文字数で保持する文を決定
    cumulative_length = 0
    kept_sentences = []
    threshold_score = None
    
    for sentence_data in sorted_sentences:
        sentence_length = len(sentence_data['sentence'])
        if cumulative_length + sentence_length <= target_length:
            kept_sentences.append(sentence_data['sentence'])
            cumulative_length += sentence_length
            threshold_score = sentence_data[score_key]
        else:
            # 目標文字数に達した
            break
    
    # 削除された文を特定
    kept_set = set(kept_sentences)
    removed_sentences = [
        {'sentence': s['sentence'], score_key: s[score_key]}
        for s in sentences if s['sentence'] not in kept_set
    ]
    
    # 圧縮テキスト作成（元の順序を維持）
    compressed_text = ''.join([s['sentence'] for s in sentences if s['sentence'] in kept_set])
    
    # 統計情報
    actual_ratio = cumulative_length / original_length if original_length > 0 else 0
    
    return {
        'compressed_text': compressed_text,
        'original_sentences': len(sentences),
        'kept_sentences': len(kept_sentences),
        'removed_sentences': len(removed_sentences),
        'compression_ratio': actual_ratio,
        'removed_details': removed_sentences,
        'dynamic_threshold': threshold_score
    }


def compress_text(
    text: str,
    method: str,
    threshold: Optional[float] = None,
    ratio: Optional[float] = None
) -> Dict[str, Any]:
    """指定方法でテキストを圧縮
    
    Args:
        text: 元テキスト
        method: 計算方法 ('perplexity' or 'redundancy')
        threshold: 閾値（指定時）
        ratio: 圧縮率（指定時）
        
    Returns:
        dict: 圧縮結果と統計情報
    """
    # サーバーが起動していることを確認（必要に応じて自動起動）
    ensure_server_running(method)
    
    # 手法設定の取得
    config = get_method_config(method)
    
    # 計算実行
    sentences = config["calculate_func"](text)
    score_key = config["score_key"]
    
    # 閾値または圧縮率で処理
    if threshold is not None:
        return compress_by_threshold(sentences, score_key, threshold)
    elif ratio is not None:
        return compress_by_ratio(sentences, score_key, ratio)
    else:
        raise ValueError("Either threshold or ratio must be specified")


def main():
    """メイン実行関数"""
    parser = argparse.ArgumentParser(
        description='テキスト圧縮ツール',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  # パープレキシティ閾値指定
  python text_compression.py --method perplexity --threshold 150.0 --input article.md
  
  # 非冗長性閾値指定
  python text_compression.py --method redundancy --threshold 0.3 --input article.md
  
  # 圧縮率指定（50%に圧縮）
  python text_compression.py --method perplexity --ratio 0.5 --input article.md
  
  # パイプライン使用
  cat article.md | python text_compression.py --method redundancy --ratio 0.3
        """
    )
    
    parser.add_argument(
        '--method', '-m',
        type=str,
        required=True,
        choices=get_available_methods(),
        help='計算方法（必須）'
    )
    
    parser.add_argument(
        '--threshold', '-t',
        type=float,
        help='スコア閾値（--ratioと排他）'
    )
    
    parser.add_argument(
        '--ratio', '-r',
        type=float,
        help='目標圧縮率 0.0-1.0（--thresholdと排他）'
    )
    
    parser.add_argument(
        '--input', '-i',
        type=str,
        help='入力ファイル（指定なしで標準入力）'
    )
    
    parser.add_argument(
        '--output', '-o',
        type=str,
        help='出力ファイル（指定なしで標準出力）'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='詳細情報を表示'
    )
    
    args = parser.parse_args()
    
    # 引数検証
    if args.threshold is None and args.ratio is None:
        print("Error: Either --threshold or --ratio is required", file=sys.stderr)
        sys.exit(1)
    elif args.threshold is not None and args.ratio is not None:
        print("Error: Cannot specify both --threshold and --ratio", file=sys.stderr)
        sys.exit(1)
    
    if args.ratio is not None and (args.ratio <= 0 or args.ratio > 1):
        print("Error: --ratio must be between 0.0 and 1.0", file=sys.stderr)
        sys.exit(1)
    
    try:
        # 入力テキスト取得
        if args.input:
            input_path = Path(args.input)
            if not input_path.exists():
                print(f"Error: Input file not found: {args.input}", file=sys.stderr)
                sys.exit(1)
            text = input_path.read_text(encoding='utf-8')
        else:
            text = sys.stdin.read()
        
        if not text.strip():
            print("Error: No input text provided", file=sys.stderr)
            sys.exit(1)
        
        # 圧縮実行
        result = compress_text(text, args.method, args.threshold, args.ratio)
        
        # 結果出力
        if args.output:
            output_path = Path(args.output)
            output_path.write_text(result['compressed_text'], encoding='utf-8')
            if args.verbose:
                print(f"Compressed text written to: {args.output}")
        else:
            print(result['compressed_text'], end='')
        
        # 統計情報表示（--verbose時）
        if args.verbose:
            print(f"\n--- Compression Statistics ---", file=sys.stderr)
            print(f"Method: {args.method}", file=sys.stderr)
            if args.threshold is not None:
                print(f"Threshold: {args.threshold}", file=sys.stderr)
            if args.ratio is not None:
                print(f"Target ratio: {args.ratio:.1%}", file=sys.stderr)
                if 'dynamic_threshold' in result:
                    print(f"Dynamic threshold: {result['dynamic_threshold']:.2f}", file=sys.stderr)
            print(f"Original sentences: {result['original_sentences']}", file=sys.stderr)
            print(f"Kept sentences: {result['kept_sentences']}", file=sys.stderr)
            print(f"Removed sentences: {result['removed_sentences']}", file=sys.stderr)
            print(f"Actual compression ratio: {result['compression_ratio']:.1%}", file=sys.stderr)
            
            if result['removed_details'] and args.verbose:
                print(f"\n--- Removed Sentences (top 5) ---", file=sys.stderr)
                for i, removed in enumerate(result['removed_details'][:5], 1):
                    config = get_method_config(args.method)
                    score_type = config["score_key"]
                    score_value = removed.get(score_type, 0)
                    print(f"{i}. [{score_type}: {score_value:.3f}] {removed['sentence'][:80]}...", file=sys.stderr)
    
    except KeyboardInterrupt:
        print("\nInterrupted", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()