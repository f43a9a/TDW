"""文書解析関数

既存のtext_utilsを活用した文書解析機能
ファイル形式対応と文分割に特化した軽量実装
"""

import os
import sys
from pathlib import Path
from typing import Any, Dict, List

# text_utilsをインポート（既存のTDWインフラを活用）
sys.path.append(os.path.join(os.path.dirname(__file__), '../library/utils'))
try:
    from text_utils import extract_paragraphs, extract_sentences  # type: ignore[import-not-found]
except ImportError as e:
    raise ImportError(f"Required text_utils module not found: {e}. Please ensure text_utils is properly installed.") from e


def load_document(document_path: str) -> str:
    """文書ファイルを読み込み

    Args:
        document_path: 文書ファイルのパス

    Returns:
        str: 文書内容

    Raises:
        FileNotFoundError: ファイルが見つからない
        UnicodeDecodeError: エンコーディングエラー
        ValueError: サポートされていないファイル形式
    """
    document_path_obj = Path(document_path)

    if not document_path_obj.exists():
        raise FileNotFoundError(f"Document file not found: {document_path}")

    # サポートされているファイル形式をチェック
    supported_extensions = {'.md', '.txt', '.yaml', '.yml'}
    if document_path_obj.suffix.lower() not in supported_extensions:
        raise ValueError(f"Unsupported file format: {document_path_obj.suffix}. Supported: {supported_extensions}")

    try:
        with open(document_path_obj, 'r', encoding='utf-8') as f:
            content = f.read()
    except UnicodeDecodeError as e:
        raise UnicodeDecodeError("utf-8", b"", 0, 1, f"Failed to decode file as UTF-8: {e}. Please ensure the file is UTF-8 encoded.") from e

    if not content.strip():
        raise ValueError(f"Document file is empty: {document_path}")

    return content


def extract_document_sentences(document_path: str) -> List[str]:
    """文書から文を抽出（text_utils活用）

    Args:
        document_path: 文書ファイルのパス

    Returns:
        List[str]: 抽出された文のリスト

    Raises:
        FileNotFoundError: ファイルが見つからない
        ValueError: ファイル形式エラー
    """
    content = load_document(document_path)

    # YAMLファイルの場合は特別処理
    if document_path.endswith(('.yaml', '.yml')):
        content = _extract_text_from_yaml_content(content)

    # Markdownファイルの場合はヘッダー等を除去
    elif document_path.endswith('.md'):
        content = _clean_markdown_content(content)

    sentences = extract_sentences(content)

    # 前後空白のみ除去
    return [sentence.strip() for sentence in sentences if sentence.strip()]


def extract_document_paragraphs(document_path: str) -> List[str]:
    """文書から段落を抽出（text_utils活用）

    Args:
        document_path: 文書ファイルのパス

    Returns:
        List[str]: 抽出された段落のリスト

    Raises:
        FileNotFoundError: ファイルが見つからない
        ValueError: ファイル形式エラー
    """
    content = load_document(document_path)

    # YAMLファイルの場合は特別処理
    if document_path.endswith(('.yaml', '.yml')):
        content = _extract_text_from_yaml_content(content)

    # Markdownファイルの場合はヘッダー等を除去
    elif document_path.endswith('.md'):
        content = _clean_markdown_content(content)

    paragraphs = extract_paragraphs(content)

    # 前後空白のみ除去
    return [paragraph.strip() for paragraph in paragraphs if paragraph.strip()]


def analyze_document_structure(document_path: str) -> Dict[str, Any]:
    """文書構造を解析

    Args:
        document_path: 文書ファイルのパス

    Returns:
        Dict[str, Any]: 文書構造情報
    """
    content = load_document(document_path)
    sentences = extract_document_sentences(document_path)
    paragraphs = extract_document_paragraphs(document_path)

    return {
        'file_path': str(document_path),
        'file_size': len(content),
        'sentence_count': len(sentences),
        'paragraph_count': len(paragraphs),
        'avg_sentence_length': sum(len(s) for s in sentences) / len(sentences) if sentences else 0,
        'avg_paragraph_length': sum(len(p) for p in paragraphs) / len(paragraphs) if paragraphs else 0,
        'sentences': sentences,
        'paragraphs': paragraphs
    }


def _extract_text_from_yaml_content(content: str) -> str:
    """YAML内容からテキスト部分を抽出

    Args:
        content: YAML文字列

    Returns:
        str: 抽出されたテキスト
    """
    import yaml

    try:
        data = yaml.safe_load(content)
        text_parts: List[str] = []
        _extract_text_recursive(data, text_parts)
        return '\n'.join(text_parts)
    except yaml.YAMLError:
        # YAML解析に失敗した場合はそのまま返す
        return content


def _extract_text_recursive(data: Any, text_parts: List[str]) -> None:
    """データ構造から再帰的にテキストを抽出

    Args:
        data: 解析対象データ
        text_parts: テキスト部分を格納するリスト
    """
    if isinstance(data, str):
        if len(data.strip()) > 0:
            text_parts.append(data.strip())
    elif isinstance(data, list):
        for item in data:
            _extract_text_recursive(item, text_parts)
    elif isinstance(data, dict):
        for value in data.values():
            _extract_text_recursive(value, text_parts)


def _clean_markdown_content(content: str) -> str:
    """Markdownコンテンツのクリーニング

    Args:
        content: Markdownテキスト

    Returns:
        str: クリーニング後のテキスト
    """
    import re

    # ヘッダー記号を除去
    content = re.sub(r'^#+\s*', '', content, flags=re.MULTILINE)

    # リンク記法を除去 [text](url) -> text
    content = re.sub(r'\[([^\]]+)\]\([^\)]+\)', r'\1', content)

    # コードブロックを除去
    content = re.sub(r'```[^`]*```', '', content, flags=re.DOTALL)
    content = re.sub(r'`[^`]+`', '', content)

    # 強調記号を除去
    content = re.sub(r'\*\*([^\*]+)\*\*', r'\1', content)
    content = re.sub(r'\*([^\*]+)\*', r'\1', content)

    return content
