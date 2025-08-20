"""
パープレキシティ計算機能
"""

import requests
import logging
from typing import Optional

logger = logging.getLogger(__name__)

DEFAULT_TRANSFORMERS_SERVER_URL = "http://localhost:8081"
# デフォルト閾値は設定しない - 具体的なテストで指定

def is_server_running(server_url: str) -> bool:
    """指定されたサーバーが起動しているかチェック"""
    try:
        response = requests.get(f"{server_url}/health", timeout=5)
        return response.status_code == 200
    except requests.exceptions.RequestException:
        return False

def calculate_perplexity(text: str, server_url: str = DEFAULT_TRANSFORMERS_SERVER_URL) -> float:
    """
    テキストのパープレキシティを計算
    
    Args:
        text: 評価対象テキスト
        server_url: パープレキシティサーバーのURL
        
    Returns:
        float: パープレキシティ値（低いほど自然）
        
    Raises:
        RuntimeError: サーバーが利用できない場合
        ValueError: 無効なテキストの場合
    """
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")
    
    if not is_server_running(server_url):
        raise RuntimeError(f"Perplexity server not available at {server_url}")
    
    try:
        response = requests.post(
            f"{server_url}/calculate",
            json={"text": text},
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        return result["perplexity"]
        
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Failed to calculate perplexity: {e}")
    except KeyError as e:
        raise RuntimeError(f"Invalid response from server: missing {e}")

def calculate_sentence_perplexity(text: str, server_url: str = DEFAULT_TRANSFORMERS_SERVER_URL) -> list[dict]:
    """
    文章を文単位に分割してパープレキシティを計算
    
    Args:
        text: 評価対象テキスト
        server_url: パープレキシティサーバーのURL
        
    Returns:
        list[dict]: 各文の情報 [{"sentence": str, "perplexity": float, "quality": float, "index": int}, ...]
                   qualityは0.0-1.0の範囲で高い方が良い
    """
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")
    
    if not is_server_running(server_url):
        raise RuntimeError(f"Transformers server not available at {server_url}")
    
    try:
        response = requests.post(
            f"{server_url}/calculate_sentences",
            json={"text": text},
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        return result.get("sentences", [])
        
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"Failed to calculate sentence perplexity: {e}")
    except KeyError as e:
        raise RuntimeError(f"Invalid response from server: missing {e}")


def evaluate_perplexity(perplexity: float, threshold: float) -> bool:
    """
    パープレキシティがPASS基準を満たすかチェック
    
    Args:
        perplexity: パープレキシティ値
        threshold: PASS基準値（この値以下でPASS）
        
    Returns:
        bool: True=PASS, False=FAIL
    """
    return perplexity <= threshold

