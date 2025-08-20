# pytest仕様書

## メタデータ
```yaml
metadata:
  version: "1.0.0"
  status: "draft"
  last_updated: "2024-01-15"
  author: "TDW Team"
  file_type: "specification"
```

## 概要

TDWシステムにおけるpytestファイルの仕様を定義します。各スキーマに対応するpytestファイルがスキーマ・pytestペアを構成し、品質保証の透明性を確保します。

## 基本原則

### 1. スキーマ・pytestペア原則
- 各スキーマファイルには対応するpytestファイルが必須
- ペア関係は明示的にスキーマ内で指定

### 2. 透明な品質検査
- 全ての品質検査ロジックをpytestファイル内に記述
- ブラックボックス化を避ける
- 何がテストされているか一目瞭然

### 3. 標準pytest準拠
- 標準的なpytestワークフローを維持
- pytest-cov、pytest-xdistなど標準ツールと互換性保持

## ファイル配置仕様

### 同一ディレクトリ構造
```
workspace/library/
├── conftest.py           # 全体共通フィクスチャ
├── test_helpers/         # pytest共通コード
│   ├── __init__.py
│   ├── fixtures.py       # 共通フィクスチャ
│   ├── validators.py     # SchemaValidator等
│   └── test_data.py      # 共通テストデータ
└── novels/
    ├── character.yaml
    ├── test_character.py
    ├── plot.yaml
    ├── test_plot.py
    └── conftest.py       # novels固有フィクスチャ
```

### 命名規則
- スキーマファイル: `{name}.yaml`
- pytestファイル: `test_{name}.py`
- 同一ディレクトリ内でペア配置

## pytestファイルの構造仕様

### 1. 基本構造
```python
"""
{スキーマ名}のpytestファイル

対応スキーマ: {name}.yaml (同一ディレクトリ)
実行コマンド: pytest test_{name}.py -v
"""

import pytest
import yaml
from pathlib import Path
from pydantic import ValidationError

# 共通コードのインポート
from ..test_helpers.validators import SchemaValidator
from ..test_helpers.fixtures import common_validator, sample_textlint
from system.cli_tools.validation.textlint_wrapper import TextlintWrapper


class Test{ClassName}Schema:
    """
    {スキーマ名}スキーマのテストクラス
    """
    
    @pytest.fixture
    def schema_path(self):
        """対応するスキーマファイルのパス（同一ディレクトリ）"""
        return Path(__file__).parent / "{name}.yaml"
    
    @pytest.fixture
    def validator(self, schema_path):
        """スキーマバリデーター"""
        return SchemaValidator(schema_path)
    
    @pytest.fixture
    def sample_data(self):
        """テスト用サンプルデータ"""
        return {
            # スキーマに対応する有効なサンプルデータ
        }
    
    def test_schema_structure_validation(self, validator, sample_data):
        """スキーマ構造の検証"""
        result = validator.validate(sample_data)
        assert result.is_valid
    
    def test_required_fields_validation(self, validator):
        """必須フィールドの検証"""
        # 必須フィールドが欠けているデータでテスト
        pass
    
    def test_field_constraints_validation(self, validator):
        """フィールド制約の検証"""
        # 文字数制限、型制約等のテスト
        pass
    
    def test_text_quality_validation(self, validator, sample_data):
        """文章品質の検証（textlint等）"""
        # textlint等による文章品質チェック
        pass
    
    def test_business_logic_validation(self, validator, sample_data):
        """ビジネスロジックの検証"""
        # スキーマ固有のビジネスルール検証
        pass
```

### 2. 必須テストメソッド

#### 構造検証（必須）
```python
def test_schema_structure_validation(self, validator, sample_data):
    """Pydanticによるスキーマ構造検証"""
    result = validator.validate(sample_data)
    assert result.is_valid
    assert len(result.errors) == 0
```

#### 必須フィールド検証（必須）
```python
def test_required_fields_validation(self, validator):
    """必須フィールドの存在確認"""
    incomplete_data = {
        # 必須フィールドを意図的に除外
    }
    result = validator.validate(incomplete_data)
    assert not result.is_valid
    assert "required" in str(result.errors)
```

#### 制約検証（必須）
```python
def test_field_constraints_validation(self, validator):
    """フィールド制約（型、長さ、範囲等）の検証"""
    invalid_data = {
        # 制約違反データ
    }
    result = validator.validate(invalid_data)
    assert not result.is_valid
```

### 3. オプションテストメソッド

#### 文章品質検証
```python
def test_text_quality_validation(self, sample_data):
    """textlintによる文章品質検証"""
    textlint = TextlintWrapper()
    
    for field_name, content in sample_data.items():
        if isinstance(content, str) and len(content) > 10:
            result = textlint.check(content)
            assert len(result.errors) == 0, f"Text quality issues in {field_name}: {result.errors}"
```

#### 一貫性検証
```python
def test_consistency_validation(self, sample_data):
    """データ一貫性の検証"""
    # スキーマ固有の一貫性ルール
    # 例：キャラクターの年齢と経歴の整合性
    pass
```

#### パフォーマンス検証
```python
def test_performance_validation(self, validator, sample_data):
    """検証処理のパフォーマンステスト"""
    import time
    
    start_time = time.time()
    result = validator.validate(sample_data)
    end_time = time.time()
    
    assert (end_time - start_time) < 1.0  # 1秒以内
    assert result.is_valid
```

## 実装仕様

### 1. SchemaValidator クラス
```python
from system.cli_tools.validation.schema_validator import SchemaValidator

validator = SchemaValidator("path/to/schema.yaml")
result = validator.validate(data)

# 結果オブジェクト
class ValidationResult:
    is_valid: bool
    errors: List[str]
    warnings: List[str]
    data: dict  # 検証済みデータ
```

### 2. TextlintWrapper クラス
```python
from system.cli_tools.validation.textlint_wrapper import TextlintWrapper

textlint = TextlintWrapper()
result = textlint.check(text, config=".textlintrc")

# 結果オブジェクト
class TextlintResult:
    errors: List[TextlintError]
    warnings: List[TextlintWarning]
    is_clean: bool
```

### 3. テストデータ管理
```python
@pytest.fixture
def valid_sample_data():
    """有効なサンプルデータ"""
    return yaml.safe_load(Path("test_data/valid_character.yaml").read_text())

@pytest.fixture
def invalid_sample_data():
    """無効なサンプルデータ（制約違反）"""
    return yaml.safe_load(Path("test_data/invalid_character.yaml").read_text())
```

## テスト実行仕様

### 1. 単体実行
```bash
# ディレクトリに移動してから実行（推奨）
cd workspace/library/novels/
pytest test_character.py -v

# または絶対パスで実行
pytest workspace/library/novels/test_character.py -v
```

### 2. カテゴリ実行
```bash
# 小説関連スキーマ全体
cd workspace/library/
pytest novels/ -v

# 全スキーマテスト
cd workspace/library/
pytest -v
```

### 3. カバレッジ測定
```bash
cd workspace/library/
pytest --cov=system.cli_tools --cov-report=html
```

### 4. ファイル指定実行（新機能）
```bash
# 任意のYAMLファイルをテスト
cd workspace/library/novels/
pytest test_character.py --target-file ../../projects/my_novel/outputs/characters/hero.yaml -v

# 複数ファイルの一括テスト
pytest test_character.py --target-dir ../../projects/my_novel/outputs/characters/ -v
```

## エラーハンドリング仕様

### 1. 検証エラーの分類
```python
class ValidationErrorType(Enum):
    STRUCTURE_ERROR = "structure"      # スキーマ構造違反
    CONSTRAINT_ERROR = "constraint"    # 制約違反
    QUALITY_ERROR = "quality"         # 品質基準違反
    CONSISTENCY_ERROR = "consistency"  # 一貫性違反
```

### 2. エラーメッセージ形式
```python
{
    "error_type": "constraint",
    "field": "basic_info.age",
    "message": "年齢は0以上150以下である必要があります",
    "value": -5,
    "constraint": "ge=0, le=150"
}
```

### 3. 段階的エラー報告
```python
# 軽微なエラー → 警告として継続
# 重大なエラー → テスト失敗
# 致命的エラー → 例外発生
```

## 拡張仕様

### 1. カスタムバリデーター
```python
def test_custom_mbti_validation(self, sample_data):
    """MBTI形式の独自検証"""
    mbti = sample_data.get("psychology", {}).get("mbti_type")
    if mbti:
        assert re.match(r"^[EI][SN][TF][JP]$", mbti)
```

### 2. 外部API連携テスト
```python
def test_external_service_validation(self, sample_data):
    """外部サービス連携の検証"""
    # MiniLMサーバーとの連携テストなど
    pass
```

### 3. 統合テスト
```python
def test_integration_with_other_schemas(self, sample_data):
    """他スキーマとの統合テスト"""
    # キャラクターとプロットの整合性など
    pass
```

## 共通コード管理仕様

### 1. 全体共通フィクスチャ（library/conftest.py）
```python
"""
全てのスキーマテストで利用可能な共通フィクスチャ
"""
import pytest
from pathlib import Path
from ..test_helpers.validators import SchemaValidator
from ..test_helpers.fixtures import create_validator

@pytest.fixture
def base_schema_path():
    """基本スキーマパスのベース"""
    return Path(__file__).parent

@pytest.fixture
def common_validator():
    """共通バリデーター（全体で使用可能）"""
    return create_validator()
```

### 2. 共通ヘルパー（library/test_helpers/）
```python
# test_helpers/validators.py
from system.cli_tools.validation.schema_validator import SchemaValidator

def create_validator(schema_path=None):
    """共通バリデーター作成"""
    return SchemaValidator(schema_path) if schema_path else None

# test_helpers/fixtures.py
import pytest

@pytest.fixture
def sample_textlint():
    """共通textlintラッパー"""
    from system.cli_tools.validation.textlint_wrapper import TextlintWrapper
    return TextlintWrapper()
```

### 3. カテゴリ固有フィクスチャ（novels/conftest.py）
```python
"""
小説カテゴリ固有のフィクスチャ
"""
import pytest
from pathlib import Path

@pytest.fixture
def novels_test_data():
    """小説テスト用データ"""
    return {
        "character_samples": Path(__file__).parent / "test_data",
        "plot_samples": Path(__file__).parent / "plot_data"
    }
```

## 実例：キャラクタースキーマのpytestファイル

```python
"""
character.yamlのpytestファイル

対応スキーマ: character.yaml (同一ディレクトリ)
実行コマンド: pytest test_character.py -v
"""

import pytest
import yaml
import re
from pathlib import Path

# 共通コードのインポート
from ..test_helpers.validators import SchemaValidator
from ..test_helpers.fixtures import sample_textlint


class TestCharacterSchema:
    """
    キャラクタースキーマのテストクラス
    """
    
    @pytest.fixture
    def schema_path(self):
        """同一ディレクトリのcharacter.yamlを参照"""
        return Path(__file__).parent / "character.yaml"
    
    @pytest.fixture
    def validator(self, schema_path):
        return SchemaValidator(schema_path)
    
    @pytest.fixture
    def valid_character_data(self):
        return {
            "basic_info": {
                "name": "田中 花子",
                "age": 25,
                "gender": "女性",
                "occupation": "看護師"
            },
            "psychology": {
                "mbti_type": "ESFJ",
                "core_values": ["他者への奉仕", "家族の絆", "安定した生活"],
                "internal_conflicts": "理想と現実のギャップに悩む"
            },
            "behavioral_patterns": {
                "speech_patterns": ["です・ます調", "相手を気遣う言葉"],
                "habitual_actions": ["髪を触る癖", "メモを取る習慣"],
                "decision_making": "他者の意見を重視しつつ慎重に判断"
            }
        }
    
    def test_schema_structure_validation(self, validator, valid_character_data):
        """スキーマ構造の検証"""
        result = validator.validate(valid_character_data)
        assert result.is_valid
        assert len(result.errors) == 0
    
    def test_required_fields_validation(self, validator):
        """必須フィールドの検証"""
        incomplete_data = {
            "basic_info": {
                "name": "田中 花子"
                # age, gender, occupation が欠落
            }
        }
        result = validator.validate(incomplete_data)
        assert not result.is_valid
        assert "required" in str(result.errors).lower()
    
    def test_mbti_format_validation(self, validator):
        """MBTI形式の検証"""
        invalid_mbti_data = {
            "basic_info": {
                "name": "田中 花子",
                "age": 25,
                "gender": "女性",
                "occupation": "看護師"
            },
            "psychology": {
                "mbti_type": "INVALID",  # 無効なMBTI形式
                "core_values": ["価値観1"],
                "internal_conflicts": "葛藤の説明"
            }
        }
        result = validator.validate(invalid_mbti_data)
        assert not result.is_valid
    
    def test_age_constraint_validation(self, validator):
        """年齢制約の検証"""
        invalid_age_data = {
            "basic_info": {
                "name": "田中 花子",
                "age": -5,  # 無効な年齢
                "gender": "女性",
                "occupation": "看護師"
            }
        }
        result = validator.validate(invalid_age_data)
        assert not result.is_valid
    
    def test_text_quality_validation(self, valid_character_data):
        """文章品質の検証"""
        textlint = TextlintWrapper()
        
        # 内的葛藤の文章品質をチェック
        internal_conflicts = valid_character_data["psychology"]["internal_conflicts"]
        result = textlint.check(internal_conflicts)
        assert result.is_clean, f"Text quality issues: {result.errors}"
    
    def test_character_consistency_validation(self, valid_character_data):
        """キャラクター設定の一貫性検証"""
        # 職業と年齢の整合性
        age = valid_character_data["basic_info"]["age"]
        occupation = valid_character_data["basic_info"]["occupation"]
        
        if occupation == "看護師":
            assert age >= 18, "看護師は18歳以上である必要があります"
        
        # MBTIと行動パターンの整合性（簡略化）
        mbti = valid_character_data["psychology"]["mbti_type"]
        speech_patterns = valid_character_data["behavioral_patterns"]["speech_patterns"]
        
        if mbti.startswith("E"):  # 外向型
            assert any("相手" in pattern for pattern in speech_patterns), \
                "外向型は他者を意識した言葉遣いが期待されます"
```

## 関連仕様

- [schema_spec.md](schema_spec.md) - スキーマ構造仕様
- [instructions_spec.md](instructions_spec.md) - タスク定義仕様
- [cli_tools_spec.md](cli_tools_spec.md) - CLIツール仕様

## 変更履歴

- v1.0.0: 初版作成
  - 基本構造とテストメソッド仕様を定義
  - 実例としてキャラクタースキーマのpytestを追加
  - エラーハンドリングと拡張仕様を明記