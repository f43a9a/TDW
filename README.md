# TDW (Test-Driven Writing) System

> AI時代の高品質創作を支援する、キャラクター表現バリエーション検証機能付きストーリーテリングシステム

## 概要

TDW（Test-Driven Writing）は、**キャラクターの個性と心理描写の品質を技術的に保証する**革新的な小説創作支援システムです。

### 🎯 主要な問題解決

- **表現の機械的繰り返し防止**: 「すみません」を6回→1回に自動最適化
- **キャラクターの個性強化**: バリエーション比率90%達成で自然な表現
- **感情変化の自動検証**: 関西弁、敬語、口調の自然な進化をチェック
- **依存関係の明確化**: schema間の連携で心理描写漏れを防止

## ✨ 主要機能

### 🎭 Expression Variety Validation System
```bash
# キャラクター表現の多様性を自動検証
python workspace/library/tests/markdown_validation.py story.md rules.yaml

# 結果例：
# ✅ 美咲のバリエーション比率: 90.0% (推奨: 50%以上)
# ⚠️  田中さん: 「そうですね」が4回出現 (推奨: 2回以下)
# 💡 代替表現候補: なるほど, ええ, そうですか, 確かに
```

### 📊 Character Psychology Integration
- **MBTI基盤キャラクター設計**: ISFJ, ENFJ, ESFPの心理特性反映
- **依存関係チェックポイント**: character → scene → markdown の連携保証
- **感情変化トラッキング**: 初対面→親密化の自然な表現進化

### 🏗️ 7-Stage Creative Workflow
```yaml
Overview → Character → Plot → Scene → Style → Markdown → Validation
```

## 🚀 クイックスタート

### インストール
```bash
# Poetry使用（推奨）
curl -sSL https://install.python-poetry.org | python3 -
poetry install && poetry shell

# または pip
python -m venv venv && source venv/bin/activate
pip install -e .
```

### 実例プロジェクトで体験
```bash
# 「風のカフェテラス」プロジェクトを検証
cd workspace/library/tests
python3 markdown_validation.py \
  "../projects/002/風のカフェテラス.md" \
  "../projects/002/scene_validation_rules.yaml"

# 結果：
# 🎉 すべての検証をパスしました！
# ✅ 美咲: バリエーション比率 90.0%
# ✅ 田中さん: バリエーション比率 71.4%
# ✅ 過度な繰り返しなし
```

### 新しいプロジェクト作成
```bash
# 1. プロジェクトディレクトリ作成
mkdir -p workspace/library/projects/your_project

# 2. スキーマテンプレートをコピー
cp workspace/library/schemas/novels/* workspace/library/projects/your_project/

# 3. 7段階ワークフロー実行
# Overview → Character → Plot → Scene → Style → Markdown → Validation
```

## 📁 プロジェクト構造

```
TDW/
├── workspace/library/
│   ├── schemas/novels/           # 8つの基本スキーマ
│   │   ├── overview_schema.yaml     # 作品概要設計
│   │   ├── character_schema.yaml    # キャラクター心理設計
│   │   ├── plot_schema.yaml         # 物語構造設計
│   │   ├── scene_schema.yaml        # シーン詳細設計
│   │   ├── style_schema.yaml        # 文体設定
│   │   ├── author_profile_schema.yaml # 作家ペルソナ
│   │   ├── location_schema.yaml     # 舞台設定
│   │   └── object_schema.yaml       # 重要オブジェクト
│   ├── projects/                 # 実例プロジェクト
│   │   ├── 001/                     # ファンタジー例
│   │   └── 002/                     # 現代ドラマ例「風のカフェテラス」
│   ├── tests/                    # 品質検証システム
│   │   ├── markdown_validation.py   # NEW: 表現バリエーション検証
│   │   ├── schema_validation.py     # スキーマ構造検証
│   │   ├── perplexity_quality.py    # 文章複雑度分析
│   │   └── redundancy_quality.py    # 冗長性分析
│   └── knowledge/storypatterns/  # 物語パターン知識ベース
├── system/                       # コアシステム（transformers統合）
└── docs/                        # Sphinxドキュメント
```

## 🎯 システムの特徴

### 1. **キャラクター表現の技術的品質保証**
- 同一表現の過度な使用を自動検出
- 状況に応じたバリエーション提案
- 感情変化による自然な表現進化のガイド

### 2. **schema依存関係システム**
```yaml
dependency_requirements: |
  このスキーマを使用する際は以下のスキーマを事前に作成・参照してください：
  - overview_schema.yaml: 作品全体の方向性確認
  - character_schema.yaml: キャラクター心理特性の詳細
```

### 3. **実証済みの効果**
- **美咲（ISFJ）**: 表現バリエーション 45.5% → 90.0%
- **田中さん（ENFJ）**: 口癖使用の適正化
- **自然な関西弁進化**: 「すみません」→「すんません」→「悪いです」

### 4. **ML統合品質分析**
- **transformers**: 文章複雑度（perplexity）分析
- **sentence-transformers**: 意味重複度分析
- **自動バリエーション**: 表現多様性の定量評価

## 📚 実例ストーリー

### 「風のカフェテラス」（projects/002）
現代ドラマ・3シーン構成・キャラクター心理重視

**登場人物**:
- **美咲（ISFJ）**: 関西出身のIT職、人見知りだが思いやり深い
- **田中さん（ENFJ）**: 元商社勤務、退職後の存在意義に悩む
- **ユウタ（ESFP）**: カフェスタッフ、明るく素直な大学生

**技術的成果**:
- 4,568文字、3シーン構成
- キャラクター別表現パターン完全分離
- 感情変化による自然な口調進化
- ✅ 全品質検証パス

## 🔧 高度な使用法

### カスタム検証ルール作成
```yaml
# scene_validation_rules.yaml
expression_variety_check:
  character_speech_patterns:
    base_expression: "はい"
    max_occurrences: 2
    variations: ["ええ", "そうです", "確かに"]
    required_variation_ratio: 0.6
```

### 品質分析パイプライン
```bash
# 1. 構造検証
python workspace/library/tests/schema_validation.py character.yaml

# 2. 表現バリエーション検証  
python workspace/library/tests/markdown_validation.py story.md rules.yaml

# 3. 文章品質分析
python workspace/library/tests/perplexity_quality.py story.md
python workspace/library/tests/redundancy_quality.py story.md
```

## 🔬 システムの哲学

### **ツールキット志向**
システムではなくツールキット。実際の創作ニーズに基づいて有機的に機能拡張。

### **品質第一主義**  
「早く動くもの」ではなく「正しく動き続けるもの」。技術的品質保証による信頼性。

### **AI時代の創作支援**
人間の創造性を制限せず、技術的な品質チェックで創作を支援。

## 📋 要件

- **Python**: 3.10以上
- **ML Libraries**: transformers, sentence-transformers（自動インストール）
- **Development**: Poetry推奨

## 📄 ライセンス

MIT License - 商用利用可能

## 🚀 今後の展望

- [ ] GPT/Claude API統合による自動生成機能
- [ ] Web UI開発
- [ ] 追加言語サポート（英語、中国語）
- [ ] より詳細なキャラクター心理分析機能

---

> **"技術的な品質保証により、創作者は創造性に集中できる"** - TDW Philosophy