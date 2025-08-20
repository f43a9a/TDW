"""
重要度計算機能
"""

import requests
import logging
from typing import Optional, List, Dict

logger = logging.getLogger(__name__)

DEFAULT_IMPORTANCE_SERVER_URL = "http://localhost:8084"

def is_server_running(server_url: str = DEFAULT_IMPORTANCE_SERVER_URL) -> bool:
    """重要度分析サーバーが起動しているかチェック"""
    try:
        response = requests.get(f"{server_url}/health", timeout=5)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False

def calculate_importance(text: str, server_url: str = DEFAULT_IMPORTANCE_SERVER_URL) -> dict:
    """
    テキストの重要度を計算
    
    Args:
        text: 評価対象テキスト
        server_url: 重要度分析サーバーのURL
        
    Returns:
        dict: 重要度分析結果
        
    Raises:
        RuntimeError: サーバーが利用できない場合
        ValueError: 無効なテキストの場合
    """
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")
    
    if not is_server_running(server_url):
        raise RuntimeError(f"Importance server not available at {server_url}")
    
    try:
        response = requests.post(
            f"{server_url}/calculate",
            json={"text": text},
            timeout=30
        )
        response.raise_for_status()
        
        return response.json()
        
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Failed to calculate importance: {e}") from e

def calculate_sentence_importance(text: str, server_url: str = DEFAULT_IMPORTANCE_SERVER_URL) -> list[dict]:
    """
    文章を文単位に分割して重要度を計算
    
    Args:
        text: 評価対象テキスト
        server_url: 重要度分析サーバーのURL
        
    Returns:
        list[dict]: 各文の情報 [{"sentence": str, "importance": float, "redundancy": float, "index": int}, ...]
                   redundancyは非冗長性スコア（importanceと同じ値）
    """
    result = calculate_importance(text, server_url)
    return result.get("sentences", [])

def extract_important_sentences(text: str, threshold: float = 0.5, server_url: str = DEFAULT_IMPORTANCE_SERVER_URL) -> list[str]:
    """
    重要度の高い文章を抽出
    
    Args:
        text: 評価対象テキスト
        threshold: 重要度の閾値（この値以上の文章を抽出）
        server_url: 重要度分析サーバーのURL
        
    Returns:
        list[str]: 重要度の高い文章のリスト
    """
    result = calculate_importance(text, server_url)
    
    important_sentences = [
        item["sentence"] 
        for item in result.get("sentences", [])
        if item["importance"] >= threshold
    ]
    
    return important_sentences

def extract_top_sentences(text: str, n: int = 3, server_url: str = DEFAULT_IMPORTANCE_SERVER_URL) -> list[dict]:
    """
    重要度上位N文を取得
    
    Args:
        text: 評価対象テキスト
        n: 取得する文数
        server_url: 重要度分析サーバーのURL
        
    Returns:
        list[dict]: 重要度上位の文章情報
    """
    result = calculate_importance(text, server_url)
    sentences = result.get("sentences", [])
    
    # すでに重要度順でソートされているので上位N件を返す
    return sentences[:n]

def evaluate_importance(average_importance: float, threshold: float) -> bool:
    """
    平均重要度がPASS基準を満たすかチェック
    
    Args:
        average_importance: 平均重要度
        threshold: PASS基準値（この値以上でPASS）
        
    Returns:
        bool: True=PASS, False=FAIL
    """
    return average_importance >= threshold


# 類似度計算機能

def calculate_similarity(text1: str, text2: str, server_url: str = DEFAULT_IMPORTANCE_SERVER_URL) -> dict:
    """
    2つのテキスト間の類似度を計算
    
    Args:
        text1: 比較テキスト1
        text2: 比較テキスト2
        server_url: sentence-transformersサーバーのURL
        
    Returns:
        dict: 類似度分析結果
        
    Raises:
        RuntimeError: サーバーが利用できない場合
        ValueError: 無効なテキストの場合
    """
    if not text1 or not text1.strip() or not text2 or not text2.strip():
        raise ValueError("Both texts must be non-empty")
    
    if not is_server_running(server_url):
        raise RuntimeError(f"Sentence transformers server not available at {server_url}")
    
    try:
        response = requests.post(
            f"{server_url}/similarity",
            json={"text1": text1, "text2": text2},
            timeout=30
        )
        response.raise_for_status()
        
        return response.json()
        
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Failed to calculate similarity: {e}") from e

