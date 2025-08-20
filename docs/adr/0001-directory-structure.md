# ADR-0001: ディレクトリ構造の設計

## Status
Superseded by ADR-0008

## Context
TDWシステムは以下の多様な要素を管理する必要がある：
- スキーマとそのテストファイル
- プロジェクト固有のファイル
- 再利用可能なリソース
- システム実装コード
- 要約システムのデータと実装

当初は機能別にフラットに配置していたが、以下の問題が発生：
- スキーマ、リソース、プロジェクトが似た性質なのに散在
- データ（YAML）と実装（Python）が混在
- スキーマとpytestのペア関係が不明瞭
- 要約システムのファイル配置場所が不明確

## Decision
以下の3層構造を採用する：

```
TDW/
├── workspace/    # 作業領域（データ・設定・成果物）
├── system/       # システムコンポーネント（実装）
└── docs/         # ドキュメント
```

### workspace/ の設計
作業に関連するすべてのデータを統合：
- **projects/** - アクティブなプロジェクト
- **library/** - 共有可能な知的資産
  - **データファイル** (.yaml, .md):
    - **schemas/** - カテゴリ別スキーマとテスト
      - novels/ - 小説向けスキーマ・テスト
      - blogs/ - ブログ向けスキーマ・テスト
      - technical/ - 技術文書向けスキーマ・テスト
    - instructions/ - タスクテンプレート
    - summarization/ - 要約用データ
    - resources/ - 再利用可能な成果物
    - knowledge/ - ナレッジベース
  - **Python実装** (.py):
    - **helpers/** - 実装コード統合
      - pytest/ - pytest関連実装
- **examples/** - サンプルプロジェクト

### system/ の設計
実装コードを集約：
- **server/** - FastAPIサーバー（重い処理用）
- **tests/** - システムテスト
- **cli/** - 統合CLI（将来拡張）

### pytest中心アーキテクチャの採用
TDWは基本的にpytestを実行するシステムであることから、実装コードをworkspace/library/内に配置：
- **helpers/pytest/** - pytest関連実装の統合
  - fixtures.py - 共通フィクスチャ
  - validators.py - スキーマバリデーター
  - test_data.py - テストデータ生成
  - plugins/ - pytest専用プラグイン
    - textlint_wrapper.py - textlint統合

### スキーマ・pytestペアの配置
```
TDW/
├── .textlintrc           # 全体デフォルトlint設定
├── pyproject.toml        # Python設定（mypy, black, ruff）
└── workspace/library/
    ├── .textlintrc       # library共通lint設定
    ├── conftest.py       # 全体共通フィクスチャ
    ├── helpers/          # Python実装コード統合
    │   └── pytest/       # pytest関連実装
    │       ├── fixtures.py
    │       ├── validators.py
    │       ├── test_data.py
    │       └── plugins/  # pytest専用プラグイン
    │           └── textlint_wrapper.py
    └── schemas/          # カテゴリ別スキーマ・テスト統合
        ├── novels/
        │   ├── .textlintrc        # 小説特化lint設定
        │   ├── character_schema.yaml
        │   ├── test_character.py
        │   ├── plot_schema.yaml
        │   ├── test_plot.py
        │   └── conftest.py        # novels固有フィクスチャ
        ├── blogs/
        │   ├── .textlintrc        # ブログ特化lint設定
        │   ├── article_schema.yaml
        │   ├── test_article.py
        │   └── conftest.py        # blogs固有フィクスチャ
        └── technical/
            ├── .textlintrc        # 技術文書特化lint設定
            ├── spec_schema.yaml
            ├── test_spec.py
            └── conftest.py        # technical固有フィクスチャ
```

同一ディレクトリ配置 + 階層的設定管理により：
- ペア関係が物理的に明確
- pytestの自動発見機能を最大活用
- 共通コードの階層的管理（全体 → カテゴリ固有）
- lint設定の階層的継承（全体 → library → カテゴリ）
- `pytest schemas/novels/` で簡単実行

## Consequences

### 良い点
1. **明確な責任分離**
   - workspace: データと設定
   - system: 実装コード
   - docs: ドキュメント

2. **library内の論理的分離**
   - **データファイル** (.yaml, .md): schemas/, instructions/, knowledge/, resources/, summarization/
   - **Python実装** (.py): helpers/
   - ファイル種別による直感的な配置

3. **実用的な配置**
   - スキーマとテストが別ディレクトリ（アルファベット順で混在しない）
   - プロジェクト単位での独立性
   - ライブラリの一元管理

4. **拡張性**
   - 新しいジャンルのスキーマ追加が容易
   - プロジェクトの追加・削除が独立
   - システムコンポーネントの追加が明確

5. **要約システムの統合**
   - データ: workspace/library/summarization/
   - 実装: system/server/（サーバー経由でのみ実行）
   - ローカルサーバーによる最適化

6. **pytestの階層的管理**
   - 全体共通: library/conftest.py, helpers/pytest/
   - カテゴリ固有: schemas/novels/conftest.py, schemas/blogs/conftest.py
   - 自動発見機能との完全互換

7. **lint設定の階層的管理**
   - 全体デフォルト: TDW/.textlintrc, pyproject.toml
   - library共通: workspace/library/.textlintrc
   - カテゴリ特化: schemas/novels/.textlintrc, schemas/blogs/.textlintrc
   - 自動継承による柔軟な設定

### 悪い点
1. **複数種類のファイルの混在**
   - 同じディレクトリにYAML、Python、設定ファイルが混在
   - ただし、機能的まとまりとペア関係の明確さを優先

2. **深いネスト**
   - 一部のパスが深くなる
   - ただし、論理的な整理を優先

3. **初期学習コスト**
   - 新規参加者が構造を理解するのに時間がかかる
   - ドキュメントで対応

## Alternatives Considered

### 代替案1: スキーマとテストを分離したパラレル構造
```
library/
├── schemas/novels/
│   ├── character.yaml
│   └── plot.yaml
└── tests/novels/
    ├── test_character.py
    └── test_plot.py
```
**却下理由**: pytestの自動発見を活用できず、実行が煩雑

### 代替案2: 機能別フラット構造
```
TDW/
├── schemas/
├── tests/
├── projects/
├── resources/
└── server/
```
**却下理由**: 似た性質のファイルが散在し、管理が困難

### 代替案3: プロジェクト中心構造
```
TDW/
└── projects/
    └── {project_name}/
        ├── schemas/
        ├── tests/
        └── outputs/
```
**却下理由**: 共有リソースの管理が困難、重複が発生

## 関連
- 要件定義書: プロジェクト構造セクション
- schema_spec.md: スキーマ配置の仕様
- instructions_spec.md: タスク定義の配置

## 変更履歴
- 2024-01-15: 初版作成
  - workspace/system/docs の3層構造を採用
  - スキーマとpytestのパラレル構造を決定
  - 要約システムの配置を明確化
- 2024-01-15: v2 - pytest自動発見対応
  - スキーマとpytestを同一ディレクトリに配置
  - pytestの自動発見機能を最大活用
  - 代替案の見直し（パラレル構造を却下に変更）
  - pytest共通コードの階層的管理を追加（conftest.py, test_helpers/）
  - lint設定ファイルの階層的配置を追加（.textlintrc, pyproject.toml）
- 2024-01-16: v3 - pytest中心アーキテクチャの完全採用
  - system/cli_tools/ を削除
  - 実装コードをworkspace/library/内のpytest_plugins/に移動
  - TDWがpytest中心システムであることを明確化
  - 要約システム実装をサーバー経由に統一
- 2024-01-16: v4 - schemas/ディレクトリ統合
  - library/内にschemas/ディレクトリを作成
  - 各カテゴリ（novels/, blogs/, technical/）をschemas/配下に統合
  - スキーマとテストの所在を明確化
  - pyproject.tomlのtestpathsを調整
- 2024-01-16: v5 - helpers/による実装コード統合
  - test_helpers/とpytest_plugins/をhelpers/pytest/に統合
  - データファイル(.yaml, .md)とPython実装(.py)の明確な分離
  - library/内でファイル種別による論理的配置を実現
  - 実装コードの探索性を大幅改善