# TDW Project Structure

## ディレクトリ構成

```
TDW/
├── workspace/library/              # 創作ワークスペース
│   ├── schemas/novels/             # 8つの基本スキーマ
│   ├── projects/                   # 実例プロジェクト
│   ├── tests/                      # 品質検証システム
│   ├── knowledge/storypatterns/    # 物語パターン知識ベース
│   └── instructions/               # ワークフロー定義
├── system/                         # コアシステム
│   ├── library/                    # ライブラリ群
│   ├── server/                     # MLサーバー群
│   └── cli/                        # CLIインターフェース
├── docs/                           # ドキュメント
├── artifacts/                      # 生成ファイル
├── .claude/                        # Claude開発設定
└── tests/                          # システムテスト
```

## 主要コンポーネント

### 1. schemas/novels/ - 基本スキーマ群

#### Core Schemas（コア4スキーマ）
```
├── overview_schema.yaml            # 作品概要設計
├── character_schema.yaml           # キャラクター心理設計  
├── plot_schema.yaml               # 物語構造設計
└── scene_schema.yaml              # シーン詳細設計
```

#### Extended Schemas（拡張4スキーマ）
```
├── style_schema.yaml              # 文体・表現設定
├── author_profile_schema.yaml     # 作家ペルソナ
├── location_schema.yaml           # 舞台・環境設定  
└── object_schema.yaml             # 重要オブジェクト設定
```

### 2. projects/ - 実例プロジェクト

#### projects/001/ - ファンタジー例
```
001/
├── 作品概要.yaml                   # Overview
├── 主人公キャラクター設定.yaml      # Character  
├── プロット構造設計.yaml           # Plot
├── シーン01_古い地図の発見.yaml     # Scene
├── 文体設定.yaml                   # Style
└── 失われた記憶の図書館.md         # Final Story
```

#### projects/002/ - 現代ドラマ例
```
002/
├── 作品概要.yaml                   # Overview
├── 美咲設定.yaml                   # Character (ISFJ)
├── 田中さん設定.yaml               # Character (ENFJ)  
├── ユウタ設定.yaml                 # Character (ESFP)
├── プロット展開.yaml               # Plot
├── シーン01_初遭遇.yaml            # Scene
├── シーン02_雨の日の転換.yaml      # Scene
├── シーン03_新しい始まり.yaml      # Scene
├── scene_validation_rules.yaml    # Validation Rules
└── 風のカフェテラス.md             # Final Story (4,568文字)
```

### 3. tests/ - 品質検証システム

#### Core Validation（コア検証）
```
├── schema_validation.py           # YAML構造検証
├── markdown_validation.py         # 🆕 表現バリエーション検証
├── perplexity_quality.py          # 文章複雑度分析
└── redundancy_quality.py          # 意味重複度分析
```

#### Supporting Files（サポートファイル）
```
├── conftest.py                     # pytest設定
└── textlint_quality.py            # 文章品質チェック（外部依存）
```

### 4. system/ - コアシステム

#### library/（ライブラリ群）
```
system/library/
├── clients/                        # 外部AI統合
│   ├── transformers/              # GPT系モデル統合
│   └── sentence_transformers/     # 意味解析統合
├── schemas/yaml/                   # スキーマ処理
│   ├── schema_loader.py           # YAML読み込み
│   └── schema_validator.py        # 検証エンジン
└── utils/                          # ユーティリティ
    └── text_utils.py               # 文字列処理
```

#### server/（MLサーバー群）
```
system/server/
├── transformers_server.py         # GPTモデルサーバー
└── sentence_transformers_server.py # 意味解析サーバー
```

## ファイル命名規則

### Schema Files
- **Pattern**: `{concept}_schema.yaml`
- **Examples**: `character_schema.yaml`, `plot_schema.yaml`

### Project Files  
- **Pattern**: `{項目名}.yaml` または `{シーン番号}_{シーン名}.yaml`
- **Examples**: `作品概要.yaml`, `シーン01_初遭遇.yaml`

### Validation Files
- **Pattern**: `{target}_validation.py` または `{target}_quality.py`
- **Examples**: `markdown_validation.py`, `perplexity_quality.py`

## データフロー

### 1. 創作ワークフロー
```
Overview → Character → Plot → Scene → Style → Markdown → Validation
    ↓         ↓         ↓       ↓        ↓        ↓         ↓
overview.yaml character.yaml plot.yaml scene.yaml style.yaml story.md results.txt
```

### 2. 品質検証パイプライン
```
story.md + rules.yaml
    ↓
markdown_validation.py
    ↓
- 構造チェック (文字数、段落数、見出し)
- キーワードチェック (必須要素)  
- バリエーションチェック (表現多様性)
- 繰り返しチェック (過度な使用)
    ↓
検証結果レポート
```

### 3. ML分析パイプライン
```
story.md
    ↓
transformers_server → perplexity_quality.py → 複雑度スコア
    ↓
sentence_transformers_server → redundancy_quality.py → 重複度スコア
```

## 拡張ポイント

### 1. 新しいSchema追加
```bash
# 1. スキーマファイル作成
cp workspace/library/schemas/novels/template_schema.yaml new_schema.yaml

# 2. dependency_requirements追加
# 3. 検証ルール作成  
# 4. テストケース追加
```

### 2. 新しい品質検証追加
```bash
# 1. 検証スクリプト作成
cp workspace/library/tests/template_quality.py new_quality.py

# 2. conftest.py更新
# 3. CLIインターフェース追加
```

### 3. 新しいProject例追加
```bash
# 1. プロジェクトディレクトリ作成
mkdir workspace/library/projects/003

# 2. スキーマテンプレートコピー
cp workspace/library/schemas/novels/* workspace/library/projects/003/

# 3. 7段階ワークフロー実行
# 4. 検証ルール作成
# 5. 品質チェック実行
```

## 設定ファイル

### 開発環境設定
```
├── pyproject.toml                  # Python依存関係・プロジェクト設定
├── poetry.lock                     # 確定的依存関係
├── .textlintrc                     # 文章校正ルール
├── package.json                    # Node.js依存関係（textlint用）
└── .claude/settings.local.json     # Claude開発設定
```

### システム設定
```
├── CLAUDE.md                       # システム開発方針
├── README.md                       # プロジェクト概要
└── docs/                           # 詳細ドキュメント
    ├── EXPRESSION_VARIETY_SYSTEM.md
    └── PROJECT_STRUCTURE.md
```

## パフォーマンス考慮

### ファイルサイズ
- **Schema**: 1-10KB (YAML)
- **Project Files**: 1-20KB (YAML)  
- **Generated Stories**: 1-10KB (Markdown)
- **ML Models**: 100MB-1GB (ダウンロード時のみ)

### 処理時間
- **Schema Validation**: <100ms
- **Markdown Validation**: <200ms
- **ML Analysis**: 1-5秒（初回モデルロード）

### メモリ使用量
- **Basic Operations**: 10-50MB
- **ML Models Loaded**: 500MB-2GB
- **Large Document Processing**: 100-500MB

---

> **"明確な構造により、複雑な創作プロセスを管理可能にする"** - TDW Architecture Philosophy