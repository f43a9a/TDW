# 要約機能仕様書

## 概要

TDW System に圧縮型要約と抽出型要約機能を追加し、文書作成者が直接利用できるCLIツールとして提供する。

## 機能要件

### 1. 圧縮型要約（Abstractive Summarization）

#### 1.1 目的
- 文書内容を理解し、新しい表現で簡潔に要約
- 元の文書にない表現も含む創造的要約

#### 1.2 入力
- **ファイル形式**: Markdown (.md), テキスト (.txt)
- **文字数制限**: 50,000文字まで
- **言語**: 日本語、英語

#### 1.3 出力
- **要約文**: 元文書の10-30%の長さ
- **品質指標**: 要約率、処理時間
- **メタデータ**: 元文書情報、要約設定

#### 1.4 設定オプション
```bash
--length short|medium|long    # 要約の長さ (10%, 20%, 30%)
--style formal|casual         # 文体
--format json|text|markdown   # 出力形式
--verbose                     # 詳細出力
```

### 2. 抽出型要約（Extractive Summarization）

#### 2.1 目的
- 文書から重要な文・段落を抽出して要約
- 元の表現を保持した要約

#### 2.2 入力
- **ファイル形式**: Markdown (.md), テキスト (.txt)
- **文字数制限**: 制限なし（アルゴリズムで処理）
- **言語**: 日本語、英語

#### 2.3 出力
- **抽出文**: 重要度順にランキング
- **重要度スコア**: 各文の重要度 (0.0-1.0)
- **位置情報**: 元文書での位置

#### 2.4 設定オプション
```bash
--sentences N                 # 抽出文数 (デフォルト: 5)
--threshold 0.0-1.0          # 重要度閾値
--algorithm tfidf|textrank   # アルゴリズム選択
--format json|text|markdown  # 出力形式
--show-scores                # スコア表示
```

## 非機能要件

### 3.1 性能要件
- **圧縮型要約**: 10,000文字文書を30秒以内
- **抽出型要約**: 100,000文字文書を5秒以内
- **メモリ使用量**: 500MB以下

### 3.2 品質要件
- **圧縮型要約**: ROUGE-L 0.3以上
- **抽出型要約**: 人手評価で3.5/5.0以上
- **エラー率**: 1%未満

### 3.3 可用性要件
- **オフライン動作**: 抽出型要約は完全オフライン
- **API依存**: 圧縮型要約のみ外部API使用
- **フォールバック**: API障害時の代替手段

## インターフェース仕様

### 4.1 CLIインターフェース

#### 圧縮型要約
```bash
# 基本使用
tdw-compress document.md

# オプション指定
tdw-compress document.md --length medium --style formal --format json

# 標準入力
cat document.md | tdw-compress --length short

# バッチ処理
tdw-compress *.md --output-dir summaries/
```

#### 抽出型要約
```bash
# 基本使用
tdw-extract document.md

# オプション指定
tdw-extract document.md --sentences 10 --algorithm textrank --show-scores

# 標準入力
echo "長いテキスト..." | tdw-extract --sentences 3

# 閾値指定
tdw-extract document.md --threshold 0.7
```

### 4.2 出力形式

#### JSON形式
```json
{
  "summary": {
    "text": "要約文または抽出文のリスト",
    "type": "abstractive|extractive",
    "length_ratio": 0.25,
    "processing_time": 1.23
  },
  "metadata": {
    "source_file": "document.md",
    "source_length": 5000,
    "summary_length": 1250,
    "algorithm": "openai-gpt4|tfidf",
    "settings": {...}
  },
  "quality_metrics": {
    "scores": [0.85, 0.72, 0.68],
    "avg_score": 0.75
  }
}
```

#### テキスト形式
```text
=== 要約結果 ===

この文書は...

=== 統計情報 ===
元文書: 5000文字
要約: 1250文字 (25%)
処理時間: 1.23秒
```

#### Markdown形式
```markdown
# 要約結果

この文書は...

## 統計情報
- **元文書**: 5000文字
- **要約**: 1250文字 (25%)
- **処理時間**: 1.23秒
```

## エラーハンドリング

### 5.1 入力エラー
- **ファイル不存在**: 適切なエラーメッセージとexit code 2
- **フォーマット不正**: サポート形式の案内とexit code 2
- **ファイルサイズ超過**: 制限値の明示とexit code 2

### 5.2 処理エラー
- **API障害**: 明確なエラーメッセージとexit code 3
- **メモリ不足**: リソース不足の説明とexit code 3
- **タイムアウト**: 処理時間超過の説明とexit code 3

### 5.3 設定エラー
- **不正オプション**: 有効オプションの案内とexit code 4
- **設定ファイル不正**: 設定例の提示とexit code 4

## UNIX哲学の実践

### 6.1 単一責任の原則
- `tdw-compress`: 圧縮型要約のみ
- `tdw-extract`: 抽出型要約のみ
- 複合処理は外部で組み合わせ

### 6.2 テキストストリーム連携
```bash
# パイプライン例
cat document.md | tdw-extract --sentences 5 | tdw-compress --length short
find . -name "*.md" | xargs tdw-extract | sort -k2 -nr
```

### 6.3 沈黙は金
- 正常終了時は結果のみ出力
- 進捗は --verbose 時のみ
- エラーは標準エラー出力

### 6.4 疎結合
- 各ツールは独立実行可能
- 設定ファイルによる結合度最小化
- API依存は明示的に分離

## 実装優先度

### Phase 1 (MVP)
1. 抽出型要約のコア機能 (TF-IDF)
2. 基本CLIインターフェース
3. テキスト形式出力

### Phase 2 (標準)
1. 圧縮型要約 (OpenAI API)
2. JSON/Markdown出力
3. 設定オプション拡張

### Phase 3 (高度)
1. 高度アルゴリズム (TextRank, BERT)
2. バッチ処理機能
3. 品質メトリクス

## 参考資料

- [ROUGE評価指標](https://en.wikipedia.org/wiki/ROUGE_(metric))
- [TextRankアルゴリズム](https://web.eecs.umich.edu/~mihalcea/papers/mihalcea.emnlp04.pdf)
- [TF-IDF実装ガイド](https://scikit-learn.org/stable/modules/feature_extraction.html#tfidf-term-weighting)

---

**作成日**: 2025-08-17  
**作成者**: TDW Team  
**レビュー**: 要約機能実装前の仕様確定