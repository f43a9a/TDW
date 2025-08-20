"""類似度マッチング関数

sentence_transformers_server.pyと連携した類似度計算とマッチング
既存のclient.pyを活用した軽量実装
"""

import os
import sys
from typing import Any, Dict, List

# sentence_transformers clientをインポート（既存インフラ活用）
sys.path.append(os.path.join(os.path.dirname(__file__), '../library/clients/sentence_transformers'))
try:
    from client import calculate_similarity, is_server_running  # type: ignore[import-not-found]
except ImportError as e:
    raise ImportError(f"Failed to import required sentence_transformers client: {e}. Please ensure the client module is available.") from e


def check_similarity_server() -> bool:
    """類似度計算サーバーの動作確認

    Returns:
        bool: サーバーが動作中かどうか
    """
    result = is_server_running()
    return bool(result)


def calculate_text_similarity(text1: str, text2: str) -> float:
    """2つのテキストの類似度を計算

    Args:
        text1: 比較テキスト1
        text2: 比較テキスト2

    Returns:
        float: 類似度スコア（0.0-1.0）

    Raises:
        RuntimeError: サーバーが利用できない
        ValueError: 無効なテキスト
    """
    if not text1.strip() or not text2.strip():
        raise ValueError("Both texts must be non-empty")

    if not is_server_running():
        raise RuntimeError("sentence_transformers_server is not running. Please start it first.")

    try:
        result = calculate_similarity(text1, text2)
        return float(result.get('similarity', 0.0))
    except Exception as e:
        raise RuntimeError(f"Failed to calculate similarity: {e}") from e


def find_similar_sentences(reference_text: str, candidate_sentences: List[str],
                          threshold: float = 0.6) -> List[Dict[str, Any]]:
    """参照テキストに類似した文を候補から検索

    Args:
        reference_text: 参照テキスト（スキーマのexample等）
        candidate_sentences: 候補文のリスト（文書の文等）
        threshold: 類似度閾値（この値以上を抽出）

    Returns:
        List[Dict[str, Any]]: 類似度の高い文の情報リスト
    """
    if not reference_text.strip():
        raise ValueError("Reference text cannot be empty")

    if not candidate_sentences:
        return []

    if not is_server_running():
        raise RuntimeError("sentence_transformers_server is not running. Please start it first.")

    similar_sentences = []

    for i, sentence in enumerate(candidate_sentences):
        if not sentence.strip():
            continue

        try:
            similarity_score = calculate_text_similarity(reference_text, sentence)

            if similarity_score >= threshold:
                similar_sentences.append({
                    'sentence': sentence,
                    'similarity': similarity_score,
                    'index': i
                })
        except Exception as e:
            # 個別の文の類似度計算失敗は警告として扱い、処理を継続
            print(f"Warning: Failed to calculate similarity for sentence {i}: {e}")
            continue

    # 類似度順でソート（高い順）
    def get_similarity_score(x: Dict[str, Any]) -> float:
        sim = x.get('similarity', 0)
        return float(sim) if isinstance(sim, (int, float, str)) else 0.0

    similar_sentences.sort(key=get_similarity_score, reverse=True)

    return similar_sentences


def find_best_matches(document_sentences: List[str], schema_examples: Dict[str, List[str]],
                     threshold: float = 0.6, max_matches_per_field: int = 3) -> Dict[str, List[Dict[str, Any]]]:
    """文書の文とスキーマexampleの最適マッチングを実行

    Args:
        document_sentences: 文書から抽出された文のリスト
        schema_examples: スキーマのexample情報 {field_name: [examples]}
        threshold: 類似度閾値
        max_matches_per_field: フィールドあたりの最大マッチ数

    Returns:
        Dict[str, List[Dict[str, Any]]]: フィールドごとのマッチ結果
    """
    if not document_sentences:
        raise ValueError("Document sentences cannot be empty")

    if not schema_examples:
        raise ValueError("Schema examples cannot be empty")

    if not is_server_running():
        raise RuntimeError("sentence_transformers_server is not running. Please start it first.")

    field_matches = {}

    for field_name, examples in schema_examples.items():
        if not examples:
            continue

        field_best_matches = []

        # 各exampleに対して最適な文を検索
        for example_idx, example in enumerate(examples):
            if not example.strip():
                continue

            similar_sentences = find_similar_sentences(
                reference_text=example,
                candidate_sentences=document_sentences,
                threshold=threshold
            )

            # 上位マッチを記録
            for match in similar_sentences[:max_matches_per_field]:
                field_best_matches.append({
                    'field_name': field_name,
                    'example': example,
                    'example_index': example_idx,
                    'matched_sentence': match['sentence'],
                    'sentence_index': match['index'],
                    'similarity': match['similarity']
                })

        # フィールド内で類似度順ソート
        field_best_matches.sort(key=lambda x: x['similarity'], reverse=True)

        # 上位max_matches_per_field件のみ保持
        field_matches[field_name] = field_best_matches[:max_matches_per_field]

    return field_matches


def select_best_match_per_field(field_matches: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Dict[str, Any]]:
    """各フィールドの最良マッチを1つずつ選択

    Args:
        field_matches: find_best_matches()の結果

    Returns:
        Dict[str, Dict[str, Any]]: フィールドごとの最良マッチ
    """
    best_matches = {}

    for field_name, matches in field_matches.items():
        if matches:
            # 最高類似度のマッチを選択
            best_match = max(matches, key=lambda x: x['similarity'])
            best_matches[field_name] = best_match

    return best_matches


def calculate_overall_match_quality(field_matches: Dict[str, List[Dict[str, Any]]]) -> Dict[str, float]:
    """全体的なマッチ品質を計算

    Args:
        field_matches: find_best_matches()の結果

    Returns:
        Dict[str, float]: 品質メトリクス
    """
    if not field_matches:
        return {
            'average_similarity': 0.0,
            'coverage_ratio': 0.0
        }

    all_similarities = []
    filled_fields = 0

    for _field_name, matches in field_matches.items():
        if matches:
            filled_fields += 1
            best_match = matches[0]  # 最高類似度
            similarity = best_match['similarity']
            all_similarities.append(similarity)

    total_fields = len(field_matches)

    return {
        'average_similarity': sum(all_similarities) / len(all_similarities) if all_similarities else 0.0,
        'coverage_ratio': filled_fields / total_fields if total_fields > 0 else 0.0
    }


