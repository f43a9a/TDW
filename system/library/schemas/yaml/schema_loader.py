"""スキーマローダー

TDWスキーマファイルからPydanticモデルを動的生成する責務のみを担当
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Type, cast

import yaml

# Pydantic関連の遅延読み込み用変数
_pydantic_checked = False
_pydantic_available = None
_pydantic_modules = {}


class SchemaLoader:
    """TDWスキーマローダー

    YAMLスキーマファイルからPydanticモデルを動的生成する
    単一責任：スキーマの読み込みとPydanticモデルの生成のみ
    """

    def __init__(self, schema_path: Path):
        """SchemaLoaderを初期化"""
        self.schema_path = Path(schema_path)
        self.schema = self._load_schema()
        self._pydantic_model = None  # 遅延生成

    def _load_schema(self) -> Dict[str, Any]:
        """スキーマファイルを読み込み"""
        try:
            with open(self.schema_path, 'r', encoding='utf-8') as f:
                result = yaml.safe_load(f)
                if result is None:
                    return {}
                if not isinstance(result, dict):
                    raise ValueError(f"Expected dictionary in schema file, got {type(result)}")
                return result
        except FileNotFoundError as e:
            raise FileNotFoundError(f"Schema file not found: {self.schema_path}") from e
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML in schema file: {e}") from e

    @property
    def pydantic_model(self):
        """Pydanticモデルを遅延生成"""
        if self._pydantic_model is None:
            self._load_pydantic()
            self._pydantic_model = self._create_pydantic_model()
        return self._pydantic_model
    
    def _load_pydantic(self):
        """Pydanticを遅延読み込み"""
        global _pydantic_checked, _pydantic_available, _pydantic_modules
        
        if _pydantic_checked:
            if not _pydantic_available:
                raise ImportError("Pydantic is required for schema loading")
            return
        
        _pydantic_checked = True
        
        try:
            from pydantic import BaseModel, Field, create_model
            _pydantic_modules['BaseModel'] = BaseModel
            _pydantic_modules['Field'] = Field
            _pydantic_modules['create_model'] = create_model
            _pydantic_available = True
        except ImportError:
            _pydantic_available = False
            raise ImportError("Pydantic is required for schema loading")

    def _create_pydantic_model(self):
        """TDWスキーマからPydanticモデルを動的生成"""
        model_fields = {}

        # required_fieldsとoptional_fieldsを処理
        for field_type in ['required_fields', 'optional_fields']:
            if field_type not in self.schema:
                continue

            is_required = (field_type == 'required_fields')

            for section_name, section_fields in self.schema[field_type].items():
                section_model_fields = {}

                for field_name, field_spec in section_fields.items():
                    field_info = self._parse_field_spec(field_spec, is_required)
                    section_model_fields[field_name] = field_info

                # セクションモデルを作成
                section_model = _pydantic_modules['create_model'](  # type: ignore[call-overload]
                    f"{section_name.title()}Section",
                    **section_model_fields
                )

                # メインモデルに追加（型アサーションで型チェッカーを満足させる）
                if is_required:
                    model_fields[section_name] = (section_model, ...)
                else:
                    model_fields[section_name] = (Optional[section_model], None)  # type: ignore[assignment]

        # 動的にメインモデルを作成
        schema_name = self.schema.get('schema_name', 'DynamicSchema')
        BaseModel = _pydantic_modules['BaseModel']
        return cast(Type[BaseModel], _pydantic_modules['create_model'](schema_name, **model_fields))  # type: ignore[call-overload]

    def _parse_field_spec(self, field_spec: Dict[str, Any], is_required: bool) -> Tuple[Any, ...]:  # noqa: C901
        """フィールド仕様をPydantic形式に変換"""
        field_type = field_spec.get('type', 'string')
        constraints = {}

        # 型変換
        python_type = self._get_python_type(field_type)

        # 制約の変換
        if 'min_length' in field_spec:
            constraints['min_length'] = field_spec['min_length']
        if 'max_length' in field_spec:
            constraints['max_length'] = field_spec['max_length']
        if 'min_value' in field_spec:
            constraints['ge'] = field_spec['min_value']
        if 'max_value' in field_spec:
            constraints['le'] = field_spec['max_value']
        if 'pattern' in field_spec:
            constraints['pattern'] = field_spec['pattern']

        # 特殊な型処理
        if field_type == 'mbti':
            constraints['pattern'] = r'^[EI][SN][TF][JP]$'
            python_type = str
        elif field_type == 'array' and 'item_type' in field_spec:
            item_type_name = field_spec['item_type']
            item_type = self._get_python_type(item_type_name)
            python_type = List[item_type]  # type: ignore[valid-type]

            if 'min_items' in field_spec:
                constraints['min_length'] = field_spec['min_items']
            if 'max_items' in field_spec:
                constraints['max_length'] = field_spec['max_items']

        # Fieldオブジェクトの作成
        Field = _pydantic_modules['Field']
        if constraints:
            field_obj = Field(**constraints)
        else:
            field_obj = Field()

        # 必須・オプション判定
        if is_required:
            return (python_type, field_obj)
        else:
            return (Optional[python_type], field_obj)

    def _get_python_type(self, type_name: str) -> Type[Any]:
        """TDW型名をPython型に変換
        
        Pydantic標準の型システムを活用し、TDW固有型のみカスタム処理
        """
        # TDW固有型のみ特別処理、他はPydantic標準に任せる
        if type_name in ['string', 'text']:
            return str
        elif type_name == 'integer':
            return int
        elif type_name == 'float':
            return float
        elif type_name == 'boolean':
            return bool
        elif type_name == 'array':
            return list
        elif type_name == 'object':
            return dict
        else:
            # デフォルトはstr（Pydanticが適切に型変換する）
            return str