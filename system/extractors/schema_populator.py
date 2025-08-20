"""スキーマ充填関数

マッチング結果を使用してスキーマを充填し、YAML形式で出力
フィールドタイプに応じた適切な変換を実行
"""

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import yaml


def populate_schema(schema_path: str, field_matches: Dict[str, List[Dict[str, Any]]],
                   match_selection: str = 'best') -> Dict[str, Any]:
    """マッチング結果でスキーマテンプレートを充填

    Args:
        schema_path: 元となるスキーマファイルのパス
        field_matches: similarity_matcher.find_best_matches()の結果
        match_selection: マッチ選択方式 ('best', 'interactive')

    Returns:
        Dict[str, Any]: 充填されたスキーマデータ

    Raises:
        FileNotFoundError: スキーマファイルが見つからない
        ValueError: 無効なマッチデータ
    """
    # 元スキーマを読み込み
    schema_path_obj = Path(schema_path)
    if not schema_path_obj.exists():
        raise FileNotFoundError(f"Schema file not found: {schema_path}")

    with open(schema_path_obj, 'r', encoding='utf-8') as f:
        original_schema = yaml.safe_load(f)

    if not isinstance(original_schema, dict):
        raise ValueError("Invalid schema format")

    # 充填用のスキーマテンプレートを作成
    populated_data = _create_schema_template(original_schema)

    # フィールドごとにマッチング結果を適用
    for field_name, matches in field_matches.items():
        if not matches:
            continue

        # マッチ選択（現在はbestのみ実装）
        if match_selection == 'best':
            selected_match = matches[0]  # 最高類似度
        else:
            selected_match = matches[0]  # デフォルト

        # フィールドタイプに応じて値を変換・設定
        field_value = _extract_field_value(
            field_name=field_name,
            match_data=selected_match,
            original_schema=original_schema
        )

        if field_value is not None:
            populated_data[field_name] = field_value

    # メタデータを追加
    populated_data['_extraction_metadata'] = _create_extraction_metadata(field_matches)

    return populated_data


def save_populated_schema(populated_data: Dict[str, Any], output_path: str,
                         include_metadata: bool = True) -> None:
    """充填されたスキーマをYAMLファイルに保存

    Args:
        populated_data: populate_schema()の結果
        output_path: 出力ファイルパス
        include_metadata: 抽出メタデータを含めるかどうか

    Raises:
        PermissionError: ファイル書き込み権限なし
        OSError: ディスクフル等の書き込みエラー
    """
    output_path_obj = Path(output_path)

    # 出力ディレクトリが存在しない場合は作成
    output_path_obj.parent.mkdir(parents=True, exist_ok=True)

    # メタデータの除去（オプション）
    output_data = populated_data.copy()
    if not include_metadata and '_extraction_metadata' in output_data:
        del output_data['_extraction_metadata']

    try:
        with open(output_path_obj, 'w', encoding='utf-8') as f:
            yaml.dump(
                output_data,
                f,
                default_flow_style=False,
                allow_unicode=True,
                sort_keys=False,
                indent=2
            )
    except Exception as e:
        raise OSError(f"Failed to save populated schema: {e}") from e


def validate_populated_schema(populated_data: Dict[str, Any], schema_path: str) -> Dict[str, Any]:
    """充填されたスキーマの妥当性を検証

    Args:
        populated_data: 充填されたスキーマデータ
        schema_path: 元スキーマファイルのパス

    Returns:
        Dict[str, Any]: 検証結果
    """
    validation_result: Dict[str, Any] = {
        'is_valid': True,
        'errors': [],
        'warnings': [],
        'field_coverage': {}
    }

    # 元スキーマ読み込み
    with open(schema_path, 'r', encoding='utf-8') as f:
        original_schema = yaml.safe_load(f)

    # 必須フィールドの充填確認
    required_fields = original_schema.get('required_fields', {})
    if isinstance(required_fields, dict):
        for field_name in required_fields.keys():
            if field_name in populated_data and populated_data[field_name] is not None:
                validation_result['field_coverage'][field_name] = 'filled'
            else:
                validation_result['field_coverage'][field_name] = 'missing'
                validation_result['errors'].append(f"Required field '{field_name}' is missing")
                validation_result['is_valid'] = False

    # オプションフィールドの充填確認
    optional_fields = original_schema.get('optional_fields', {})
    if isinstance(optional_fields, dict):
        for field_name in optional_fields.keys():
            if field_name in populated_data and populated_data[field_name] is not None:
                validation_result['field_coverage'][field_name] = 'filled'
            else:
                validation_result['field_coverage'][field_name] = 'optional_missing'


    return validation_result


def _create_schema_template(original_schema: Dict[str, Any]) -> Dict[str, Any]:
    """元スキーマから充填用テンプレートを作成

    Args:
        original_schema: 元スキーマデータ

    Returns:
        Dict[str, Any]: 充填用テンプレート
    """
    template = {}

    # スキーマメタデータを保持
    for key in ['schema_name', 'schema_version', 'description']:
        if key in original_schema:
            template[key] = original_schema[key]

    # フィールドの初期値設定
    required_fields = original_schema.get('required_fields', {})
    for field_name, field_def in required_fields.items():
        template[field_name] = _get_default_value(field_def)

    optional_fields = original_schema.get('optional_fields', {})
    for field_name, field_def in optional_fields.items():
        template[field_name] = _get_default_value(field_def)

    return template


def _get_default_value(field_def: Dict[str, Any]) -> Any:
    """フィールド定義からデフォルト値を取得

    Args:
        field_def: フィールド定義

    Returns:
        Any: デフォルト値
    """
    field_type = field_def.get('type', 'string')

    if field_type == 'array':
        return []
    elif field_type == 'object':
        return {}
    elif field_type == 'integer':
        return 0
    elif field_type == 'number':
        return 0.0
    elif field_type == 'boolean':
        return False
    else:  # string or others
        return None


def _extract_field_value(field_name: str, match_data: Dict[str, Any],
                        original_schema: Dict[str, Any]) -> Any:
    """マッチデータからフィールド値を抽出

    Args:
        field_name: フィールド名
        match_data: マッチング結果
        original_schema: 元スキーマ

    Returns:
        Any: 抽出された値
    """
    matched_sentence = match_data.get('matched_sentence', '')

    # フィールド定義を取得
    field_def = None
    required_fields = original_schema.get('required_fields', {})
    optional_fields = original_schema.get('optional_fields', {})

    if field_name in required_fields:
        field_def = required_fields[field_name]
    elif field_name in optional_fields:
        field_def = optional_fields[field_name]

    if not field_def:
        return matched_sentence  # フィールド定義がない場合はそのまま返す

    field_type = field_def.get('type', 'string')

    # フィールドタイプに応じた変換
    if field_type == 'string':
        return _clean_extracted_text(matched_sentence)
    elif field_type == 'array':
        # 配列の場合は1要素として追加
        return [_clean_extracted_text(matched_sentence)]
    elif field_type == 'integer':
        return _extract_integer_from_text(matched_sentence)
    elif field_type == 'number':
        return _extract_number_from_text(matched_sentence)
    else:
        return _clean_extracted_text(matched_sentence)


def _clean_extracted_text(text: str) -> str:
    """抽出されたテキストをクリーニング

    Args:
        text: 抽出テキスト

    Returns:
        str: クリーニング後のテキスト
    """
    # 前後の空白除去
    cleaned = text.strip()

    # 句読点の調整
    if cleaned.endswith('。'):
        cleaned = cleaned[:-1]

    return cleaned


def _extract_integer_from_text(text: str) -> Optional[int]:
    """テキストから整数を抽出

    Args:
        text: 対象テキスト

    Returns:
        Optional[int]: 抽出された整数
    """
    import re

    numbers = re.findall(r'\d+', text)
    if numbers:
        return int(numbers[0])

    return None


def _extract_number_from_text(text: str) -> Optional[float]:
    """テキストから数値を抽出

    Args:
        text: 対象テキスト

    Returns:
        Optional[float]: 抽出された数値
    """
    import re

    numbers = re.findall(r'\d+\.?\d*', text)
    if numbers:
        return float(numbers[0])

    return None


def _create_extraction_metadata(field_matches: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
    """抽出メタデータを作成

    Args:
        field_matches: マッチング結果

    Returns:
        Dict[str, Any]: メタデータ
    """
    metadata: Dict[str, Any] = {
        'extraction_timestamp': datetime.now().isoformat(),
        'field_count': len(field_matches),
        'matches_per_field': {},
        'average_similarity': 0.0,
        'coverage_ratio': 0.0
    }

    all_similarities = []
    filled_fields = 0

    for field_name, matches in field_matches.items():
        metadata['matches_per_field'][field_name] = len(matches)

        if matches:
            filled_fields += 1
            best_match = matches[0]
            if isinstance(best_match, dict) and 'similarity' in best_match:
                similarity = best_match['similarity']
                all_similarities.append(similarity)

    if all_similarities:
        metadata['average_similarity'] = sum(all_similarities) / len(all_similarities)

    if field_matches:
        metadata['coverage_ratio'] = filled_fields / len(field_matches)

    return metadata
