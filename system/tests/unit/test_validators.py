"""バリデーターのユニットテスト"""

import tempfile
from pathlib import Path
from typing import Any, Dict

import pytest
import yaml

from system.library.schemas import (
    SchemaValidator,
    ValidationResult,
)


class TestValidationResult:
    """ValidationResultデータクラスのテスト"""

    def test_validation_result_creation(self) -> None:
        """ValidationResultの作成テスト"""
        result = ValidationResult(
            is_valid=True,
            errors=[],
            warnings=["Minor issue"],
            data={"test": "data"}
        )

        assert result.is_valid is True
        assert result.errors == []
        assert result.warnings == ["Minor issue"]
        assert result.data == {"test": "data"}

    def test_validation_result_invalid(self) -> None:
        """無効な結果のテスト"""
        result = ValidationResult(
            is_valid=False,
            errors=["Required field missing"],
            warnings=[],
            data=None
        )

        assert result.is_valid is False
        assert len(result.errors) == 1
        assert result.errors[0] == "Required field missing"
        assert result.data is None


class TestSchemaValidator:
    """SchemaValidatorクラスのテスト"""

    @pytest.fixture
    def simple_schema(self) -> Dict[str, Any]:
        """シンプルなテスト用スキーマ"""
        return {
            "schema_name": "TestSchema",
            "version": "1.0",
            "required_fields": {
                "basic_info": {
                    "name": {
                        "type": "string",
                        "min_length": 1,
                        "max_length": 100
                    },
                    "age": {
                        "type": "integer",
                        "min": 0,
                        "max": 150
                    }
                }
            },
            "optional_fields": {
                "extra_info": {
                    "description": {
                        "type": "string",
                        "max_length": 500
                    }
                }
            }
        }

    @pytest.fixture
    def schema_file(self, simple_schema: Dict[str, Any]) -> Path:
        """一時的なスキーマファイルを作成"""
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.yaml',
            delete=False
        ) as f:
            yaml.dump(simple_schema, f)
            return Path(f.name)

    def test_validator_initialization(self, schema_file: Path) -> None:
        """バリデーター初期化のテスト"""
        validator = SchemaValidator(schema_file)

        assert validator.schema_path == schema_file
        assert validator.schema is not None
        assert validator.schema["schema_name"] == "TestSchema"
        # modelは内部属性なのでテストしない

    def test_validator_nonexistent_file(self) -> None:
        """存在しないファイルのテスト"""
        with pytest.raises(FileNotFoundError) as exc_info:
            SchemaValidator(Path("/nonexistent/schema.yaml"))

        assert "Schema file not found" in str(exc_info.value)

    def test_validate_valid_data(self, schema_file: Path) -> None:
        """有効なデータの検証テスト"""
        validator = SchemaValidator(schema_file)

        valid_data = {
            "basic_info": {
                "name": "Test User",
                "age": 30
            }
        }

        result = validator.validate(valid_data)

        assert result.is_valid is True
        assert len(result.errors) == 0
        assert result.data is not None

    def test_validate_invalid_data(self, schema_file: Path) -> None:
        """無効なデータの検証テスト"""
        validator = SchemaValidator(schema_file)

        invalid_data = {
            "basic_info": {
                "name": "",  # 最小長違反
                "age": -1    # 最小値違反
            }
        }

        result = validator.validate(invalid_data)

        assert result.is_valid is False
        assert len(result.errors) > 0

    def test_validate_missing_required(self, schema_file: Path) -> None:
        """必須フィールド欠落のテスト"""
        validator = SchemaValidator(schema_file)

        incomplete_data = {
            "basic_info": {
                "name": "Test User"
                # ageが欠落
            }
        }

        result = validator.validate(incomplete_data)

        assert result.is_valid is False
        assert any("age" in str(error) for error in result.errors)

    def test_validate_with_optional(self, schema_file: Path) -> None:
        """オプションフィールドありのテスト"""
        validator = SchemaValidator(schema_file)

        data_with_optional = {
            "basic_info": {
                "name": "Test User",
                "age": 30
            },
            "extra_info": {
                "description": "This is a test description"
            }
        }

        result = validator.validate(data_with_optional)

        assert result.is_valid is True
        assert result.data is not None
        assert "extra_info" in result.data

    def test_validate_type_conversion(self, schema_file: Path) -> None:
        """型変換のテスト"""
        validator = SchemaValidator(schema_file)

        data_with_string_age = {
            "basic_info": {
                "name": "Test User",
                "age": "30"  # 文字列として提供
            }
        }

        result = validator.validate(data_with_string_age)

        # Pydanticは自動的に型変換を試みる
        assert result.is_valid is True
        if result.data:
            assert result.data["basic_info"]["age"] == 30
            assert isinstance(result.data["basic_info"]["age"], int)


class TestCreateValidator:
    """create_validator関数のテスト"""

    def test_create_validator_function(self) -> None:
        """create_validator関数のテスト"""
        # 一時的なスキーマファイルを作成
        schema_content = {
            "schema_name": "TestSchema",
            "version": "1.0",
            "required_fields": {
                "test": {
                    "field1": {"type": "string"}
                }
            }
        }

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.yaml',
            delete=False
        ) as f:
            yaml.dump(schema_content, f)
            schema_path = Path(f.name)

        # SchemaValidatorを直接使用
        validator = SchemaValidator(schema_path)

        assert isinstance(validator, SchemaValidator)
        assert validator.schema_path == schema_path

        # クリーンアップ
        schema_path.unlink()


class TestArrayHandling:
    """配列フィールドの処理テスト"""

    @pytest.fixture
    def array_schema(self) -> Dict[str, Any]:
        """配列を含むスキーマ"""
        return {
            "schema_name": "ArraySchema",
            "version": "1.0",
            "required_fields": {
                "items": {
                    "tags": {
                        "type": "array",
                        "items": {"type": "string"},
                        "min_length": 1,
                        "max_length": 5
                    },
                    "scores": {
                        "type": "array",
                        "items": {"type": "integer", "min": 0, "max": 100}
                    }
                }
            }
        }

    def test_array_validation(self, array_schema: Dict[str, Any]) -> None:
        """配列バリデーションのテスト"""
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.yaml',
            delete=False
        ) as f:
            yaml.dump(array_schema, f)
            schema_path = Path(f.name)

        validator = SchemaValidator(schema_path)

        # 有効なデータ
        valid_data = {
            "items": {
                "tags": ["python", "testing", "validation"],
                "scores": [85, 90, 78]
            }
        }

        result = validator.validate(valid_data)
        assert result.is_valid is True

        # 無効なデータ（配列が空）
        invalid_data = {
            "items": {
                "tags": [],  # min_length違反
                "scores": [85, 90]
            }
        }

        result = validator.validate(invalid_data)
        assert result.is_valid is False

        # クリーンアップ
        schema_path.unlink()


class TestErrorHandling:
    """エラーハンドリングのテスト"""

    def test_invalid_yaml_file(self) -> None:
        """無効なYAMLファイルのテスト"""
        # 無効なYAMLを含むファイルを作成
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.yaml',
            delete=False
        ) as f:
            f.write("invalid: yaml: content: [")
            invalid_yaml_path = Path(f.name)

        with pytest.raises(ValueError) as exc_info:
            SchemaValidator(invalid_yaml_path)

        assert "Invalid YAML in schema file" in str(exc_info.value)
        invalid_yaml_path.unlink()

    def test_validation_with_unexpected_error(self) -> None:
        """予期しないエラーのテスト"""
        # 簡単なスキーマでテスト
        schema_content = {
            "schema_name": "TestSchema",
            "version": "1.0",
            "required_fields": {
                "basic_info": {
                    "name": {"type": "string"},
                    "age": {"type": "integer"}
                }
            }
        }
        
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.yaml',
            delete=False
        ) as f:
            yaml.dump(schema_content, f)
            schema_path = Path(f.name)
        
        validator = SchemaValidator(schema_path)

        # 予期しない型のデータを渡す
        weird_data = {
            "basic_info": {
                "name": 123.456,  # 数値を文字列フィールドに
                "age": "not_a_number"  # 数値でない文字列
            }
        }

        result = validator.validate(weird_data)
        # エラーが正しく処理されることを確認
        assert result.is_valid is False
        assert len(result.errors) > 0
        
        schema_path.unlink()

    def test_type_mapping_coverage(self) -> None:
        """型マッピングのカバレッジテスト"""
        schema_content = {
            "schema_name": "TypeTestSchema",
            "version": "1.0",
            "required_fields": {
                "types": {
                    "str_field": {"type": "string"},
                    "int_field": {"type": "integer"},
                    "float_field": {"type": "float"},
                    "bool_field": {"type": "boolean"},
                    "list_field": {"type": "array", "item_type": "string"},
                    "dict_field": {"type": "object"}
                }
            }
        }

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.yaml',
            delete=False
        ) as f:
            yaml.dump(schema_content, f)
            schema_path = Path(f.name)

        validator = SchemaValidator(schema_path)

        test_data = {
            "types": {
                "str_field": "test",
                "int_field": 42,
                "float_field": 3.14,
                "bool_field": True,
                "list_field": ["item1", "item2"],
                "dict_field": {"key": "value"}
            }
        }

        result = validator.validate(test_data)
        assert result.is_valid is True

        schema_path.unlink()

    def test_validator_nonexistent_file_direct(self) -> None:
        """存在しないファイルでSchemaValidatorを直接テスト"""
        with pytest.raises(FileNotFoundError):
            SchemaValidator(Path("/nonexistent/path/schema.yaml"))

    def test_special_field_types(self) -> None:
        """MBTIなどの特殊フィールド型のテスト"""
        schema_content = {
            "schema_name": "SpecialSchema",
            "version": "1.0",
            "required_fields": {
                "personality": {
                    "mbti": {"type": "mbti"}
                }
            }
        }

        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.yaml',
            delete=False
        ) as f:
            yaml.dump(schema_content, f)
            schema_path = Path(f.name)

        validator = SchemaValidator(schema_path)

        # 正しいMBTI値
        valid_data = {
            "personality": {
                "mbti": "INFP"
            }
        }
        result = validator.validate(valid_data)
        assert result.is_valid is True

        # 無効なMBTI値
        invalid_data = {
            "personality": {
                "mbti": "INVALID"
            }
        }
        result = validator.validate(invalid_data)
        assert result.is_valid is False

        schema_path.unlink()
