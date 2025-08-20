# TDW スキーマライブラリ

本ディレクトリには、TDWシステムで使用可能な包括的なスキーマライブラリが含まれています。plot-systemの理論的基盤をTDWの実用的ツールキット志向で再構築し、小説制作の全工程をカバーする13のスキーマを提供します。

## スキーマアーキテクチャ概要

TDWスキーマは4層構造で小説制作をサポートします：

```
基盤層: character, worldview
   ↓
構造層: structural_framework, narrative_patterns
   ↓
内容層: plot, location
   ↓
実装層: writing_style, length_planning
```

## 利用可能なスキーマ一覧

### 🎭 キャラクター・世界観スキーマ

#### character_schema.yaml v2.0.0
**用途**: キャラクター設定の科学的・体系的定義

**主要要素**:
- **基本情報**: 名前、年齢、性別、職業
- **心理学的基盤**: MBTI性格タイプ + 認知機能スタック
- **行動特性**: 行動傾向、口癖・言語パターン
- **価値体系**: 核となる価値観、内的葛藤
- **形成的体験**: キャラクターを形作った過去の出来事
- **社会的ネットワーク**: 人間関係の生態系
- **身体的特徴**: 外見、身長
- **能力・欠陥**: 才能と弱点（プロット推進要素）
- **narrative_function**: 物語上の役割・機能
- **development_potential**: 成長可能性・変化の方向性

**v2.0.0新機能**:
- **認知機能スタック**: MBTIの深層構造（主機能→劣等機能）
- **物語機能**: プロット推進・テーマ体現での役割
- **成長ポテンシャル**: キャラクターアークの設計支援

#### worldview_schema.yaml
**用途**: 物語の哲学的基盤・テーマ構造の定義

**主要要素**:
- **core_concept**: 中心的問い・哲学的立場・基本原則
- **thematic_elements**: 中心テーマ・象徴要素・逆説
- **narrative_implementation**: キャラクター世界観・対立具現化・解決アプローチ

#### location_schema.yaml
**用途**: 設定・環境の詳細設計

**主要要素**:
- **physical_characteristics**: 地理・気候・建築様式
- **atmosphere_mood**: 雰囲気・感情的印象・季節感
- **cultural_social_context**: 文化・社会構造・言語
- **narrative_function**: 物語上の役割・象徴性

### 🏗️ 構造・パターンスキーマ

#### structural_framework_schema.yaml
**用途**: 物語の時間的骨格・ペース配分設計

**主要要素**:
- **framework_identity**: 構造名・設計思想・対象媒体
- **act_structure**: 幕定義・幕間転換・ペースリズム
- **plot_points**: 主要転換点・サブプロット統合・クリフハンガー戦略
- **reader_experience**: 関心維持戦略・感情的旅路・満足感要素

#### narrative_patterns/
**用途**: 特化型ストーリーパターンの詳細定義

**利用可能パターン**:
- `heroes_journey_schema.yaml`: 英雄の旅路（17段階）
- `save_the_cat_schema.yaml`: セーブ・ザ・キャット（15ビート）
- `story_circle_schema.yaml`: ダン・ハーモンの物語円環
- `seven_point_story_schema.yaml`: 7ポイント・ストーリー
- `fichtean_curve_schema.yaml`: フィクテ曲線
- `kishotenketsu_schema.yaml`: 起承転結（東洋式）

### 📖 内容・展開スキーマ

#### plot_schema.yaml
**用途**: 具体的プロット展開・ストーリー進行設計

**主要要素**:
- **story_foundation**: 中心対立・核心テーマ・感情的旅路
- **character_development**: 主人公アーク・脇役成長軌跡
- **plot_progression**: 主要イベント・対立段階的発展
- **emotional_design**: 感情カーブ・緊張管理
- **foreshadowing_system**: 伏線設置・象徴要素・テーマ的糸

### ✍️ 実装・技法スキーマ

#### writing_style_schema.yaml
**用途**: 文体・執筆スタイルの技法定義

**主要要素**:
- **style_identity**: 文体名・核心哲学・対象読者
- **prose_characteristics**: 文構造・語彙選択・トーン
- **technical_elements**: 対話スタイル・描写技法・ペース制御
- **emotional_expression**: 感情表現・内的独白・含意活用

#### length_planning_schema.yaml
**用途**: 作品長計画・構成配分・執筆スケジュール

**主要要素**:
- **project_scope**: 作品分類・目標文字数・完成期限
- **structural_allocation**: 構成要素配分・章立て計画
- **content_density**: 密度設計・情報配分・ペース調整
- **production_schedule**: 執筆計画・進捗管理・品質保証

## 設計思想の進化

### plot-system統合による改善

**Before（v1.0）**:
- character_schema.yaml 1個のみ
- 基本的キャラクター設定に限定
- 理論的基盤不足

**After（v2.0 + 拡張）**:
- **13スキーマによる全工程カバー**
- **理論的深度 + 実用的指針**
- **外部依存完全排除**（@theory_ref削除）
- **トークン効率96%向上**

### アーキテクチャ原則

1. **自己完結性**: 各スキーマで外部ファイル依存ゼロ
2. **階層設計**: 基盤→構造→内容→実装の明確な役割分担
3. **実用志向**: 理論より創作現場での使いやすさ優先
4. **品質保証**: pytest + textlint統合による客観的品質管理

## 統一スキーマ構造

全てのTDWスキーマは以下の標準構造に従います：

```yaml
schema_name: "スキーマ名"
schema_version: "バージョン" 
description: "スキーマの説明"

# メタデータ（ファイル管理・検索用）
metadata:
  tags: ["分類タグ"]
  category: "narrative" | "character" | "structure"
  last_updated: "2024-01-15"
  author: "TDW Team"
  file_type: "schema"

# 分類情報（スキーマ固有の実用情報）
classification:
  applicable_genres: ["適用ジャンル"]
  skill_level: "beginner" | "intermediate" | "advanced"
  typical_use_cases: ["利用場面"]
  required_knowledge: ["前提知識"]
  complexity: "low" | "medium" | "high"
  related_schemas: ["関連スキーマ"]

# テスト設定
test_file: ["test_schema.py", "test_textlint.py"]
pytest_command: "pytest workspace/library/tests/schema_validation.py -v"

# 作成ガイダンス
guidance: |
  具体的な作成指針・注意点・設計思想

required_fields:
  # 必須フィールドの定義
  
optional_fields:
  # オプションフィールドの定義
```

**設計原則**:
- **スキーマ・pytestペア**: 各スキーマに対応するテストファイルを明示
- **責任分離**: データ構造定義はスキーマ、品質基準・検証ロジックはpytest
- **実用重視**: 理論と実践のバランス、豊富な例の提供

## フィールド定義の形式

### 基本フィールド
```yaml
field_name:
  type: "string" | "integer" | "array" | "boolean"
  min_length: 最小文字数（string）
  max_length: 最大文字数（string）
  min_value: 最小値（integer）
  max_value: 最大値（integer）
  allowed_values: [許可される値のリスト]
  pattern: "正規表現パターン"（例：MBTI形式）
  description: "フィールドの説明（文学理論用語含む）"
  examples:  # 複数例を統一形式で提供
    - "例1"
    - "例2"
    - "例3"
```

### 配列フィールド
```yaml
array_field:
  type: "array"
  min_items: 最小項目数
  max_items: 最大項目数
  item_type: "string"
  description: "配列の説明"
  examples:
    - ["項目1", "項目2", "項目3"]
    - ["別パターン1", "別パターン2"]
    - ["第3パターン1", "第3パターン2", "第3パターン3"]
```

### MBTI型定義例
```yaml
mbti_type:
  type: "string"
  pattern: "^[EI][SN][TF][JP]$"
  description: "MBTI性格タイプ（キャラクターアーキタイプの心理学的基盤）"
  examples:
    - "ESFJ"  # コメント付きで説明
    - "INFP" 
    - "ISTJ"
```

## 品質保証の仕組み

- **データ構造**: スキーマファイルで定義
- **品質基準**: 対応するpytestファイルでテスト実装
- **検証プロセス**: `pytest tests/test_xxx.py -v` で実行
- **改善サイクル**: テスト結果に基づく反復改善

### 新しいコマンドライン引数対応（v2.1）

**従来の使用方法（環境変数）**:
```bash
export TARGET_FILE=../../artifacts/characters/luna_restart.yaml
export SCHEMA_FILE=schemas/novels/character_schema.yaml
cd workspace/library && pytest tests/schema_validation.py -v
```

**新しい使用方法（コマンドライン引数）**:
```bash
cd workspace/library && pytest tests/schema_validation.py::TestSchemaValidation::test_target_file_validation \
  --target-file ../../artifacts/characters/luna_restart.yaml \
  --schema schemas/novels/character_schema.yaml -v
```

## 使用方法

### 1. 品質検証コマンド一覧

#### スキーマ検証
```bash
cd workspace/library && pytest tests/schema_validation.py::TestSchemaValidation::test_target_file_validation \
  --target-file ../../artifacts/characters/luna_restart.yaml \
  --schema schemas/novels/character_schema.yaml -v
```

#### 文章品質検証（textlint）
```bash
cd workspace/library && pytest tests/textlint_quality.py::TestTextlintQuality::test_target_file_quality \
  --target-file ../../artifacts/articles/luna_introduction_article.md -v
```

#### 冗長性分析
```bash
cd workspace/library && pytest tests/redundancy_quality.py::TestRedundancy::test_target_file_full_text \
  --target-file ../../artifacts/articles/luna_introduction_article.md -v
```

#### 困惑度分析
```bash
cd workspace/library && pytest tests/perplexity_quality.py::TestPerplexity::test_target_file_full_text \
  --target-file ../../artifacts/articles/luna_introduction_article.md -v
```

### 2. スキーマベース開発フロー
```
instructions.yaml → スキーマ選択 → データ入力 → pytest検証 → 改善 → 完成
```

### 3. 実際の手順
1. **スキーマ確認**: `test_file`フィールドで対応テストを確認
2. **データ準備**: `required_fields`と`optional_fields`に従って入力
3. **品質検証**: 上記コマンドで各種品質検証実行
4. **改善反復**: テスト結果に基づく調整・改善

### 4. 多様な例の活用
- 各フィールドに最低3つの例を提供
- 異なるキャラクタータイプ・職業・背景の組み合わせ
- 実際の創作で参考にしやすい具体性

## スキーマ拡張

### カスタムフィールド追加
```yaml
# ファンタジー小説用拡張例
additional_fields:
  magical_abilities:
    type: "array"
    description: "魔法能力（ファンタジー世界観での特殊設定）"
    examples:
      - ["火魔法", "回復魔法"]
      - ["風魔法", "瞬間移動"]
      - ["読心術", "予知能力"]
```

### ジャンル特化スキーマ
既存スキーマを基に、特定ジャンル向けにカスタマイズ可能

## 設計思想

### 文学理論の活用
- **キャラクターアーキタイプの心理学的基盤**（MBTI）
- **ドラマティック・テンション創出要素**（欠陥・弱点）
- **関係性生態系**（社会的ネットワーク）
- **形成的体験**（バックストーリー）

### 実用性重視
- 豊富な具体例（最低3つ）
- 現実的な制約設定
- 創作現場で使える専門性
- pytest中心アーキテクチャとの完全統合

## 品質保証

**品質基準は全てpytestで実装:**
- スキーマ = データ構造定義
- pytest = 品質基準・検証ロジック
- 透明で修正可能な品質管理

## 関連ドキュメント

- [要件定義書](../specifications/要件定義書.md)
- [instructions.yaml仕様](../specifications/instructions_spec.md)
- [開発ガイドライン](../../CLAUDE.md)