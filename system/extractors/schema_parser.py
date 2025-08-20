"""スキーマ解析関数

既存のSchemaValidatorを活用したPydanticベースのスキーマ解析
車輪の再発明を避け、型安全なアクセスを提供
"""

import os
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

# 既存のSchemaValidatorをインポート
sys.path.append(os.path.join(os.path.dirname(__file__), '../library'))
try:
    from schemas import SchemaValidator  # type: ignore[import-not-found]
except ImportError as e:
    raise ImportError(f"Failed to import SchemaValidator: {e}. SchemaValidator is required for schema analysis.") from e


def extract_schema_examples(schema_path: str) -> Dict[str, List[str]]:
    """スキーマからexampleをPydanticベースで抽出

    Args:
        schema_path: スキーマファイルのパス

    Returns:
        Dict[str, List[str]]: フィールド名 -> examples のマッピング
    """
    validator = SchemaValidator(Path(schema_path))
    return _extract_examples_from_validator(validator)


def get_required_fields(schema_path: str) -> List[str]:
    """必須フィールド一覧をPydanticベースで取得

    Args:
        schema_path: スキーマファイルのパス

    Returns:
        List[str]: 必須フィールド名のリスト
    """
    validator = SchemaValidator(Path(schema_path))
    return _get_required_fields_from_validator(validator)


def get_optional_fields(schema_path: str) -> List[str]:
    """オプションフィールド一覧をPydanticベースで取得

    Args:
        schema_path: スキーマファイルのパス

    Returns:
        List[str]: オプションフィールド名のリスト
    """
    validator = SchemaValidator(Path(schema_path))
    return _get_optional_fields_from_validator(validator)


def get_field_type(schema_path: str, field_name: str) -> Optional[str]:
    """指定フィールドのタイプをPydanticベースで取得

    Args:
        schema_path: スキーマファイルのパス
        field_name: フィールド名

    Returns:
        Optional[str]: フィールドタイプ（string, array, object等）
    """
    validator = SchemaValidator(Path(schema_path))
    return _get_field_type_from_validator(validator, field_name)


def create_schema_validator(schema_path: str) -> Any:
    """SchemaValidatorインスタンスを作成（再利用用）

    Args:
        schema_path: スキーマファイルのパス

    Returns:
        Any: Pydanticベースのバリデーター
    """
    return SchemaValidator(Path(schema_path))


# 内部実装関数（SchemaValidatorから情報抽出）

def _extract_examples_from_validator(validator: Any) -> Dict[str, List[str]]:
    """SchemaValidatorからexample情報を抽出"""
    examples: Dict[str, List[str]] = {}

    # required_fields から example を抽出（ネストした構造に対応）
    required_fields = validator.schema.get('required_fields', {})
    if isinstance(required_fields, dict):
        _extract_examples_from_section(required_fields, examples)

    # optional_fields からも example を抽出（ネストした構造に対応）
    optional_fields = validator.schema.get('optional_fields', {})
    if isinstance(optional_fields, dict):
        _extract_examples_from_section(optional_fields, examples)

    return examples


def _extract_examples_from_section(section: Dict[str, Any], examples: Dict[str, List[str]]) -> None:
    """セクションからexampleを再帰的に抽出（ネスト構造対応）"""
    for field_name, field_def in section.items():
        if isinstance(field_def, dict):
            # 直接 examples がある場合
            if 'examples' in field_def:
                field_examples = field_def['examples']
                if isinstance(field_examples, list):
                    # 文字列に変換（数値の場合もある）
                    examples[field_name] = [str(ex) for ex in field_examples]

            # ネストした構造（basic_info.name のような場合）を再帰的に処理
            else:
                nested_examples: Dict[str, List[str]] = {}
                _extract_examples_from_section(field_def, nested_examples)

                # ネストしたexamplesを親フィールド名付きで追加
                for nested_field, nested_field_examples in nested_examples.items():
                    full_field_name = f"{field_name}.{nested_field}"
                    examples[full_field_name] = nested_field_examples


def _get_required_fields_from_validator(validator: Any) -> List[str]:
    """SchemaValidatorから必須フィールド一覧を取得"""
    required_fields = validator.schema.get('required_fields', {})
    if isinstance(required_fields, dict):
        return list(required_fields.keys())
    return []


def _get_optional_fields_from_validator(validator: Any) -> List[str]:
    """SchemaValidatorからオプションフィールド一覧を取得"""
    optional_fields = validator.schema.get('optional_fields', {})
    if isinstance(optional_fields, dict):
        return list(optional_fields.keys())
    return []


def _get_field_type_from_validator(validator: Any, field_name: str) -> Optional[str]:
    """SchemaValidatorから指定フィールドのタイプを取得"""
    # required_fields から検索
    required_fields = validator.schema.get('required_fields', {})
    if isinstance(required_fields, dict) and field_name in required_fields:
        field_def = required_fields[field_name]
        if isinstance(field_def, dict):
            return field_def.get('type')

    # optional_fields から検索
    optional_fields = validator.schema.get('optional_fields', {})
    if isinstance(optional_fields, dict) and field_name in optional_fields:
        field_def = optional_fields[field_name]
        if isinstance(field_def, dict):
            return field_def.get('type')

    return None
