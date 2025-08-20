# instructions.yaml 仕様書

# メタデータ（ファイル管理・検索用）
metadata:
  tags:
    - "instructions"
    - "yaml"
    - "workflow"
    - "automation"
    - "tdw-system"
  category: "specification"
  last_updated: "2024-01-15"
  author: "TDW Team"
  file_type: "specification"

# 分類情報（スキーマ固有の実用情報）
classification:
  applicable_workflows:
    - "novel-writing"
    - "blog-creation"
    - "technical-documentation"
    - "content-creation"
    - "creative-writing"
  skill_level: "intermediate"
  typical_use_cases:
    - "complex-multi-step-tasks"
    - "automated-content-generation"
    - "quality-assured-writing"
    - "collaborative-ai-human-work"
  required_knowledge:
    - "YAML構文の基本理解"
    - "ファイル依存関係の概念"
    - "品質テストの概念"
  complexity_level: "high"
  estimated_setup_time: "45-90分"
  related_specifications:
    - "schema_spec"
    - "pytest_implementation"
    - "workflow_automation"

## 1. 概要

### 1.1 目的
`instructions.yaml`は、Claude Codeとユーザーの協働タスクを構造化して定義するファイルフォーマットです。複雑な文章制作タスクを再利用可能な形で記述し、対話的に空欄を埋めながら段階的に実行できます。

### 1.2 基本思想
- **構造化された指示**: 複雑なタスクを明確な構造で定義
- **空欄による柔軟性**: プロジェクト固有の情報は実行時に対話で決定
- **段階的実行**: アーティファクトを一つずつ作成し、品質テストで検証
- **再利用性**: 同種のタスクで繰り返し利用可能

## 2. ファイル構造

### 2.1 基本構造
```yaml
# 必須フィールド
task_name: "タスクの名前"
description: "タスクの概要説明"

# メタデータ（ファイル管理・検索用）
metadata:
  tags: ["タグ1", "タグ2"]
  category: "カテゴリー"
  last_updated: "YYYY-MM-DD"
  author: "作成者"
  file_type: "instructions"

# 分類情報（タスク固有の実用情報）
classification:
  applicable_genres: ["ジャンル1", "ジャンル2"]
  skill_level: "beginner|intermediate|advanced"
  typical_use_cases: ["ユースケース1", "ユースケース2"]
  required_knowledge: ["必要知識1", "必要知識2"]
  task_complexity: "low|medium|high"
  estimated_completion_time: "時間目安"

# アーティファクト定義（個別設定）
artifacts:
  - name: "成果物名"
    type: "yaml|markdown|text|json"
    schema: "schemas/example.yaml"  # スキーマにguidanceを記載
    reference_doc: null  # 空欄：実行時にユーザーに質問
    output_path: "artifacts/"
    dependencies: []  # 依存する他のアーティファクト
    
    # アーティファクト固有のオプション（現在は未実装）
    options: {}

# グローバル設定（全アーティファクト共通、オプション）
global_settings:
  default_output_path: "artifacts/"
  global_options: {}
```

### 2.2 フィールド詳細

#### 2.2.1 task_name (必須)
```yaml
task_name: "小説制作"
```
- **型**: 文字列
- **説明**: タスクを識別する名前
- **制約**: 50文字以内、英数字・日本語・記号可

#### 2.2.2 description (必須)
```yaml
description: "SFファンタジー小説の世界観、キャラクター、プロットを段階的に作成し、最終的に第1章を執筆する"
```
- **型**: 文字列
- **説明**: タスクの目的と概要
- **制約**: 200文字以内

#### 2.2.3 artifacts (必須)
```yaml
artifacts:
  - name: "世界観設定"
    type: "yaml"
    schema: "schemas/world_setting.yaml"
    reference_doc: null
    output_path: "artifacts/world/"
    dependencies: []
    
  - name: "主人公設定"
    type: "yaml"  
    schema: "schemas/character.yaml"
    reference_doc: "refs/character_ideas.md"
    output_path: "artifacts/characters/"
    dependencies: ["世界観設定"]
```

**各アーティファクトのフィールド**:
- **name**: アーティファクト名（必須）
- **type**: ファイル形式（yaml/markdown/text/json）
- **schema**: 準拠すべきスキーマファイル（必須）
- **reference_doc**: 参照ドキュメント（空欄可）
- **output_path**: 出力先ディレクトリ
- **dependencies**: 依存する他のアーティファクト

#### 2.2.4 guidance (スキーマ内で定義)
ガイダンスはインストラクションファイルではなく、各スキーマファイルに記載します：
```yaml
# スキーマファイル内の例
guidance: |
  魅力的で一貫したキャラクター設定を作成してください。
  MBTI性格タイプを活用し、内的葛藤を明確に設定することで
  読者に共感される深みのあるキャラクターを目指してください。
```

#### 2.2.5 options (オプション)
```yaml
options: {}  # 現在は未実装、将来の拡張用
```
**注意**: optionsは現在未実装です。将来的に機能が追加される際に利用されます。

## 3. 空欄の扱い

### 3.1 空欄の定義
以下の値は「空欄」として扱われ、Claude Codeがユーザーに質問します：
```yaml
reference_doc: null          # null値
reference_doc:               # 未定義
reference_doc: ""            # 空文字列
reference_doc: "TBD"         # "TBD" (To Be Determined)
reference_doc: "TODO"        # "TODO"
```

### 3.2 空欄補完プロセス
1. **空欄検出**: Claude Codeがinstructions.yamlを解析
2. **質問生成**: コンテキストに応じた具体的な質問
3. **ユーザー応答**: 直接回答 or 「提案して」「わからない」
4. **情報確定**: 回答内容の確認と記録
5. **次の空欄**: 順次すべての空欄を処理

### 3.3 空欄補完の例
```yaml
# instructions.yaml の一部
artifacts:
  - name: "主人公設定"
    schema: "schemas/character.yaml"
    reference_doc: null  # 空欄
```

**Claude Codeの質問**:
```
主人公設定の「reference_doc」が空欄になっています。
主人公について何か参考になる資料はありますか？

選択肢：
1. 既存のファイルを指定する
2. 新しく相談しながら作る  
3. 具体的なアイデアを今すぐ教える
```

**ユーザーの応答パターン**:
```
パターン1: 「新しく相談しながら作りたい」
→ Claude Code: 「どんな主人公にしたいですか？」

パターン2: 「files/character_draft.mdを使って」  
→ Claude Code: ファイル確認後「このファイルを使用します」

パターン3: 「提案して」
→ Claude Code: 世界観に基づいた主人公案を複数提示
```

## 4. 実行フロー

### 4.1 標準的な実行フロー
```
1. instructions.yaml 読み込み
2. 依存関係の解析とソート
3. 空欄の検出と補完
4. 最初のアーティファクト作成開始
   4.1. スキーマ確認
   4.2. reference_doc読み込み（あれば）
   4.3. knowledge参照
   4.4. コンテンツ生成
   4.5. 品質テスト実行
   4.6. テスト失敗 → 修正 → 再テスト
   4.7. テスト合格 → 次のアーティファクトへ
5. 全アーティファクト完了
6. 最終レポート生成
```

### 4.2 エラー処理
```yaml
# retry設定での処理
options:
  retry_strategy:
    max_retries: 3
```

**リトライが発生するケース**:
- スキーマ検証失敗
- 品質テスト失敗
- ファイル出力エラー

**リトライ不可のケース**:
- instructions.yamlの構文エラー
- 存在しないスキーマファイル参照
- 循環依存の検出

## 5. 具体例

### 5.1 小説制作の例
```yaml
task_name: "短編SF小説制作"
description: "近未来SFの短編小説を、世界観・キャラクター・プロットを段階的に作成して執筆"

artifacts:
  - name: "世界観設定"
    type: "yaml"
    schema: "schemas/world_setting.yaml"
    reference_doc: null
    output_path: "artifacts/world/"
    dependencies: []
    
    options: {}  # 現在未実装
    
  - name: "主人公設定"
    type: "yaml"
    schema: "schemas/character.yaml" 
    reference_doc: null
    output_path: "artifacts/characters/"
    dependencies: ["世界観設定"]
    
    options: {}
    
  - name: "プロット"
    type: "yaml"
    schema: "schemas/plot.yaml"
    reference_doc: null
    output_path: "artifacts/plot/"
    dependencies: ["世界観設定", "主人公設定"]
    
    options: {}
    
  - name: "第1章"
    type: "markdown"
    schema: "schemas/chapter.yaml"
    reference_doc: null
    output_path: "artifacts/manuscript/"
    dependencies: ["世界観設定", "主人公設定", "プロット"]
    
    options: {}

global_settings:
  default_output_path: "artifacts/"
  global_options: {}
```

### 5.2 ブログ記事作成の例
```yaml
task_name: "技術ブログ記事作成"
description: "プログラミング技術に関するブログ記事を、企画から執筆まで一貫して作成"

artifacts:
  - name: "記事企画"
    type: "yaml"
    schema: "schemas/article_plan.yaml"
    reference_doc: null
    output_path: "artifacts/planning/"
    dependencies: []
    
    options: {}
    
  - name: "アウトライン"
    type: "markdown"
    schema: "schemas/outline.yaml"
    reference_doc: null
    output_path: "artifacts/outline/"
    dependencies: ["記事企画"]
    
    options: {}
    
  - name: "記事本文"
    type: "markdown"
    schema: "schemas/blog_article.yaml"
    reference_doc: null
    output_path: "artifacts/articles/"
    dependencies: ["記事企画", "アウトライン"]
    
    options: {}

global_settings:
  default_output_path: "artifacts/"
  global_options: {}
```

## 6. エラーハンドリング

### 6.1 実行時の問題対処
Claude Codeは実行時に問題を発見した場合、以下のように対処します：

#### YAMLパースエラー
```
Claude Code: 「instructions.yamlの構文エラーがあります。
             ○行目: インデントが正しくありません。修正しますか？」
ユーザー: 「はい」
Claude Code: [修正後] 「修正しました。実行を続けます」
```

#### 存在しないファイル参照
```
Claude Code: 「schemas/character.yamlが見つかりません。
             1. 別のスキーマファイルを指定
             2. 新しくスキーマを作成
             どちらにしますか？」
```

#### 循環依存の検出
```
Claude Code: 「依存関係に循環があります：A→B→A
             依存関係を整理しますか？」
```

### 6.2 段階的な問題解決
問題が複数ある場合でも、一つずつ対話的に解決：

```
Claude Code: 「instructions.yamlを確認しました。いくつか問題があります：
             1. 'タスク名'フィールドが空です
             2. スキーマファイルが2つ見つかりません
             
             まず、どんなタスクか教えてください」
ユーザー: 「ブログ記事作成です」
Claude Code: 「了解です。次に、見つからないスキーマについて...」
```

## 7. 拡張性

### 7.1 カスタムアーティファクトタイプ
新しいファイル形式の追加：
```yaml
artifacts:
  - name: "プレゼン資料"
    type: "pptx"  # 新しいタイプ
    schema: "schemas/presentation.yaml"
    # ... 
```

### 7.2 カスタムオプション
新しいオプションの追加：
```yaml
options:
  custom_processing:
    plagiarism_check: true
    api_endpoint: "https://api.example.com/plagiarism"
    threshold: 0.1
```

### 7.3 動的な変更
実行中にinstructions.yamlを変更したい場合：

```
Claude Code: 「第1章が予想より長くなりました（3000語）。
             エピローグも追加しますか？」
ユーザー: 「はい、追加して」
Claude Code: 「instructions.yamlにエピローグを追加しました。
             続けて作成します」
```

**推奨アプローチ**：
- 複雑な条件分岐ではなく、実行中にinstructions.yamlを更新
- Claude Codeが状況に応じて提案
- ユーザーが判断して指示

## 8. ベストプラクティス

### 8.1 推奨事項
- **段階的な依存関係**: 大きすぎる依存は避ける
- **適切な粒度**: アーティファクトは独立性とテスト可能性を保つ
- **明確な命名**: アーティファクト名は内容を明確に表現
- **スキーマの活用**: 品質基準はスキーマで明確に定義

### 8.2 避けるべきパターン
```yaml
# ❌ 悪い例：すべて空欄
artifacts:
  - name: null
    schema: null
    reference_doc: null

# ❌ 悪い例：循環依存
artifacts:
  - name: "A"
    dependencies: ["B"]
  - name: "B" 
    dependencies: ["A"]

# ❌ 悪い例：曖昧な名前
artifacts:
  - name: "その他"
    - name: "補足資料"
```

### 8.3 推奨パターン
```yaml
# ✅ 良い例：段階的で明確
artifacts:
  - name: "基本設定"
    schema: "schemas/basic_config.yaml"
    reference_doc: "TBD"
    
  - name: "詳細設定"  
    schema: "schemas/detailed_config.yaml"
    reference_doc: "TBD"
    dependencies: ["基本設定"]
    
  - name: "最終成果物"
    schema: "schemas/final_output.yaml"
    reference_doc: "TBD"
    dependencies: ["基本設定", "詳細設定"]
```

---

**文書バージョン**: 1.0  
**最終更新**: 2024-01-15  
**作成者**: Development Team  
**次回レビュー**: 実装開始前