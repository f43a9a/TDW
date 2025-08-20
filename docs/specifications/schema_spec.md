# TDWスキーマ仕様書

## 1. 概要

TDWシステムにおけるスキーマファイルの構造と規約を定義する。スキーマは文章作成タスクのデータ構造と制約を定義し、対応するpytestファイルと組み合わせて品質保証を実現する。

## 2. 基本原則

### 2.1 スキーマ・pytestペア原則
- 各スキーマには対応するpytestファイルが必須
- スキーマ = データ構造定義
- pytest = 品質基準・検証ロジック

### 2.2 責任分離原則
- スキーマファイル：データ型、制約、例示のみ
- pytestファイル：品質基準、複雑な検証ロジック
- 品質基準をスキーマに記述することを禁止

## 3. ファイル構造仕様

### 3.1 必須メタデータセクション
```yaml
schema_name: "string"           # スキーマ識別名
schema_version: "semver"        # セマンティックバージョニング
description: "string"           # スキーマの目的・用途

# メタデータ（ファイル管理・検索用）
metadata:
  tags: ["array of strings"]    # 検索・分類用タグ
  category: "string"            # カテゴリ分類
  last_updated: "YYYY-MM-DD"    # 最終更新日
  author: "string"              # 作成者
  file_type: "schema"           # 固定値

# 分類情報（スキーマ固有の実用情報）
classification:
  applicable_genres: ["array"]  # 適用可能ジャンル
  skill_level: "string"         # 難易度レベル
  typical_use_cases: ["array"]  # 典型的使用例
  required_knowledge: ["array"] # 必要知識
  character_complexity: "string" # 複雑さレベル
  estimated_completion_time: "string" # 作業時間目安
  related_schemas: ["array"]    # 関連スキーマ

# 対応テストファイル（必須）
test_file: "tests/test_xxx.py"
pytest_command: "pytest tests/test_xxx.py -v"
```

### 3.2 フィールド定義セクション
```yaml
# 必須フィールド定義
required_fields:
  section_name:
    field_name:
      # フィールド仕様（後述）

# オプションフィールド定義  
optional_fields:
  section_name:
    field_name:
      # フィールド仕様（後述）
```

## 4. フィールド仕様

### 4.1 基本フィールド型

#### 4.1.1 文字列型
```yaml
field_name:
  type: "string"
  min_length: integer           # 最小文字数
  max_length: integer           # 最大文字数
  pattern: "regex"              # 正規表現パターン（オプション）
  allowed_values: ["array"]     # 許可値リスト（オプション）
  description: "string"         # 説明（必須）
  examples:                     # 例（必須、最低3つ）
    - "example1"
    - "example2" 
    - "example3"
```

#### 4.1.2 整数型
```yaml
field_name:
  type: "integer"
  min_value: integer            # 最小値
  max_value: integer            # 最大値
  description: "string"         # 説明（必須）
  examples:                     # 例（必須、最低3つ）
    - 25
    - 17
    - 42
```

#### 4.1.3 配列型
```yaml
field_name:
  type: "array"
  min_items: integer            # 最小項目数
  max_items: integer            # 最大項目数
  item_type: "string"           # 項目の型
  description: "string"         # 説明（必須）
  examples:                     # 例（必須、最低3セット）
    - ["item1", "item2", "item3"]
    - ["different1", "different2"]
    - ["another1", "another2", "another3"]
```

#### 4.1.4 ブール型
```yaml
field_name:
  type: "boolean"
  description: "string"         # 説明（必須）
  examples:                     # 例（必須、最低3つ）
    - true
    - false
    - true
```

### 4.2 特殊型定義

#### 4.2.1 MBTI型（参考実装）
```yaml
mbti_type:
  type: "string"
  pattern: "^[EI][SN][TF][JP]$"
  description: "MBTI性格タイプ（キャラクターアーキタイプの心理学的基盤）"
  examples:
    - "ESFJ"  # 外向・感覚・感情・判断
    - "INFP"  # 内向・直観・感情・知覚  
    - "ISTJ"  # 内向・感覚・思考・判断
```

#### 4.2.2 複合オブジェクト配列
```yaml
social_network:
  type: "array"
  min_items: 0
  max_items: 10
  description: "社会的ネットワーク（キャラクターの関係性生態系）"
  examples:
    - - name: "田中 一郎"
        relationship: "父"
        description: "開業医。娘の選択を応援している"
      - name: "佐藤 美咲"
        relationship: "親友"
        description: "同期の看護師。お互い励まし合う仲"
```

## 5. 例示仕様

### 5.1 例示要件
- 各フィールドに最低3つの例を提供（必須）
- 配列形式での統一記述
- 多様性の確保（異なるパターン・ケースの提示）
- 実用性の重視（実際の創作で参考になる具体性）

### 5.2 例示パターン

#### 5.2.1 基本パターン
```yaml
examples:
  - "例1"
  - "例2" 
  - "例3"
```

#### 5.2.2 コメント付きパターン（特殊型）
```yaml
examples:
  - "ESFJ"  # 看護師タイプ - 外向・感覚・感情・判断
  - "INFP"  # 作家志望タイプ - 内向・直観・感情・知覚
  - "ISTJ"  # 職人タイプ - 内向・感覚・思考・判断
```

## 6. 品質基準

### 6.1 構造的品質
- メタデータセクションの完全性
- test_file フィールドの存在
- required_fields と optional_fields の明確な分離

### 6.2 内容的品質  
- description の文学理論用語活用
- examples の多様性と実用性
- フィールド制約の妥当性

### 6.3 一貫性
- 命名規則の統一
- 型定義の一貫性
- 例示形式の統一

## 7. 拡張仕様

### 7.1 ジャンル特化拡張
```yaml
# ファンタジー小説用拡張例
additional_fields:
  magical_abilities:
    type: "array"
    min_items: 0
    max_items: 5
    item_type: "string"
    description: "魔法能力（ファンタジー世界観での特殊設定）"
    examples:
      - ["火魔法", "回復魔法"]
      - ["風魔法", "瞬間移動"]
      - ["読心術", "予知能力"]
```

### 7.2 カスタムセクション
- additional_fields: ジャンル特化フィールド
- experimental_fields: 試験的フィールド
- deprecated_fields: 非推奨フィールド

## 8. バリデーション仕様

### 8.1 構造バリデーション
- YAML構文の正当性
- 必須セクションの存在確認
- フィールド型定義の完全性

### 8.2 内容バリデーション
- examples 数の確認（最低3つ）
- test_file の存在確認
- 型制約の論理的妥当性

## 9. テンプレート仕様

### 9.1 新規スキーマテンプレート
```yaml
schema_name: "new_schema"
schema_version: "1.0.0"
description: "新しいスキーマの説明"

metadata:
  tags: ["tag1", "tag2"]
  category: "category_name"
  last_updated: "YYYY-MM-DD"
  author: "Author Name"
  file_type: "schema"

classification:
  applicable_genres: ["genre1", "genre2"]
  skill_level: "beginner|intermediate|advanced"
  typical_use_cases: ["use_case1", "use_case2"]
  required_knowledge: ["knowledge1", "knowledge2"]
  character_complexity: "low|medium|high"
  estimated_completion_time: "時間目安"
  related_schemas: ["related1", "related2"]

test_file: "tests/test_new_schema.py"
pytest_command: "pytest tests/test_new_schema.py -v"

required_fields:
  basic_section:
    field_name:
      type: "string"
      min_length: 1
      max_length: 100
      description: "フィールドの説明"
      examples:
        - "例1"
        - "例2"
        - "例3"

optional_fields:
  optional_section:
    optional_field:
      type: "string"
      description: "オプションフィールドの説明"
      examples:
        - "オプション例1"
        - "オプション例2"
        - "オプション例3"
```

## 10. 関連仕様

- [instructions.yaml仕様](instructions_spec.md)
- [pytest実装ガイドライン](../CLAUDE.md#品質保証戦略)
- [開発ワークフロー](../CLAUDE.md#開発ワークフロー)

## 11. 変更履歴

- v1.0.0: 初版作成
- メタデータ・分類セクション追加
- 例示仕様の詳細化
- 拡張仕様の定義