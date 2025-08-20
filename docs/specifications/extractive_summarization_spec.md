# 抽出型要約によるスキーマ自動充填システム仕様書

## 1. 概要

### 1.1 目的
既存ドキュメントから関連テキストを抽出し、TDWスキーマの各フィールドを自動的に充填するシステムを構築する。生成ではなく抽出に特化することで、元文書の品質とニュアンスを保持する。

### 1.2 背景
- **現状の課題**: スキーマの手動記入は時間がかかり、既存文書があってもコピー&ペーストの繰り返し
- **解決策**: スキーマのexampleと文書を比較し、類似度の高いテキストを自動抽出
- **TDW哲学との整合**: 実用性第一、需要駆動、既存技術の活用

### 1.3 期待される価値
- **作業効率化**: スキーマ記入時間を80%削減
- **品質向上**: exampleベースの抽出で高品質を保証
- **一貫性確保**: 同じ基準での抽出により統一感を維持

## 2. システムアーキテクチャ

### 2.1 全体構成
```
入力ドキュメント → 文分割 → ベクトル化 →┐
                                          ├→ 類似度計算 → 最適マッチング → スキーマ充填
スキーマ → example抽出 → ベクトル化 ───────┘
```

### 2.2 モジュール構成
```
system/extractors/
├── __init__.py
├── document_analyzer.py      # ドキュメント解析・前処理
├── schema_parser.py          # スキーマ構造解析・example抽出
├── similarity_matcher.py     # 類似度計算・マッチング
├── schema_populator.py       # スキーマ充填・後処理
└── cli.py                   # CLIインターフェース
```

### 2.3 既存システムとの統合
- **sentence_transformers_server.py**: ベクトル化・類似度計算に再利用
- **text_utils.py**: テキスト前処理（文分割、段落抽出）に活用
- **validators.py**: 充填後のスキーマ検証に使用

## 3. 詳細設計

### 3.1 DocumentAnalyzer
```python
class DocumentAnalyzer:
    """ドキュメント解析クラス"""
    
    def __init__(self, sentence_model):
        self.sentence_model = sentence_model
        self.nlp = spacy.load("ja_core_web_sm")
    
    def analyze(self, document_path: Path) -> DocumentData:
        """ドキュメントを解析して構造化データを返す"""
        # 1. ファイル読み込み（.md, .txt, .yaml対応）
        # 2. 文・段落単位で分割
        # 3. メタデータ抽出（位置、文脈）
        # 4. ベクトル化
        return DocumentData(
            sentences=sentences,
            paragraphs=paragraphs,
            vectors=vectors,
            metadata=metadata
        )
```

### 3.2 SchemaParser
```python
class SchemaParser:
    """スキーマ解析クラス"""
    
    def parse(self, schema_path: Path) -> SchemaStructure:
        """スキーマを解析してフィールド構造とexampleを抽出"""
        # 1. YAMLスキーマ読み込み
        # 2. required_fields, optional_fields 解析
        # 3. 各フィールドのexample抽出
        # 4. フィールドタイプ・制約条件の解析
        return SchemaStructure(
            fields=fields,
            examples=examples,
            constraints=constraints
        )
```

### 3.3 SimilarityMatcher
```python
class SimilarityMatcher:
    """類似度計算・マッチングクラス"""
    
    def match(self, document_data: DocumentData, 
              schema_structure: SchemaStructure) -> MatchResults:
        """ドキュメントとスキーマexampleの類似度マッチング"""
        matches = {}
        for field_name, field_examples in schema_structure.examples.items():
            # 1. exampleをベクトル化
            # 2. コサイン類似度計算
            # 3. 閾値以上の候補を抽出
            # 4. コンテキスト考慮でランキング
            matches[field_name] = self._find_best_matches(
                document_data, 
                field_examples,
                field_constraints=schema_structure.constraints[field_name]
            )
        return MatchResults(matches)
```

### 3.4 SchemaPopulator
```python
class SchemaPopulator:
    """スキーマ充填クラス"""
    
    def populate(self, schema_structure: SchemaStructure,
                 match_results: MatchResults) -> dict:
        """マッチング結果を使用してスキーマを充填"""
        populated = {}
        for field_name, field_def in schema_structure.fields.items():
            if field_name in match_results:
                # 1. 最適な抽出テキスト選択
                # 2. フィールド制約に合わせて調整
                # 3. 型変換・フォーマット調整
                populated[field_name] = self._adapt_to_field(
                    match_results[field_name],
                    field_def
                )
        return populated
```

## 4. 抽出アルゴリズム

### 4.1 類似度計算手法
```python
def calculate_similarity(doc_vector, example_vector):
    """コサイン類似度計算"""
    return cosine_similarity(doc_vector, example_vector)
```

### 4.2 コンテキスト考慮
```python
def context_aware_matching(sentence, context_window=2):
    """前後の文脈を考慮した類似度補正"""
    # 前後の文を含めたベクトル平均
    # 位置情報による重み付け
    # セクション情報の活用
```

### 4.3 フィールドタイプ別処理

#### 文字列フィールド
- 最小/最大長制約を考慮
- 文/段落単位で抽出

#### 配列フィールド
- 複数候補から上位N個を抽出
- 重複排除・ユニーク性確保

#### 構造化フィールド
- ネストしたフィールドの再帰的処理
- 関連性の高い文書部分をグループ化

## 5. CLI設計

### 5.1 基本コマンド
```bash
# 基本的な抽出
python -m system.extractors extract \
  --document input.md \
  --schema character_schema.yaml \
  --output extracted_character.yaml

# 対話モード（複数候補から選択）
python -m system.extractors extract \
  --document input.md \
  --schema character_schema.yaml \
  --interactive \
  --candidates 3

# バッチ処理
python -m system.extractors batch \
  --documents "./novels/*.md" \
  --schema character_schema.yaml \
  --output-dir "./extracted/"
```

### 5.2 オプション
```bash
--threshold 0.7        # 類似度閾値（デフォルト: 0.6）
--language ja         # 言語指定（ja/en）
--validate           # 抽出後の自動検証
--format yaml/json   # 出力形式
--verbose           # 詳細ログ
--dry-run          # 実行せずに計画を表示
```

## 6. 実装計画

### Phase 1: 基礎実装（MVP）
1. DocumentAnalyzer基本実装
2. SchemaParser実装
3. 単純な類似度マッチング
4. 基本的なCLI

### Phase 2: 高度化
5. コンテキスト考慮アルゴリズム
6. フィールドタイプ別最適化
7. 対話モード実装

### Phase 3: 拡張
8. バッチ処理対応
9. 複数言語対応
10. 品質評価メトリクス

## 7. 品質保証

### 7.1 テスト戦略
```python
# tests/unit/test_extractors.py
class TestExtractors:
    def test_document_analysis():
        """ドキュメント解析の正確性"""
    
    def test_schema_parsing():
        """スキーマ解析の完全性"""
    
    def test_similarity_matching():
        """類似度計算の妥当性"""
    
    def test_field_population():
        """フィールド充填の適切性"""
```

### 7.2 評価メトリクス
- **抽出精度**: 人手による正解データとの一致率
- **カバレッジ**: 必須フィールドの充填率
- **処理速度**: 1000文字あたりの処理時間
- **品質スコア**: SchemaValidatorによる検証通過率

## 8. 既存システムとの差別化

### 8.1 TDW独自の強み
- **Example駆動**: スキーマのexampleが基準 = 高品質保証
- **抽出特化**: 生成ではなく抽出 = 元文書の保持
- **スキーマ統合**: TDWスキーマと完全統合

### 8.2 他システムとの比較
| 項目 | TDW抽出システム | 一般的な要約システム |
|------|----------------|-------------------|
| アプローチ | Example類似度ベース | 統計/重要度ベース |
| 出力形式 | 構造化スキーマ | 自由テキスト |
| 品質保証 | スキーマ検証 | なし |
| カスタマイズ | スキーマで定義 | パラメータ調整 |

## 9. 将来の拡張可能性

### 9.1 機械学習統合
- Fine-tuning: ドメイン特化モデル
- Active Learning: ユーザーフィードバックによる改善
- Multi-modal: 画像からの情報抽出

### 9.2 ワークフロー統合
```yaml
# instructions.yaml との統合例
tasks:
  - name: "キャラクター抽出"
    type: "extraction"
    source: "@novel_chapter1.md"
    schema: "character_schema.yaml"
    output: "luna_character.yaml"
```

### 9.3 品質改善ループ
```
抽出 → 人手修正 → 差分学習 → モデル改善
```

## 10. リスクと対策

### 10.1 技術的リスク
| リスク | 影響度 | 対策 |
|--------|--------|------|
| 類似度計算の精度不足 | 高 | 複数アルゴリズムの組み合わせ |
| 処理速度の低下 | 中 | キャッシュ機構の実装 |
| メモリ使用量 | 低 | ストリーミング処理 |

### 10.2 運用リスク
- **誤抽出**: 対話モードで確認・修正
- **過学習**: 多様なexample提供
- **言語依存**: 多言語モデル採用

## 11. 成功基準

### 11.1 定量的基準
- スキーマ記入時間: 80%削減
- 抽出精度: 85%以上
- 処理速度: 1000文字/秒以上

### 11.2 定性的基準
- ユーザー満足度: 既存手法より高い
- 保守性: モジュール単位でのテスト可能
- 拡張性: 新規スキーマへの対応容易

## 12. まとめ

本システムは、TDWの実用性第一の哲学に基づき、既存ドキュメントからスキーマを自動充填する実用的なツールである。抽出型アプローチとexample駆動設計により、高品質かつ効率的な文書処理を実現する。

既存のsentence-transformersインフラを活用し、段階的な実装により早期の価値提供を目指す。将来的には機械学習との統合により、さらなる精度向上と自動化を進める。