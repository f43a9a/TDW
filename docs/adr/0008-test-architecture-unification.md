# ADR-0008: テストアーキテクチャの統合化

## Status
Accepted  
(Supersedes ADR-0001 and ADR-0002)

## Context

ADR-0001とADR-0002で設計されたテスト分離アーキテクチャは実装後、以下の問題が顕在化した：

### 従来アーキテクチャの問題
1. **分散によるわかりにくさ**: テストが複数の場所に散在
   - `/workspace/library/schemas/novels/test_*.py`
   - `/workspace/library/instructions/test_*.py` 
   - `/workspace/library/helpers/pytest/perplexity/test_*.py`

2. **重複コード**: 環境変数処理、フィクスチャ定義が各テストで重複

3. **スキーマ固有の制約**: 特定スキーマに依存したテスト実装

4. **保守コスト**: 新しいテストタイプ追加時の複数ファイル更新

5. **実行の煩雑さ**: ファイルパスが深く、pytestコマンドが複雑

## Decision

テストアーキテクチャを**統合型**に変更する：

### 新しい統一構造
```
workspace/library/tests/
├── conftest.py              # 統一された共通フィクスチャ
├── schema_validation.py     # 汎用スキーマ検証
├── textlint_quality.py      # 汎用textlint品質チェック
└── perplexity_quality.py    # 汎用パープレキシティ評価
```

### 設計原則

#### 1. 汎用化原則
- スキーマ固有の実装を排除
- 環境変数によるターゲット指定
- 任意のファイル・スキーマに対応

#### 2. 共通化原則  
- 重複するフィクスチャを`conftest.py`に集約
- 環境変数処理の標準化
- 一貫した実行インターフェース

#### 3. 単一責任維持
- 各テストファイルは単一の品質側面を担当
- UNIX哲学の単一責任原則を維持

### 環境変数インターフェース
```bash
# 共通変数
TARGET_FILE="path/to/file"
TEST_DATA_DIR="path/to/test_data"

# スキーマ検証用
SCHEMA_FILE="path/to/schema.yaml"

# パープレキシティ用  
PERPLEXITY_THRESHOLD_FULL="100.0"
PERPLEXITY_THRESHOLD_PARAGRAPH="150.0"
PERPLEXITY_THRESHOLD_SENTENCE="250.0"
```

### 実行例
```bash
# 任意のファイルに対するパープレキシティテスト
TARGET_FILE="artifacts/articles/luna_introduction_article.md" \
PERPLEXITY_THRESHOLD_FULL="200.0" \
pytest workspace/library/tests/perplexity_quality.py -v

# 任意のスキーマ検証
SCHEMA_FILE="workspace/library/schemas/novels/character_schema.yaml" \
TEST_DATA_DIR="workspace/library/schemas/novels/test_data" \
pytest workspace/library/tests/schema_validation.py -v
```

## Consequences

### 良い点
1. **わかりやすさ**
   - 全テストが一箇所に集約
   - 統一されたインターフェース

2. **保守性向上**
   - 重複コード排除
   - フィクスチャの一元管理

3. **再利用性**
   - 任意のファイル・スキーマに対応
   - スキーマ追加時の実装不要

4. **実行簡素化**
   - 短いパス
   - 一貫したコマンド

5. **拡張性**
   - 新しいテストタイプの追加が容易
   - 既存テストへの影響なし

### 悪い点
1. **環境変数依存**
   - 実行時に適切な環境変数設定が必要
   - 設定ミスによるエラーリスク

2. **スキーマとの距離**
   - テストファイルがスキーマから物理的に離れる
   - ペア関係の視認性低下

3. **初期学習コスト**
   - 新しいインターフェースの習得
   - 環境変数パターンの理解

### 移行への影響
1. **既存ファイルの削除**
   - スキーマディレクトリから`test_*.py`削除
   - `conftest.py`の削除（重複排除）
   - `__init__.py`の削除（不要なパッケージ化の排除）

2. **実行方法の変更**
   - 環境変数ベースの実行に変更
   - pytestコマンドの統一

## Alternatives Considered

### 1. 分離アーキテクチャ維持
- **却下理由**: 分散による保守性低下、重複コード
- **問題**: 新しいテストタイプ追加時の複数ファイル更新

### 2. スキーマディレクトリ内統合
- **却下理由**: スキーマ固有実装への逆戻り
- **問題**: 汎用性の欠如、再利用性の低下

### 3. 部分統合
- **却下理由**: 中途半端な解決策
- **問題**: 依然として分散問題が残存

## 実装詳細

### フィクスチャ統合
```python
# conftest.py
@pytest.fixture
def target_file():
    """汎用：テスト対象ファイルを環境変数から取得"""
    file_path = os.getenv('TARGET_FILE')
    if file_path and Path(file_path).exists():
        return Path(file_path)
    pytest.skip("Target file not specified...")

@pytest.fixture
def perplexity_thresholds():
    """パープレキシティ閾値を環境変数から取得"""
    return {
        'full_text': float(os.getenv('PERPLEXITY_THRESHOLD_FULL', '100.0')),
        'paragraph': float(os.getenv('PERPLEXITY_THRESHOLD_PARAGRAPH', '150.0')),
        'sentence': float(os.getenv('PERPLEXITY_THRESHOLD_SENTENCE', '250.0'))
    }
```

### テストファイル簡素化
```python
# perplexity_quality.py
class TestPerplexity:
    def test_full_text(self, target_file, perplexity_thresholds):
        # 共通フィクスチャを活用した簡潔な実装
```

## 関連
- ADR-0001: ディレクトリ構造の設計（Superseded）
- ADR-0002: UNIX哲学に基づくテスト分離（Superseded）
- ADR-0006: パープレキシティスコア化機能のアーキテクチャ設計
- ADR-0007: パープレキシティ実装決定

## 変更履歴
- 2025-08-17: 初版作成（テスト統合化完了後）
  - テストアーキテクチャを分離型から統合型に変更
  - 環境変数ベースの汎用インターフェース導入
  - 共通フィクスチャによる重複コード排除
  - ADR-0001, ADR-0002を置き換え