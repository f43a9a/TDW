"""test_data.pyのテスト"""

import tempfile
from pathlib import Path
from typing import Any, Dict

import pytest
import yaml

from system.library.utils.test_data import (
    find_test_data_dir,
    load_test_data,
    load_test_data_set,
)


class TestLoadTestData:
    """load_test_data関数のテスト"""

    def test_load_valid_yaml_file(self) -> None:
        """有効なYAMLファイルの読み込みテスト"""
        test_data = {
            "name": "Test User",
            "age": 30,
            "tags": ["python", "testing"]
        }
        
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.yaml',
            delete=False
        ) as f:
            yaml.dump(test_data, f)
            file_path = Path(f.name)
        
        try:
            result = load_test_data(file_path)
            
            assert result == test_data
            assert result["name"] == "Test User"
            assert result["age"] == 30
            assert result["tags"] == ["python", "testing"]
        finally:
            file_path.unlink()

    def test_load_empty_yaml_file(self) -> None:
        """空のYAMLファイルの読み込みテスト"""
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.yaml',
            delete=False
        ) as f:
            # 空のファイル
            file_path = Path(f.name)
        
        try:
            result = load_test_data(file_path)
            assert result == {}
        finally:
            file_path.unlink()

    def test_load_nonexistent_file(self) -> None:
        """存在しないファイルの読み込みテスト"""
        nonexistent_path = Path("/nonexistent/test_data.yaml")
        
        with pytest.raises(FileNotFoundError) as exc_info:
            load_test_data(nonexistent_path)
        
        assert "Test data file not found" in str(exc_info.value)

    def test_load_invalid_yaml_file(self) -> None:
        """無効なYAMLファイルの読み込みテスト"""
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.yaml',
            delete=False
        ) as f:
            f.write("invalid: yaml: content: [")
            file_path = Path(f.name)
        
        try:
            with pytest.raises(ValueError) as exc_info:
                load_test_data(file_path)
            
            assert "Invalid YAML in test data file" in str(exc_info.value)
        finally:
            file_path.unlink()

    def test_load_yaml_with_null_content(self) -> None:
        """null内容のYAMLファイルの読み込みテスト"""
        with tempfile.NamedTemporaryFile(
            mode='w',
            suffix='.yaml',
            delete=False
        ) as f:
            f.write("null")
            file_path = Path(f.name)
        
        try:
            result = load_test_data(file_path)
            assert result == {}
        finally:
            file_path.unlink()


class TestLoadTestDataSet:
    """load_test_data_set関数のテスト"""

    def test_load_multiple_yaml_files(self) -> None:
        """複数のYAMLファイルの読み込みテスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            test_dir = Path(temp_dir)
            
            # テストデータファイルを作成
            test_data_1 = {"name": "User1", "type": "valid"}
            test_data_2 = {"name": "User2", "type": "invalid"}
            
            file1 = test_dir / "valid_user.yaml"
            file2 = test_dir / "invalid_user.yaml"
            
            with open(file1, 'w') as f:
                yaml.dump(test_data_1, f)
            with open(file2, 'w') as f:
                yaml.dump(test_data_2, f)
            
            result = load_test_data_set(test_dir)
            
            assert len(result) == 2
            assert "valid_user" in result
            assert "invalid_user" in result
            assert result["valid_user"] == test_data_1
            assert result["invalid_user"] == test_data_2

    def test_load_with_custom_pattern(self) -> None:
        """カスタムパターンでの読み込みテスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            test_dir = Path(temp_dir)
            
            # 異なる拡張子のファイルを作成
            yaml_file = test_dir / "test.yaml"
            yml_file = test_dir / "test.yml"
            txt_file = test_dir / "test.txt"
            
            test_data = {"test": "data"}
            
            with open(yaml_file, 'w') as f:
                yaml.dump(test_data, f)
            with open(yml_file, 'w') as f:
                yaml.dump(test_data, f)
            with open(txt_file, 'w') as f:
                f.write("not yaml")
            
            # .yamlファイルのみ読み込み
            result = load_test_data_set(test_dir, "*.yaml")
            
            assert len(result) == 1
            assert "test" in result

    def test_load_from_nonexistent_directory(self) -> None:
        """存在しないディレクトリからの読み込みテスト"""
        nonexistent_dir = Path("/nonexistent/directory")
        
        with pytest.raises(FileNotFoundError) as exc_info:
            load_test_data_set(nonexistent_dir)
        
        assert "Test data directory not found" in str(exc_info.value)

    def test_load_from_empty_directory(self) -> None:
        """空のディレクトリからの読み込みテスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            test_dir = Path(temp_dir)
            
            result = load_test_data_set(test_dir)
            
            assert result == {}


class TestFindTestDataDir:
    """find_test_data_dir関数のテスト"""

    def test_find_test_data_dir_structure(self) -> None:
        """テストデータディレクトリのパス構造テスト"""
        schema_dir = Path("/path/to/schemas")
        data_type = "valid"
        
        result = find_test_data_dir(schema_dir, data_type)
        
        expected = schema_dir / "test_data" / data_type
        assert result == expected

    def test_find_test_data_dir_different_types(self) -> None:
        """異なるデータタイプでのテスト"""
        schema_dir = Path("/path/to/schemas")
        
        valid_dir = find_test_data_dir(schema_dir, "valid")
        invalid_dir = find_test_data_dir(schema_dir, "invalid")
        edge_cases_dir = find_test_data_dir(schema_dir, "edge_cases")
        
        assert valid_dir == schema_dir / "test_data" / "valid"
        assert invalid_dir == schema_dir / "test_data" / "invalid"
        assert edge_cases_dir == schema_dir / "test_data" / "edge_cases"


class TestIntegration:
    """統合テスト"""

    def test_full_workflow(self) -> None:
        """完全なワークフローのテスト"""
        with tempfile.TemporaryDirectory() as temp_dir:
            # スキーマディレクトリ構造を作成
            schema_dir = Path(temp_dir) / "character_schema"
            test_data_dir = find_test_data_dir(schema_dir, "valid")
            test_data_dir.mkdir(parents=True)
            
            # テストデータファイルを作成
            test_files = {
                "simple_character.yaml": {
                    "name": "Alice",
                    "age": 25,
                    "personality": "friendly"
                },
                "complex_character.yaml": {
                    "name": "Bob",
                    "age": 30,
                    "skills": ["programming", "design"],
                    "background": {
                        "birthplace": "Tokyo",
                        "education": "University"
                    }
                }
            }
            
            for filename, data in test_files.items():
                file_path = test_data_dir / filename
                with open(file_path, 'w') as f:
                    yaml.dump(data, f)
            
            # load_test_data_setで全ファイルを読み込み
            loaded_data = load_test_data_set(test_data_dir)
            
            assert len(loaded_data) == 2
            assert "simple_character" in loaded_data
            assert "complex_character" in loaded_data
            assert loaded_data["simple_character"]["name"] == "Alice"
            assert loaded_data["complex_character"]["skills"] == ["programming", "design"]
            
            # 個別ファイルも読み込み可能
            single_file = test_data_dir / "simple_character.yaml"
            single_data = load_test_data(single_file)
            assert single_data == test_files["simple_character.yaml"]