# Expression Variety Validation System

## 概要

キャラクター表現の多様性を技術的に保証し、機械的な繰り返しを防止する革新的な品質検証システム。

## 解決する問題

### Before（問題あり）
```
美咲: 「すみません」を6回繰り返し
田中さん: 「そうですね」を4回繰り返し
→ 機械的で不自然な印象
```

### After（改善後）
```
美咲: バリエーション比率90.0%
- 「すんません」（関西弁）
- 「ごめんなさい」（親しみやすい）
- 「悪いです」（関西弁）
- 「あの」（躊躇表現）
→ 自然で個性的な表現
```

## システム構成

### 1. 検証ルール定義（YAML）
```yaml
expression_variety_check:
  misaki_speech_patterns:
    base_expression: "すみません"
    max_occurrences: 2          # 2回まで推奨
    variations:                 # 代替表現
      - "申し訳ありません"
      - "ごめんなさい"
      - "あの"
      - "すんません"            # 関西弁版
      - "悪いです"
    required_variation_ratio: 0.5 # 50%以上はバリエーション使用
    severity: "注意"
```

### 2. 検証エンジン（Python）
```python
def test_expression_variety(self):
    """同一表現の過度な繰り返しチェック"""
    variety_check = self.rules.get('expression_variety_check', {})
    
    for pattern_name, pattern_config in variety_check.items():
        if pattern_name.endswith('_speech_patterns'):
            self._check_speech_pattern_variety(pattern_name, pattern_config)
    
    if 'general_repetition_check' in variety_check:
        self._check_general_repetition(variety_check['general_repetition_check'])
```

### 3. 分析機能

#### キャラクター別パターン分析
- 基本表現の出現回数カウント
- バリエーション使用状況の把握
- バリエーション比率の自動計算

#### 一般的繰り返し検出
- 3文字以上のフレーズを自動抽出
- 頻度分析による過度な繰り返し検出
- 警告・エラーレベルの段階的通知

## 実装例

### 美咲（ISFJ）の表現パターン改善

**シーン別感情変化**:
```
シーン01（緊張）: 「すんません」（関西弁がつい出る）
シーン02（心を開く）: 「ごめんなさい」「悪いです」
シーン03（感謝）: 「ありがとうございます」
```

**技術的成果**:
- 基本表現「すみません」: 6回 → 1回
- バリエーション比率: 45.5% → 90.0%
- 自然な関西弁の段階的使用

### 田中さん（ENFJ）の相槌バリエーション

**改善前**:
```
「そうですね」x4回 → 機械的
```

**改善後**:
```
「そうですね」x2回
「確かに」x1回（同意の強調）
「えぇ」x1回（関西出身の名残）
「なるほど」x1回（理解を示す）
→ バリエーション比率71.4%
```

## 使用方法

### 1. 基本的な検証実行
```bash
python workspace/library/tests/markdown_validation.py \
  story.md \
  validation_rules.yaml
```

### 2. 検証結果の解釈
```
🎭 表現バリエーションチェック:

  👤 misakiの表現パターン:
    基本表現 'すみません': 1 回
    ✅ 'すみません'の使用頻度は適切 (2回以下)
    🎨 使用されたバリエーション:
      - 'ごめんなさい': 1 回
      - 'あの': 6 回
      - 'すんません': 1 回
      - '悪いです': 1 回
    ✅ バリエーション比率: 90.0%
```

### 3. カスタム検証ルール作成
```yaml
# 新キャラクター用ルール例
expression_variety_check:
  protagonist_speech_patterns:
    base_expression: "だから"
    max_occurrences: 3
    variations:
      - "それで"
      - "つまり"
      - "要するに"
    required_variation_ratio: 0.4
    severity: "警告"
```

## 技術仕様

### 対応言語
- 日本語（ひらがな・カタカナ・漢字）
- 正規表現: `r'[ぁ-んァ-ヶー一-龯]{3,}'`

### パフォーマンス
- 4,000文字の小説を約0.1秒で検証
- メモリ使用量: 10MB未満

### 拡張性
- 新しい言語への対応: 正規表現パターン追加
- 新しい検証ルール: YAMLルール追加のみ
- 機械学習統合: 意味的類似度による高度なバリエーション検出

## ベストプラクティス

### 1. バリエーション設計原則
- **感情変化対応**: 初対面→親密化の表現進化
- **キャラクター一貫性**: MBTIタイプに基づく個性維持
- **文脈適応**: フォーマル→カジュアルの自然な変化

### 2. 警告レベル設定
```yaml
WARNING_LEVELS:
  口癖: max: 2, severity: "注意"
  決まり文句: max: 1, severity: "警告"
  感嘆詞: max: 4, severity: "注意"
```

### 3. 品質目標
- バリエーション比率: 50%以上
- 基本表現使用: 3回以下
- 過度な繰り返し: 6回以上でエラー

## 今後の展開

### 短期目標
- [ ] 英語対応
- [ ] 音韻的バリエーション検出
- [ ] リアルタイム検証

### 長期目標
- [ ] AI生成バリエーション提案
- [ ] 複数言語間のニュアンス保持
- [ ] 感情分析との統合

---

> **"キャラクターの個性は技術的に保証できる"** - Expression Variety System Philosophy