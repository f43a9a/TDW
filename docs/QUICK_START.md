# TDW Quick Start Guide

## 🚀 5分で始めるTDW

### ステップ1: インストール（2分）

```bash
# Poetry使用（推奨）
curl -sSL https://install.python-poetry.org | python3 -
git clone https://github.com/your-username/TDW.git
cd TDW
poetry install && poetry shell

# または pip使用
git clone https://github.com/your-username/TDW.git
cd TDW
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -e .
```

### ステップ2: 実例プロジェクトを体験（1分）

```bash
# 「風のカフェテラス」の品質検証を実行
cd workspace/library/tests
python3 markdown_validation.py \
  "../projects/002/風のカフェテラス.md" \
  "../projects/002/scene_validation_rules.yaml"
```

**期待される結果**:
```
✅ 全体文字数: 4568 文字 (範囲: 3500-6000)
✅ 段落数: 184 段落 (範囲: 35-200)
🎭 表現バリエーションチェック:
  👤 misakiの表現パターン:
    ✅ バリエーション比率: 90.0%
  👤 tanakaの表現パターン:  
    ✅ バリエーション比率: 71.4%
🎉 すべての検証をパスしました！
```

### ステップ3: 新しいプロジェクト作成（2分）

```bash
# 1. プロジェクトディレクトリ作成
mkdir -p workspace/library/projects/my_story
cd workspace/library/projects/my_story

# 2. テンプレートコピー
cp ../../schemas/novels/* .

# 3. 作品概要から開始
nano 作品概要.yaml  # お好みのエディタで編集
```

## 📋 基本的な7段階ワークフロー

### Phase 1: Overview（作品概要）
```yaml
# 作品概要.yaml
title: "あなたの作品タイトル"
genre: "現代ドラマ / ファンタジー / ミステリー"
target_length: 5000
core_message: "伝えたいメッセージ"
target_audience: "読者層"
```

### Phase 2: Character（キャラクター設定）
```yaml
# キャラクター名.yaml  
name: "主人公の名前"
age: 25
mbti_type: "ISFJ"  # 16タイプから選択
background: "経歴・背景"
internal_conflict: "内面の葛藤"
speech_patterns: ["口癖", "特徴的な話し方"]
behavioral_patterns: ["特徴的な仕草", "行動パターン"]
```

### Phase 3: Plot（物語構造）
```yaml
# プロット.yaml
story_structure: "三幕構成"
plot_points:
  - phase: 1
    events: ["導入イベント"]
  - phase: 2  
    events: ["展開イベント"]
  - phase: 3
    events: ["結末イベント"]
```

### Phase 4: Scene（シーン設計）
```yaml
# シーン01.yaml
scene_title: "シーンタイトル"
setting_location: "場所"
time_setting: "時間"
active_characters: ["登場キャラクター"]
main_events: ["主要な出来事"]
emotional_beats:
  - timing: "シーン開始"
    emotion: "感情"
    trigger: "きっかけ"
```

### Phase 5: Style（文体設定）
```yaml
# 文体.yaml
narrative_voice: "三人称"
tense: "過去形"
tone: "温かい"
vocabulary_level: "一般的"
```

### Phase 6: Markdown（執筆）
```markdown
# 作品タイトル

## シーン01: シーンタイトル

ここに物語を書きます...
```

### Phase 7: Validation（品質検証）
```bash
# 1. スキーマ検証
python ../../tests/schema_validation.py キャラクター名.yaml

# 2. 表現バリエーション検証
python ../../tests/markdown_validation.py 作品.md validation_rules.yaml

# 3. 文章品質分析
python ../../tests/perplexity_quality.py 作品.md
```

## 🎭 Expression Variety Validation の使い方

### 1. 検証ルール作成
```yaml
# validation_rules.yaml
expression_variety_check:
  protagonist_speech_patterns:
    base_expression: "そうだね"
    max_occurrences: 2
    variations: ["うん", "そうです", "確かに"]
    required_variation_ratio: 0.5
```

### 2. 検証実行
```bash
python ../../tests/markdown_validation.py story.md validation_rules.yaml
```

### 3. 結果の解釈と改善
```
⚠️ 注意: 'そうだね'が3回出現 (推奨: 2回以下)
💡 代替表現候補: うん, そうです, 確かに
⚠️ バリエーション不足: 33.3% (推奨: 50%以上)
```

## 🛠️ よくある問題と解決法

### Q1: モジュールが見つからないエラー
```bash
ModuleNotFoundError: No module named 'transformers'
```
**解決法**:
```bash
# Poetry環境の再アクティベーション
poetry shell
poetry install

# または依存関係の手動インストール
pip install transformers sentence-transformers torch
```

### Q2: YAML パースエラー
```bash
yaml.parser.ParserError: while parsing
```
**解決法**:
- YAMLファイルのインデントを確認（スペース2つ）
- 特殊文字は引用符で囲む
- リスト記法 `- item` の書式確認

### Q3: 検証が失敗する
```bash
AssertionError: 文字数が範囲外
```
**解決法**:
1. `validation_rules.yaml`の制限値を確認
2. 文字数・段落数を調整
3. 必須キーワードの追加

### Q4: MLモデルのダウンロードエラー
```bash
HTTPError: 403 Client Error
```
**解決法**:
```bash
# Hugging Face Hubの認証
pip install huggingface_hub
huggingface-cli login
```

## 📚 学習リソース

### 実例で学ぶ
1. **projects/002/**: 現代ドラマ「風のカフェテラス」
2. **projects/001/**: ファンタジー「失われた記憶の図書館」

### ドキュメント
1. **EXPRESSION_VARIETY_SYSTEM.md**: 表現バリエーション詳細
2. **PROJECT_STRUCTURE.md**: プロジェクト構造解説
3. **CLAUDE.md**: システム開発方針

### コマンドリファレンス
```bash
# 基本コマンド
python schema_validation.py file.yaml      # スキーマ検証
python markdown_validation.py md rules     # 表現検証  
python perplexity_quality.py file.md       # 複雑度分析
python redundancy_quality.py file.md       # 重複度分析

# 開発者向け
poetry run pytest                          # 全テスト実行
poetry run mypy system                     # 型チェック
poetry run ruff check system               # リンター
```

## 🎯 次のステップ

### 初心者向け
1. [ ] サンプルプロジェクトの内容を読む
2. [ ] 簡単な1シーン作品を作成
3. [ ] 検証機能をすべて試す

### 中級者向け  
1. [ ] オリジナルキャラクターでプロジェクト作成
2. [ ] カスタム検証ルール作成
3. [ ] 複数シーン構成の作品制作

### 上級者向け
1. [ ] 新しいスキーマ設計
2. [ ] 検証機能の拡張
3. [ ] ML統合機能の活用

---

> **"最初の5分で、TDWの可能性を体感できる"** - Quick Start Philosophy