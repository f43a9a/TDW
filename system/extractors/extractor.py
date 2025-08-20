#!/usr/bin/env python3
"""抽出型要約ツール

既存ドキュメントからスキーマのexampleと類似した部分を抽出し、
スキーマフィールドを自動充填するTDWの抽出型要約システム
"""

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

# 各モジュールをインポート
try:
    from .document_analyzer import extract_document_sentences
    from .schema_parser import extract_schema_examples, get_required_fields
    from .schema_populator import populate_schema, save_populated_schema, validate_populated_schema
    from .similarity_matcher import calculate_overall_match_quality, check_similarity_server, find_best_matches
except ImportError as e:
    raise ImportError(f"Failed to import required modules: {e}. Make sure you're running from the correct directory.") from e


def _validate_extraction_prerequisites(schema_path: str, document_path: str, verbose: bool) -> Tuple[Dict[str, List[str]], List[str], List[str]]:
    """抽出の前提条件を検証し、必要なデータを準備

    Args:
        schema_path: スキーマファイルのパス
        document_path: 文書ファイルのパス
        verbose: 詳細出力フラグ

    Returns:
        Tuple[schema_examples, required_fields, document_sentences]

    Raises:
        RuntimeError: サーバーが利用できない
        ValueError: 必要なデータが見つからない
    """
    # 1. サーバー起動確認
    if not check_similarity_server():
        raise RuntimeError(
            "sentence_transformers_server is not running.\n"
            "Please start it with: python system/server/sentence_transformers_server.py"
        )

    if verbose:
        print("✓ sentence_transformers_server is running")

    # 2. スキーマ解析
    if verbose:
        print("Extracting schema examples...")

    schema_examples = extract_schema_examples(schema_path)
    required_fields = get_required_fields(schema_path)

    if not schema_examples:
        raise ValueError(f"No examples found in schema: {schema_path}")

    if verbose:
        print(f"✓ Found examples for {len(schema_examples)} fields")
        print(f"✓ Required fields: {len(required_fields)}")

    # 3. 文書解析
    if verbose:
        print("Analyzing document...")

    document_sentences = extract_document_sentences(document_path)

    if not document_sentences:
        raise ValueError(f"No sentences found in document: {document_path}")

    if verbose:
        print(f"✓ Extracted {len(document_sentences)} sentences")

    return schema_examples, required_fields, document_sentences


def _perform_extraction_core(document_sentences: List[str], schema_examples: Dict[str, List[str]],
                           schema_path: str, threshold: float, max_matches: int, verbose: bool) -> Tuple[Dict[str, List[Dict[str, Any]]], Dict[str, Any]]:
    """類似度マッチングとスキーマ充填のコア処理

    Args:
        document_sentences: 文書から抽出された文のリスト
        schema_examples: スキーマのexample情報
        schema_path: スキーマファイルのパス
        threshold: 類似度閾値
        max_matches: フィールドあたりの最大マッチ数
        verbose: 詳細出力フラグ

    Returns:
        Tuple[field_matches, populated_data]
    """
    # 4. 類似度マッチング
    if verbose:
        print("Performing similarity matching...")

    field_matches = find_best_matches(
        document_sentences=document_sentences,
        schema_examples=schema_examples,
        threshold=threshold,
        max_matches_per_field=max_matches
    )

    if verbose:
        print(f"✓ Found matches for {len(field_matches)} fields")
        for field_name, matches in field_matches.items():
            if matches:
                best_similarity = matches[0]['similarity']
                print(f"  {field_name}: {len(matches)} matches (best: {best_similarity:.3f})")

    # 5. スキーマ充填
    if verbose:
        print("Populating schema...")

    populated_data = populate_schema(
        schema_path=schema_path,
        field_matches=field_matches,
        match_selection='best'
    )

    return field_matches, populated_data


def _process_extraction_results(populated_data: Dict[str, Any], field_matches: Dict[str, List[Dict[str, Any]]],
                              schema_path: str, output_path: str, verbose: bool) -> Tuple[Dict[str, Any], Dict[str, float]]:
    """結果の検証、保存、メトリクス計算

    Args:
        populated_data: 充填されたスキーマデータ
        field_matches: マッチング結果
        schema_path: 元スキーマファイルのパス
        output_path: 出力ファイルのパス
        verbose: 詳細出力フラグ

    Returns:
        Tuple[validation_result, match_quality]
    """
    # 6. 品質検証
    if verbose:
        print("Validating results...")

    validation_result = validate_populated_schema(populated_data, schema_path)

    if verbose:
        print(f"✓ Validation: {'PASS' if validation_result['is_valid'] else 'FAIL'}")
        for error in validation_result.get('errors', []):
            print(f"  Error: {error}")
        for warning in validation_result.get('warnings', []):
            print(f"  Warning: {warning}")

    # 7. 出力保存
    if verbose:
        print(f"Saving results to {output_path}...")

    save_populated_schema(
        populated_data=populated_data,
        output_path=output_path,
        include_metadata=True
    )

    # 8. 品質メトリクス計算
    match_quality = calculate_overall_match_quality(field_matches)

    if verbose:
        print("✓ Extraction completed successfully")
        print("Quality metrics:")
        print(f"  Average similarity: {match_quality['average_similarity']:.3f}")
        print(f"  Coverage ratio: {match_quality['coverage_ratio']:.3f}")

    return validation_result, match_quality


def extract_to_schema(document_path: str, schema_path: str, output_path: str,
                     threshold: float = 0.6, max_matches: int = 3,
                     verbose: bool = False) -> Dict[str, Any]:
    """メイン抽出機能：文書からスキーマを自動充填

    Args:
        document_path: 入力文書ファイルのパス
        schema_path: スキーマファイルのパス
        output_path: 出力ファイルのパス
        threshold: 類似度閾値（0.0-1.0）
        max_matches: フィールドあたりの最大マッチ数
        verbose: 詳細情報の表示

    Returns:
        Dict[str, Any]: 抽出結果と品質メトリクス

    Raises:
        FileNotFoundError: ファイルが見つからない
        RuntimeError: サーバーが利用できない
        ValueError: 無効なパラメータ
    """
    # 開始メッセージ
    if verbose:
        print(f"Starting extraction from {document_path} to {output_path}")

    # フェーズ1: 検証・準備
    schema_examples, required_fields, document_sentences = _validate_extraction_prerequisites(
        schema_path, document_path, verbose
    )

    # フェーズ2: コア処理（マッチング・充填）
    field_matches, populated_data = _perform_extraction_core(
        document_sentences, schema_examples, schema_path,
        threshold, max_matches, verbose
    )

    # フェーズ3: 結果処理（検証・保存・メトリクス）
    validation_result, match_quality = _process_extraction_results(
        populated_data, field_matches, schema_path, output_path, verbose
    )

    # 結果返却
    return {
        'success': True,
        'output_path': output_path,
        'field_matches': field_matches,
        'populated_data': populated_data,
        'validation_result': validation_result,
        'quality_metrics': match_quality
    }


def main() -> int:
    """CLIメイン実行関数"""
    parser = argparse.ArgumentParser(
        description='抽出型要約ツール - 文書からスキーマを自動充填',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  # 基本的な抽出
  python extractor.py --document novel.md --schema character_schema.yaml --output character.yaml

  # 類似度閾値を調整
  python extractor.py --document novel.md --schema character_schema.yaml --output character.yaml --threshold 0.7

  # 詳細出力で実行
  python extractor.py --document novel.md --schema character_schema.yaml --output character.yaml --verbose

  # より多くのマッチ候補を取得
  python extractor.py --document novel.md --schema character_schema.yaml --output character.yaml --max-matches 5

必要な環境:
  - sentence_transformers_server.py が起動している必要があります
  - python system/server/sentence_transformers_server.py
        """
    )

    parser.add_argument(
        '--document', '-d',
        required=True,
        help='入力文書ファイルのパス (.md, .txt, .yaml)'
    )

    parser.add_argument(
        '--schema', '-s',
        required=True,
        help='スキーマファイルのパス (.yaml)'
    )

    parser.add_argument(
        '--output', '-o',
        required=True,
        help='出力ファイルのパス (.yaml)'
    )

    parser.add_argument(
        '--threshold', '-t',
        type=float,
        default=0.6,
        help='類似度閾値 (0.0-1.0, デフォルト: 0.6)'
    )

    parser.add_argument(
        '--max-matches', '-m',
        type=int,
        default=3,
        help='フィールドあたりの最大マッチ数 (デフォルト: 3)'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='詳細情報を表示'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='実際の処理は行わず、計画のみ表示'
    )

    args = parser.parse_args()

    # パラメータ検証
    if not (0.0 <= args.threshold <= 1.0):
        raise ValueError("threshold must be between 0.0 and 1.0")

    if args.max_matches < 1:
        raise ValueError("max-matches must be at least 1")

    # ファイル存在確認
    document_path = Path(args.document)
    schema_path = Path(args.schema)

    if not document_path.exists():
        raise FileNotFoundError(f"Document file not found: {document_path}")

    if not schema_path.exists():
        raise FileNotFoundError(f"Schema file not found: {schema_path}")

    # Dry run モード
    if args.dry_run:
        print("=== DRY RUN MODE ===")
        print(f"Document: {document_path}")
        print(f"Schema: {schema_path}")
        print(f"Output: {args.output}")
        print(f"Threshold: {args.threshold}")
        print(f"Max matches: {args.max_matches}")
        print("No actual processing will be performed.")
        return 0

    # メイン処理実行
    try:
        result = extract_to_schema(
            document_path=str(document_path),
            schema_path=str(schema_path),
            output_path=args.output,
            threshold=args.threshold,
            max_matches=args.max_matches,
            verbose=args.verbose
        )

        # 結果サマリー出力
        if not args.verbose:
            print(f"✓ Extraction completed: {args.output}")
            quality = result['quality_metrics']
            print(f"Quality: similarity={quality['average_similarity']:.3f}, "
                  f"coverage={quality['coverage_ratio']:.3f}")

        return 0

    except KeyboardInterrupt:
        print("\nInterrupted by user", file=sys.stderr)
        return 1

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())
