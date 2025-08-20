"""
重要度分析計算ロジック

sentence-transformersを使用した非冗長性ベースの重要度計算
"""

import numpy as np
from typing import List, Dict, Any


def calculate_importance_analysis(text: str, sentence_model, spacy_model) -> Dict[str, Any]:
    """textから完全な重要度分析を実行"""
    # text_utilsの標準関数を使用
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '../../utils'))
    from text_utils import extract_sentences
    
    sentences = extract_sentences(text)
    importance_scores = _calculate_importance_scores(sentences, sentence_model)
    
    # 重要度順でソート
    sentence_importance = [
        {
            "sentence": sentences[i], 
            "importance": importance_scores[i], 
            "redundancy": importance_scores[i],  # 非冗長性スコア（importanceと同じ値）
            "index": i
        }
        for i in range(len(sentences))
    ]
    sentence_importance.sort(key=lambda x: x["importance"], reverse=True)
    
    return {
        "sentences": sentence_importance,
        "sentence_count": len(sentences),
        "average_importance": float(sum(importance_scores) / len(importance_scores)) if importance_scores else 0.0,
        "average_redundancy": float(sum(importance_scores) / len(importance_scores)) if importance_scores else 0.0,
        "text_length": len(text)
    }

def _calculate_importance_scores(sentences: List[str], sentence_model) -> List[float]:
    """
    文章リストの重要度スコアを計算
    
    重要度の定義：非冗長性（その文を省いた時の意味変化の大きさ）
    - 高重要度：省くと全体の意味が大きく変わる
    - 低重要度：省いても全体の意味があまり変わらない（冗長）
    """
    if not sentence_model:
        raise RuntimeError("Sentence model not loaded")
    
    if len(sentences) == 0:
        return []
    
    if len(sentences) == 1:
        return [1.0]  # 単一文の場合は最大重要度
    
    # 文章をエンコード
    embeddings = sentence_model.encode(sentences)
    
    # 全文結合のエンベディング（基準）
    full_text = " ".join(sentences)
    full_embedding = sentence_model.encode(full_text)
    
    # 各文の重要度を計算（その文を除いた時の意味変化）
    importance_scores = []
    
    for i in range(len(sentences)):
        # i番目の文を除いた文章を作成
        remaining_sentences = sentences[:i] + sentences[i+1:]
        
        if remaining_sentences:
            # 残りの文章のエンベディング
            remaining_text = " ".join(remaining_sentences)
            remaining_embedding = sentence_model.encode(remaining_text)
            
            # 全体との類似度（コサイン類似度）
            similarity = np.dot(full_embedding, remaining_embedding) / (
                np.linalg.norm(full_embedding) * np.linalg.norm(remaining_embedding)
            )
            
            # 意味変化 = 1 - 類似度（類似度が低いほど意味変化が大きい）
            importance = 1.0 - similarity
        else:
            # この文しかない場合は最大重要度
            importance = 1.0
            
        importance_scores.append(float(importance))
    
    # 0-1の範囲に正規化
    if len(importance_scores) > 1 and max(importance_scores) > min(importance_scores):
        min_score = min(importance_scores)
        max_score = max(importance_scores)
        importance_scores = [
            (score - min_score) / (max_score - min_score) 
            for score in importance_scores
        ]
    elif len(importance_scores) > 1:
        # 全て同じスコアの場合は中間値
        importance_scores = [0.5] * len(importance_scores)
    
    return importance_scores