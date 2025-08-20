"""全体共通のpytestフィクスチャ

このファイルのフィクスチャは workspace/library/ 配下の
全てのテストで自動的に利用可能になります。
"""

from pathlib import Path
from typing import Any

import pytest

# 削除 - 必要に応じて個別テストでインポート


@pytest.fixture
def library_root() -> Path:
    """libraryディレクトリのルートパス

    Returns:
        Path: workspace/library/ のパス
    """
    return Path(__file__).parent


@pytest.fixture
def schema_loader(library_root: Path) -> Any:
    """スキーマファイルを動的に読み込むヘルパー

    Args:
        library_root: libraryディレクトリのパス

    Returns:
        callable: スキーマバリデーターを作成する関数
    """
    def _load_schema(category: str, schema_name: str) -> Any:
        """指定されたカテゴリとスキーマ名からバリデーターを作成

        Args:
            category: カテゴリ名（novels, blogs, technical）
            schema_name: スキーマ名（character, plot等）

        Returns:
            SchemaValidator: バリデーターインスタンス
        """
        schema_path = library_root / "schemas" / category / f"{schema_name}.yaml"
        return SchemaValidator(schema_path)

    return _load_schema




# pytest設定のカスタマイズ（将来的に --target-file オプション等を追加予定）
# 現在は設定なし
