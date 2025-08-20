"""スキーマバリデーター

データの厳密な検証のみを担当
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

from .schema_loader import SchemaLoader

# Pydantic関連の遅延読み込み用変数
_pydantic_checked = False
_pydantic_available = None
_ValidationError = None


@dataclass
class ValidationResult:
    """バリデーション結果"""
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    data: Optional[Dict[str, Any]] = None


class SchemaValidator:
    """TDWスキーマバリデーター

    データの厳密な検証のみを担当
    単一責任：バリデーションのみ
    """

    def __init__(self, schema_path: Path):
        """SchemaValidatorを初期化"""
        # SchemaLoaderに責任委譲
        self.schema_loader = SchemaLoader(schema_path)
        self.schema_path = schema_path

    @property
    def schema(self) -> Dict[str, Any]:
        """スキーマデータへのアクセス（後方互換性のため）"""
        return self.schema_loader.schema

    @property
    def pydantic_model(self):
        """Pydanticモデルへのアクセス（後方互換性のため）"""
        return self.schema_loader.pydantic_model
    
    def _load_pydantic(self):
        """Pydanticを遅延読み込み"""
        global _pydantic_checked, _pydantic_available, _ValidationError
        
        if _pydantic_checked:
            return
        
        _pydantic_checked = True
        
        try:
            from pydantic import ValidationError
            _ValidationError = ValidationError
            _pydantic_available = True
        except ImportError:
            _pydantic_available = False
            _ValidationError = Exception  # type: ignore[misc]

    def validate(self, data: Dict[str, Any]) -> ValidationResult:
        """データを検証

        Args:
            data: 検証対象のデータ

        Returns:
            ValidationResult: 検証結果
        """
        # Pydanticを遅延読み込み
        self._load_pydantic()
        
        errors: List[str] = []
        warnings: List[str] = []
        validated_data = None

        try:
            # Pydanticによる厳密な検証
            validated_instance = self.pydantic_model(**data)
            validated_data = validated_instance.model_dump()

        except _ValidationError as e:
            # Pydanticエラーを分かりやすい形式に変換
            for error in e.errors():
                field_path = '.'.join(str(x) for x in error['loc'])
                error_msg = f"{field_path}: {error['msg']}"
                errors.append(error_msg)
        except Exception as e:
            errors.append(f"Validation error: {str(e)}")

        return ValidationResult(
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            data=validated_data
        )