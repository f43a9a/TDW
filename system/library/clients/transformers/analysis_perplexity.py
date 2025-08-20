"""
パープレキシティ分析計算ロジック

transformersを使用したパープレキシティベースの文章品質分析
"""

import torch
from typing import List, Dict, Any

def calculate_perplexity_analysis(text: str, model, tokenizer) -> Dict[str, Any]:
    """textから完全なパープレキシティ分析を実行"""
    # text_utilsの標準関数を使用
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '../../utils'))
    from text_utils import extract_sentences
    
    sentences = extract_sentences(text)
    perplexity_scores = _calculate_perplexity_scores(sentences, model, tokenizer)
    quality_scores = _perplexity_to_quality(perplexity_scores)
    
    # 文ごとの結果作成
    sentence_results = [
        {
            "sentence": sentences[i], 
            "perplexity": perplexity_scores[i], 
            "quality": quality_scores[i],  # 新しい品質スコア追加
            "index": i
        }
        for i in range(len(sentences))
    ]
    
    return {
        "sentences": sentence_results,
        "sentence_count": len(sentences),
        "average_perplexity": float(sum(perplexity_scores) / len(perplexity_scores)) if perplexity_scores else 0.0,
        "average_quality": float(sum(quality_scores) / len(quality_scores)) if quality_scores else 0.0,
        "text_length": len(text)
    }

def _calculate_perplexity_scores(sentences: List[str], model, tokenizer) -> List[float]:
    """
    文章リストのパープレキシティスコアを計算
    
    パープレキシティの定義：言語モデルが予測困難な程度
    - 高パープレキシティ：不自然・予測困難
    - 低パープレキシティ：自然・予測容易
    """
    if not model or not tokenizer:
        raise RuntimeError("Model or tokenizer not loaded")
    
    if len(sentences) == 0:
        return []
    
    perplexity_scores = []
    
    for sentence in sentences:
        if not sentence.strip():
            perplexity_scores.append(float('inf'))  # 空文は最大パープレキシティ
            continue
            
        try:
            # テキストをトークン化
            inputs = tokenizer(sentence, return_tensors="pt", truncation=True, max_length=1024)
            
            with torch.no_grad():
                outputs = model(**inputs, labels=inputs["input_ids"])
                loss = outputs.loss
                perplexity = torch.exp(loss).item()
                
            perplexity_scores.append(float(perplexity))
            
        except Exception as e:
            # エラー時は高いパープレキシティを設定
            perplexity_scores.append(1000.0)
    
    return perplexity_scores


def _perplexity_to_quality(perplexity_scores: List[float], max_perplexity: float = 1000.0) -> List[float]:
    """
    パープレキシティスコアを品質スコア（0-1、高い方が良い）に変換
    
    Args:
        perplexity_scores: パープレキシティスコアのリスト
        max_perplexity: 上限値（この値以上は品質0として扱う）
        
    Returns:
        List[float]: 品質スコアのリスト（0.0-1.0、高い方が良い）
    """
    if not perplexity_scores:
        return []
    
    quality_scores = []
    for perplexity in perplexity_scores:
        # 無限大やNaNの処理
        if perplexity == float('inf') or perplexity != perplexity:  # NaN check
            quality_scores.append(0.0)
            continue
        
        # 上限クリッピング
        clipped_perplexity = min(perplexity, max_perplexity)
        
        # 品質スコアに変換（1000 → 0.0, 1 → 1.0）
        quality = (max_perplexity - clipped_perplexity) / (max_perplexity - 1.0)
        quality = max(0.0, min(1.0, quality))  # 0-1範囲に正規化
        
        quality_scores.append(quality)
    
    return quality_scores