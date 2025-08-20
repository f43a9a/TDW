"""extractor.pyメイン機能の単体テスト"""

import tempfile
from pathlib import Path
from unittest.mock import Mock, patch, call
import pytest
import yaml
import sys

# extractorsモジュールをインポート
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from system.extractors.extractor import extract_to_schema


class TestExtractorMain:
    """メイン抽出機能のテスト"""

    def setup_method(self) -> None:
        """テスト前の準備"""
        self.tmp_dir = tempfile.mkdtemp()
        self.document_path = Path(self.tmp_dir) / "test_document.md"
        self.schema_path = Path(self.tmp_dir) / "test_schema.yaml"
        self.output_path = Path(self.tmp_dir) / "output.yaml"

        # テスト用文書
        self.document_path.write_text(
            "田中太郎は25歳のエンジニアです。\n"
            "彼は東京在住で、プログラミングが得意です。", 
            encoding='utf-8'
        )

        # テスト用スキーマ
        schema_data = {
            "schema_name": "person",
            "required_fields": {
                "basic_info": {
                    "name": {"type": "string", "examples": ["田中太郎"]},
                    "age": {"type": "integer", "examples": [25]}
                }
            },
            "optional_fields": {
                "profile": {
                    "occupation": {"type": "string", "examples": ["エンジニア"]}
                }
            }
        }
        with open(self.schema_path, 'w', encoding='utf-8') as f:
            yaml.dump(schema_data, f)

    @patch('system.extractors.extractor.check_similarity_server')
    @patch('system.extractors.extractor.extract_schema_examples')
    @patch('system.extractors.extractor.get_required_fields')
    @patch('system.extractors.extractor.extract_document_sentences')
    @patch('system.extractors.extractor.find_best_matches')
    @patch('system.extractors.extractor.populate_schema')
    @patch('system.extractors.extractor.validate_populated_schema')
    @patch('system.extractors.extractor.save_populated_schema')
    @patch('system.extractors.extractor.calculate_overall_match_quality')
    def test_extract_to_schema_success(
        self, 
        mock_quality, mock_save, mock_validate, mock_populate,
        mock_matches, mock_sentences, mock_required, mock_examples, mock_server
    ) -> None:
        """正常な抽出処理"""
        # モック設定
        mock_server.return_value = True
        mock_examples.return_value = {
            "name": ["田中太郎"], 
            "age": ["25"]
        }
        mock_required.return_value = ["name", "age"]
        mock_sentences.return_value = [
            "田中太郎は25歳のエンジニアです。",
            "彼は東京在住で、プログラミングが得意です。"
        ]
        mock_matches.return_value = {
            "name": [{"matched_sentence": "田中太郎は25歳のエンジニアです。", "similarity": 0.9}],
            "age": [{"matched_sentence": "田中太郎は25歳のエンジニアです。", "similarity": 0.8}]
        }
        mock_populate.return_value = {"name": "田中太郎", "age": 25}
        mock_validate.return_value = {"is_valid": True, "errors": [], "warnings": []}
        mock_quality.return_value = {"average_similarity": 0.85, "coverage_ratio": 1.0}

        # 実行
        result = extract_to_schema(
            document_path=str(self.document_path),
            schema_path=str(self.schema_path),
            output_path=str(self.output_path)
        )

        # 検証
        assert result["success"] is True
        assert result["output_path"] == str(self.output_path)
        assert "field_matches" in result
        assert "populated_data" in result
        assert "validation_result" in result
        assert "quality_metrics" in result

        # 各関数が呼ばれたことを確認
        mock_server.assert_called_once()
        mock_examples.assert_called_once_with(str(self.schema_path))
        mock_required.assert_called_once_with(str(self.schema_path))
        mock_sentences.assert_called_once_with(str(self.document_path))
        mock_save.assert_called_once()

    @patch('system.extractors.extractor.check_similarity_server')
    def test_extract_to_schema_server_not_running(self, mock_server) -> None:
        """サーバー未起動の場合RuntimeError"""
        mock_server.return_value = False

        with pytest.raises(RuntimeError, match="sentence_transformers_server is not running"):
            extract_to_schema(
                document_path=str(self.document_path),
                schema_path=str(self.schema_path),
                output_path=str(self.output_path)
            )

    @patch('system.extractors.extractor.check_similarity_server')
    @patch('system.extractors.extractor.extract_schema_examples')
    def test_extract_to_schema_no_examples(self, mock_examples, mock_server) -> None:
        """スキーマにexampleがない場合ValueError"""
        mock_server.return_value = True
        mock_examples.return_value = {}

        with pytest.raises(ValueError, match="No examples found in schema"):
            extract_to_schema(
                document_path=str(self.document_path),
                schema_path=str(self.schema_path),
                output_path=str(self.output_path)
            )

    @patch('system.extractors.extractor.check_similarity_server')
    @patch('system.extractors.extractor.extract_schema_examples')
    @patch('system.extractors.extractor.get_required_fields')
    @patch('system.extractors.extractor.extract_document_sentences')
    def test_extract_to_schema_no_sentences(
        self, mock_sentences, mock_required, mock_examples, mock_server
    ) -> None:
        """文書に文がない場合ValueError"""
        mock_server.return_value = True
        mock_examples.return_value = {"name": ["田中太郎"]}
        mock_required.return_value = ["name"]
        mock_sentences.return_value = []

        with pytest.raises(ValueError, match="No sentences found in document"):
            extract_to_schema(
                document_path=str(self.document_path),
                schema_path=str(self.schema_path),
                output_path=str(self.output_path)
            )

    @patch('system.extractors.extractor.check_similarity_server')
    def test_extract_to_schema_file_not_found(self, mock_server) -> None:
        """存在しないファイルの場合"""
        mock_server.return_value = True
        
        with pytest.raises(FileNotFoundError):
            extract_to_schema(
                document_path="/nonexistent/document.md",
                schema_path=str(self.schema_path),
                output_path=str(self.output_path)
            )

    @patch('system.extractors.extractor.check_similarity_server')
    @patch('system.extractors.extractor.extract_schema_examples')
    @patch('system.extractors.extractor.get_required_fields')
    @patch('system.extractors.extractor.extract_document_sentences')
    @patch('system.extractors.extractor.find_best_matches')
    @patch('system.extractors.extractor.populate_schema')
    @patch('system.extractors.extractor.validate_populated_schema')
    @patch('system.extractors.extractor.save_populated_schema')
    @patch('system.extractors.extractor.calculate_overall_match_quality')
    def test_extract_to_schema_verbose_mode(
        self, 
        mock_quality, mock_save, mock_validate, mock_populate,
        mock_matches, mock_sentences, mock_required, mock_examples, mock_server
    ) -> None:
        """詳細出力モードのテスト"""
        # モック設定
        mock_server.return_value = True
        mock_examples.return_value = {"name": ["田中太郎"]}
        mock_required.return_value = ["name"]
        mock_sentences.return_value = ["田中太郎は25歳です。"]
        mock_matches.return_value = {
            "name": [{"matched_sentence": "田中太郎は25歳です。", "similarity": 0.9}]
        }
        mock_populate.return_value = {"name": "田中太郎"}
        mock_validate.return_value = {"is_valid": True, "errors": [], "warnings": []}
        mock_quality.return_value = {"average_similarity": 0.9, "coverage_ratio": 1.0}

        # 詳細モードで実行
        result = extract_to_schema(
            document_path=str(self.document_path),
            schema_path=str(self.schema_path),
            output_path=str(self.output_path),
            verbose=True
        )

        # 成功することを確認
        assert result["success"] is True

    @patch('system.extractors.extractor.check_similarity_server')
    @patch('system.extractors.extractor.extract_schema_examples')
    @patch('system.extractors.extractor.get_required_fields')
    @patch('system.extractors.extractor.extract_document_sentences')
    @patch('system.extractors.extractor.find_best_matches')
    @patch('system.extractors.extractor.populate_schema')
    @patch('system.extractors.extractor.validate_populated_schema')
    @patch('system.extractors.extractor.save_populated_schema')
    @patch('system.extractors.extractor.calculate_overall_match_quality')
    def test_extract_to_schema_with_parameters(
        self, 
        mock_quality, mock_save, mock_validate, mock_populate,
        mock_matches, mock_sentences, mock_required, mock_examples, mock_server
    ) -> None:
        """パラメータ指定のテスト"""
        # モック設定
        mock_server.return_value = True
        mock_examples.return_value = {"name": ["田中太郎"]}
        mock_required.return_value = ["name"]
        mock_sentences.return_value = ["田中太郎は25歳です。"]
        mock_matches.return_value = {
            "name": [{"matched_sentence": "田中太郎は25歳です。", "similarity": 0.9}]
        }
        mock_populate.return_value = {"name": "田中太郎"}
        mock_validate.return_value = {"is_valid": True, "errors": [], "warnings": []}
        mock_quality.return_value = {"average_similarity": 0.9, "coverage_ratio": 1.0}

        # カスタムパラメータで実行
        result = extract_to_schema(
            document_path=str(self.document_path),
            schema_path=str(self.schema_path),
            output_path=str(self.output_path),
            threshold=0.8,
            max_matches=5
        )

        # find_best_matchesが正しいパラメータで呼ばれたことを確認
        mock_matches.assert_called_once_with(
            document_sentences=["田中太郎は25歳です。"],
            schema_examples={"name": ["田中太郎"]},
            threshold=0.8,
            max_matches_per_field=5
        )