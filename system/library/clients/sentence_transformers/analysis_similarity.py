"""
類似度分析計算ロジック

sentence-transformersを使用したテキスト間類似度計算
analysis_redundancy.pyと同じ構造：単一責任の原則に従う
"""

import numpy as np
from typing import Dict, Any


def calculate_similarity_analysis(text1: str, text2: str, sentence_model, spacy_model) -> Dict[str, Any]:
    """2つのテキスト間の類似度分析を実行"""
    if not sentence_model:
        raise RuntimeError("Sentence model not loaded")
    
    if not text1.strip() or not text2.strip():
        return {
            "similarity": 0.0,
            "text1_length": len(text1) if text1 else 0,
            "text2_length": len(text2) if text2 else 0,
            "analysis": "Empty text provided"
        }
    
    # 類似度計算
    similarity_score = _calculate_similarity_score(text1, text2, sentence_model)
    
    return {
        "similarity": similarity_score,
        "text1_length": len(text1),
        "text2_length": len(text2),
        "analysis": f"Cosine similarity: {similarity_score:.3f}"
    }


def _calculate_similarity_score(text1: str, text2: str, sentence_model) -> float:
    """
    2つのテキストの類似度スコアを計算
    
    類似度の定義：コサイン類似度（ベクトル空間での角度）
    - 高類似度：意味的に近い（1.0に近い）
    - 低類似度：意味的に遠い（0.0に近い）
    """
    if not sentence_model:
        raise RuntimeError("Sentence model not loaded")
    
    if not text1.strip() or not text2.strip():
        return 0.0
    
    # 両テキストをエンコード
    embedding1 = sentence_model.encode(text1)
    embedding2 = sentence_model.encode(text2)
    
    # コサイン類似度計算
    similarity = np.dot(embedding1, embedding2) / (
        np.linalg.norm(embedding1) * np.linalg.norm(embedding2)
    )
    
    return float(similarity)