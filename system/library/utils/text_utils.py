"""テキスト処理ユーティリティ

データ構造からテキストフィールドを抽出する共通機能
テキストの段落分割・文分割機能
"""

from typing import Any, Dict, List, Optional, Union

# spaCy関連の遅延読み込み用変数
_nlp = None
_spacy_checked = False
_spacy_available = None



def _extract_from_list(items: list[Any], base_path: str) -> Dict[str, str]:
    """リストからテキストフィールドを抽出"""
    text_fields = {}
    for i, item in enumerate(items):
        if isinstance(item, str):
            text_fields[f"{base_path}[{i}]"] = item
        elif isinstance(item, dict):
            nested_fields = extract_text_fields(item, f"{base_path}[{i}]")
            text_fields.update(nested_fields)
    return text_fields


def extract_text_fields(data: Optional[Union[Dict[str, Any], list[Any]]], prefix: str = "") -> Dict[str, str]:
    """データから文字列フィールドを再帰的に抽出

    Args:
        data: 検索対象データ
        prefix: フィールドパスのプレフィックス

    Returns:
        フィールドパス -> 文字列値 の辞書
    """
    if data is None or isinstance(data, list) or not isinstance(data, dict):
        return {}

    text_fields = {}

    for key, value in data.items():
        current_path = f"{prefix}.{key}" if prefix else key

        if isinstance(value, str):
            text_fields[current_path] = value
        elif isinstance(value, dict):
            nested_fields = extract_text_fields(value, current_path)
            text_fields.update(nested_fields)
        elif isinstance(value, list):
            list_fields = _extract_from_list(value, current_path)
            text_fields.update(list_fields)

    return text_fields


def extract_paragraphs(content: str, exclude_patterns: Optional[List[str]] = None) -> List[str]:
    """テキストから段落を抽出
    
    Args:
        content: 元テキスト
        exclude_patterns: 除外するパターンのリスト（例：['#', '```']）
        
    Returns:
        段落のリスト（空でない段落のみ）
    """
    if exclude_patterns is None:
        exclude_patterns = ['#', '```']
    
    lines = content.split('\n')
    paragraphs = []
    current_paragraph = []
    
    for line in lines:
        line = line.strip()
        
        # 除外パターンをチェック
        should_exclude = any(line.startswith(pattern) for pattern in exclude_patterns)
        
        if line and not should_exclude:
            current_paragraph.append(line)
        else:
            # 段落の区切りまたは除外行
            if current_paragraph:
                paragraphs.append(' '.join(current_paragraph))
                current_paragraph = []
    
    # 最後の段落を追加
    if current_paragraph:
        paragraphs.append(' '.join(current_paragraph))
    
    return [p for p in paragraphs if p.strip()]






def _load_spacy():
    """spaCyとGiNZAを遅延読み込み"""
    global _nlp, _spacy_checked, _spacy_available
    
    if _spacy_checked:
        return _spacy_available
    
    _spacy_checked = True
    
    try:
        import spacy
        # GiNZAモデルの読み込みを試行
        try:
            _nlp = spacy.load("ja_core_news_sm")
            _spacy_available = True
        except OSError:
            # モデルが見つからない場合
            _spacy_available = False
    except ImportError:
        _spacy_available = False
    
    return _spacy_available


def extract_sentences(content: str) -> List[str]:
    """spaCy + GiNZAによる高精度日本語文分割
    
    Args:
        content: 元テキスト
        
    Returns:
        文のリスト
        
    Raises:
        ImportError: spaCy + GiNZAが利用できない場合
    """
    if not content.strip():
        return []
    
    if not _load_spacy():
        raise ImportError(
            "spaCy with GiNZA required. Install with: "
            "pip install spacy ginza && python -m spacy download ja_core_news_sm"
        )
    
    doc = _nlp(content)
    return [sent.text.strip() for sent in doc.sents if sent.text.strip()]
