"""テストデータファイル管理ヘルパー

動的生成ではなく、実際のYAMLファイルを読み込む方式で
スキーマとの整合性を保証します。
"""

from pathlib import Path
from typing import Any, Dict

import yaml


def load_test_data(file_path: Path) -> Dict[str, Any]:
    """テストデータファイルを読み込み

    Args:
        file_path: YAMLテストデータファイルのパス

    Returns:
        読み込まれたデータ

    Raises:
        FileNotFoundError: ファイルが見つからない場合
        ValueError: YAML形式が無効な場合
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
            if data is None:
                return {}
            if not isinstance(data, dict):
                raise ValueError(f"Expected dictionary in YAML file, got {type(data)}")
            return data
    except FileNotFoundError as e:
        raise FileNotFoundError(f"Test data file not found: {file_path}") from e
    except yaml.YAMLError as e:
        raise ValueError(f"Invalid YAML in test data file: {e}") from e


def load_test_data_set(directory: Path, pattern: str = "*.yaml") -> Dict[str, Dict[str, Any]]:
    """ディレクトリ内の複数テストデータファイルを読み込み

    Args:
        directory: テストデータディレクトリ
        pattern: ファイル名パターン

    Returns:
        ファイル名（拡張子なし）をキーとするテストデータ辞書
    """
    if not directory.exists():
        raise FileNotFoundError(f"Test data directory not found: {directory}")

    test_data = {}
    for file_path in directory.glob(pattern):
        file_key = file_path.stem  # 拡張子なしのファイル名
        test_data[file_key] = load_test_data(file_path)

    return test_data


def find_test_data_dir(schema_dir: Path, data_type: str) -> Path:
    """スキーマディレクトリからテストデータディレクトリを探す

    Args:
        schema_dir: スキーマファイルがあるディレクトリ
        data_type: データタイプ（valid, invalid等）

    Returns:
        テストデータディレクトリのパス
    """
    return schema_dir / "test_data" / data_type
