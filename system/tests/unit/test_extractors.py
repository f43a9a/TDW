"""extractorsモジュールの単体テスト"""

import tempfile
from pathlib import Path
from unittest.mock import Mock, patch
import pytest
import yaml

# extractorsモジュールをインポート
import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from system.extractors.schema_parser import (
    extract_schema_examples,
    get_required_fields,
    get_optional_fields,
    get_field_type
)
from system.extractors.document_analyzer import (
    load_document,
    extract_document_sentences,
    extract_document_paragraphs,
    analyze_document_structure
)
from system.extractors.schema_populator import (
    populate_schema,
    save_populated_schema,
    validate_populated_schema
)


class TestSchemaParser:
    """スキーマ解析のテスト"""

    def test_extract_schema_examples(self, tmp_path: Path) -> None:
        """スキーマからexamplesを抽出"""
        schema_data = {
            "required_fields": {
                "basic_info": {
                    "name": {"type": "string", "examples": ["田中太郎", "山田花子"]},
                    "age": {"type": "integer", "examples": [25, 30]}
                }
            },
            "optional_fields": {
                "description": {"type": "string", "examples": ["エンジニア"]}
            }
        }
        
        schema_file = tmp_path / "test_schema.yaml"
        with open(schema_file, 'w', encoding='utf-8') as f:
            yaml.dump(schema_data, f)
        
        # SchemaValidatorをモック
        with patch('system.extractors.schema_parser.SchemaValidator') as mock_validator:
            mock_instance = Mock()
            mock_instance.schema = schema_data
            mock_validator.return_value = mock_instance
            
            result = extract_schema_examples(str(schema_file))
            
            assert "basic_info.name" in result
            assert result["basic_info.name"] == ["田中太郎", "山田花子"]
            assert "basic_info.age" in result
            assert result["basic_info.age"] == ["25", "30"]  # 文字列に変換される

    def test_get_required_fields(self, tmp_path: Path) -> None:
        """必須フィールド一覧取得"""
        schema_data = {
            "required_fields": {
                "name": {"type": "string"},
                "age": {"type": "integer"}
            }
        }
        
        schema_file = tmp_path / "test_schema.yaml"
        with open(schema_file, 'w', encoding='utf-8') as f:
            yaml.dump(schema_data, f)
        
        with patch('system.extractors.schema_parser.SchemaValidator') as mock_validator:
            mock_instance = Mock()
            mock_instance.schema = schema_data
            mock_validator.return_value = mock_instance
            
            result = get_required_fields(str(schema_file))
            
            assert result == ["name", "age"]

    def test_get_field_type(self, tmp_path: Path) -> None:
        """フィールドタイプ取得"""
        schema_data = {
            "required_fields": {
                "name": {"type": "string"},
                "age": {"type": "integer"}
            }
        }
        
        schema_file = tmp_path / "test_schema.yaml"
        with open(schema_file, 'w', encoding='utf-8') as f:
            yaml.dump(schema_data, f)
        
        with patch('system.extractors.schema_parser.SchemaValidator') as mock_validator:
            mock_instance = Mock()
            mock_instance.schema = schema_data
            mock_validator.return_value = mock_instance
            
            assert get_field_type(str(schema_file), "name") == "string"
            assert get_field_type(str(schema_file), "age") == "integer"
            assert get_field_type(str(schema_file), "nonexistent") is None


class TestDocumentAnalyzer:
    """文書解析のテスト"""

    def test_load_document_success(self, tmp_path: Path) -> None:
        """文書読み込み成功"""
        content = "これはテスト文書です。\n複数行があります。"
        doc_file = tmp_path / "test.md"
        doc_file.write_text(content, encoding='utf-8')
        
        result = load_document(str(doc_file))
        assert result == content

    def test_load_document_file_not_found(self) -> None:
        """存在しないファイルの場合FileNotFoundError"""
        with pytest.raises(FileNotFoundError):
            load_document("/nonexistent/file.md")

    def test_load_document_unsupported_format(self, tmp_path: Path) -> None:
        """サポートされていない形式の場合ValueError"""
        doc_file = tmp_path / "test.pdf"
        doc_file.write_text("content", encoding='utf-8')
        
        with pytest.raises(ValueError, match="Unsupported file format"):
            load_document(str(doc_file))

    def test_load_document_empty_file(self, tmp_path: Path) -> None:
        """空ファイルの場合ValueError"""
        doc_file = tmp_path / "empty.md"
        doc_file.write_text("", encoding='utf-8')
        
        with pytest.raises(ValueError, match="Document file is empty"):
            load_document(str(doc_file))

    @patch('system.extractors.document_analyzer.extract_sentences')
    def test_extract_document_sentences(self, mock_extract_sentences, tmp_path: Path) -> None:
        """文書から文を抽出"""
        content = "これは文1です。これは文2です。"
        doc_file = tmp_path / "test.md"
        doc_file.write_text(content, encoding='utf-8')
        
        mock_extract_sentences.return_value = ["これは文1です。", "これは文2です。"]
        
        result = extract_document_sentences(str(doc_file))
        
        assert result == ["これは文1です。", "これは文2です。"]
        mock_extract_sentences.assert_called_once()

    def test_analyze_document_structure(self, tmp_path: Path) -> None:
        """文書構造解析"""
        content = "これはテスト文書です。\n\nこれは段落2です。"
        doc_file = tmp_path / "test.md"
        doc_file.write_text(content, encoding='utf-8')
        
        with patch('system.extractors.document_analyzer.extract_sentences') as mock_sentences, \
             patch('system.extractors.document_analyzer.extract_paragraphs') as mock_paragraphs:
            
            mock_sentences.return_value = ["文1", "文2"]
            mock_paragraphs.return_value = ["段落1", "段落2"]
            
            result = analyze_document_structure(str(doc_file))
            
            assert result['file_path'] == str(doc_file)
            assert result['file_size'] == len(content)
            assert result['sentence_count'] == 2
            assert result['paragraph_count'] == 2
            assert result['sentences'] == ["文1", "文2"]
            assert result['paragraphs'] == ["段落1", "段落2"]


class TestSchemaPopulator:
    """スキーマ充填のテスト"""

    def test_populate_schema_basic(self, tmp_path: Path) -> None:
        """基本的なスキーマ充填"""
        schema_data = {
            "schema_name": "test_schema",
            "required_fields": {
                "name": {"type": "string"},
                "age": {"type": "integer"}
            }
        }
        
        schema_file = tmp_path / "schema.yaml"
        with open(schema_file, 'w', encoding='utf-8') as f:
            yaml.dump(schema_data, f)
        
        field_matches = {
            "name": [{"matched_sentence": "田中太郎", "similarity": 0.8}],
            "age": [{"matched_sentence": "25歳", "similarity": 0.7}]
        }
        
        result = populate_schema(str(schema_file), field_matches)
        
        assert result["name"] == "田中太郎"
        assert result["age"] == 25  # 数値に変換される
        assert "_extraction_metadata" in result

    def test_save_populated_schema(self, tmp_path: Path) -> None:
        """充填されたスキーマの保存"""
        populated_data = {
            "name": "田中太郎",
            "age": 25,
            "_extraction_metadata": {"timestamp": "2023-01-01"}
        }
        
        output_file = tmp_path / "output.yaml"
        save_populated_schema(populated_data, str(output_file))
        
        assert output_file.exists()
        
        with open(output_file, 'r', encoding='utf-8') as f:
            saved_data = yaml.safe_load(f)
        
        assert saved_data["name"] == "田中太郎"
        assert saved_data["age"] == 25

    def test_save_populated_schema_without_metadata(self, tmp_path: Path) -> None:
        """メタデータ除外での保存"""
        populated_data = {
            "name": "田中太郎",
            "_extraction_metadata": {"timestamp": "2023-01-01"}
        }
        
        output_file = tmp_path / "output.yaml"
        save_populated_schema(populated_data, str(output_file), include_metadata=False)
        
        with open(output_file, 'r', encoding='utf-8') as f:
            saved_data = yaml.safe_load(f)
        
        assert saved_data["name"] == "田中太郎"
        assert "_extraction_metadata" not in saved_data

    def test_validate_populated_schema(self, tmp_path: Path) -> None:
        """充填されたスキーマの検証"""
        schema_data = {
            "required_fields": {
                "name": {"type": "string"},
                "age": {"type": "integer"}
            },
            "optional_fields": {
                "description": {"type": "string"}
            }
        }
        
        schema_file = tmp_path / "schema.yaml"
        with open(schema_file, 'w', encoding='utf-8') as f:
            yaml.dump(schema_data, f)
        
        # 完全なデータ
        populated_data = {
            "name": "田中太郎",
            "age": 25,
            "description": "エンジニア"
        }
        
        result = validate_populated_schema(populated_data, str(schema_file))
        
        assert result["is_valid"] is True
        assert len(result["errors"]) == 0
        assert result["field_coverage"]["name"] == "filled"
        assert result["field_coverage"]["age"] == "filled"
        assert result["field_coverage"]["description"] == "filled"

    def test_validate_populated_schema_missing_required(self, tmp_path: Path) -> None:
        """必須フィールド不足の検証"""
        schema_data = {
            "required_fields": {
                "name": {"type": "string"},
                "age": {"type": "integer"}
            }
        }
        
        schema_file = tmp_path / "schema.yaml"
        with open(schema_file, 'w', encoding='utf-8') as f:
            yaml.dump(schema_data, f)
        
        # 不完全なデータ
        populated_data = {
            "name": "田中太郎"
            # age が不足
        }
        
        result = validate_populated_schema(populated_data, str(schema_file))
        
        assert result["is_valid"] is False
        assert len(result["errors"]) == 1
        assert "Required field 'age' is missing" in result["errors"][0]
        assert result["field_coverage"]["name"] == "filled"
        assert result["field_coverage"]["age"] == "missing"