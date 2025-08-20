"""共通pytestフィクスチャ"""

from pathlib import Path
from typing import Any, Callable, Optional

import pytest

from ..schemas import SchemaValidator

# clients ディレクトリからtextlint実装をインポート
try:
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '../clients/textlint'))
    from analysis_textlint import create_textlint_wrapper
    TEXTLINT_AVAILABLE = True
except ImportError:
    TEXTLINT_AVAILABLE = False


@pytest.fixture
def sample_textlint() -> Any:
    """TextlintWrapper

    textlintが利用可能でない場合は明示的に失敗します。
    フォールバックは禁止（CLAUDE.md 2.2 フォールバック禁止の原則）
    """
    if not TEXTLINT_AVAILABLE:
        raise ImportError("textlint wrapper is not available. Install textlint and configure properly.")

    wrapper = create_textlint_wrapper()
    if not wrapper:
        raise RuntimeError("Failed to create textlint wrapper. Check textlint installation and configuration.")

    return wrapper


@pytest.fixture
def base_schema_path() -> Path:
    """基本スキーマパスのベース

    テストファイルから相対的にスキーマディレクトリを参照
    """
    return Path(__file__).parent.parent


@pytest.fixture
def common_validator(base_schema_path: Path) -> Callable[[str, str], Any]:
    """共通バリデーター（パスが指定されていない場合）

    個別のテストで具体的なスキーマパスを指定して使用
    """
    def _create_validator(schema_name: str, category: str = "novels") -> Any:
        schema_path = base_schema_path / category / f"{schema_name}.yaml"
        return SchemaValidator(schema_path)

    return _create_validator


# 汎用的なテストデータのハードコーディングは禁止
# 各スキーマのtest_data/ディレクトリにYAMLファイルとして配置すること


@pytest.fixture
def textlint_config_finder() -> Callable[[Path], Optional[str]]:
    """最適なtextlint設定ファイルを探すヘルパー

    Returns:
        callable: 設定ファイルパスを返す関数
    """
    def _find_config(test_file_path: Path) -> Optional[str]:
        """テストファイルから上位ディレクトリを辿って最適な.textlintrcを見つける

        Args:
            test_file_path: テストファイルのパス

        Returns:
            str: 設定ファイルのパス、またはNone
        """
        current_dir = test_file_path.parent

        # 現在のディレクトリから上位に向かって検索
        for _ in range(5):  # 最大5階層まで
            config_path = current_dir / ".textlintrc"
            if config_path.exists():
                return str(config_path)

            parent = current_dir.parent
            if parent == current_dir:  # ルートに到達
                break
            current_dir = parent

        return None

    return _find_config


# 統合品質チェッカーは削除
# UNIX哲学違反：複数の責任を一つのツールに統合してはいけない
#
# 正しいアプローチ：
# - スキーマ検証: test_character_validation.py で単独実行
# - textlint検証: test_character_textlint.py で単独実行
# - 必要に応じてパイプラインで組み合わせ
