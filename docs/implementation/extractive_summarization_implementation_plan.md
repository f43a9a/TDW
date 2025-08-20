# 抽出型要約システム実装方針

## 1. 概要

TDWの抽出型要約システムは、既存ドキュメントからスキーマのexampleと類似した部分を抽出し、スキーマフィールドを自動充填するシステムです。

## 2. 基本原則

### 2.1 TDW哲学の遵守
- **実用性第一**: 手動記入時間を80%削減
- **単一責任の原則**: 各モジュールは明確な1つの責任
- **既存ツール活用**: 車輪の再発明を避ける
- **需要駆動**: 具体的な利用ケースに基づく実装

### 2.2 技術的原則
- **抽出型アプローチ**: 生成ではなく既存テキストからの抽出
- **Example駆動**: スキーマのexampleを品質基準として使用
- **既存インフラ活用**: sentence_transformers_server.pyを基盤として利用

## 3. システム構成

### 3.1 全体アーキテクチャ
```
入力ドキュメント → 文分割 → ベクトル化 →┐
                                        ├→ 類似度計算 → 最適マッチング → スキーマ充填
スキーマ → example抽出 → ベクトル化 ──────┘
```

### 3.2 モジュール構成
```
system/extractors/
├── __init__.py
├── schema_parser.py       # スキーマ軽量解析・example抽出（関数のみ）
├── document_analyzer.py   # ドキュメント解析・文分割（関数のみ、text_utils活用）
├── similarity_matcher.py  # 類似度マッチング（関数のみ、sentence_transformers_server連携）
├── schema_populator.py    # スキーマ充填・出力（関数のみ、YAML生成）
└── extractor.py          # メイン実行ファイル + CLI（system/summarizersパターン）
```

### 3.3 既存システムとの統合
- **sentence_transformers_server.py**: `/similarity`エンドポイントを使用
- **analysis_similarity.py**: 類似度計算ロジックを活用
- **client.py**: `calculate_similarity()`関数を使用
- **text_utils.py**: 文分割処理を流用
- **validators.py**: 出力スキーマ検証に使用

## 4. 実装計画

### Phase 1: 基盤実装（MVP）

#### 4.1 スキーマ解析機能（軽量実装）
```python
# system/extractors/schema_parser.py
def extract_schema_examples(schema_path: str) -> Dict[str, List[str]]:
    """スキーマからexampleを軽量抽出"""
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema = yaml.safe_load(f)
    
    examples = {}
    fields = schema.get('required_fields', {})
    
    for field_name, field_def in fields.items():
        if 'examples' in field_def:
            examples[field_name] = field_def['examples']
    
    return examples

def get_required_fields(schema_path: str) -> List[str]:
    """必須フィールド一覧を取得"""
    with open(schema_path, 'r', encoding='utf-8') as f:
        schema = yaml.safe_load(f)
    return list(schema.get('required_fields', {}).keys())
```

**実装内容**:
- **軽量YAML読み込み**: 標準ライブラリのyaml.safe_load()使用
- **example抽出に特化**: 既存のexamplesフィールドから直接抽出
- **既存システム尊重**: SchemaValidatorを置き換えない、相互補完
- **シンプル設計**: 複雑なフィールド解析は避けて実用性重視

**設計思想**:
- ❌ 重厚なスキーマ解析クラス → ✅ 軽量な関数ベース
- ❌ Pydanticの重複実装 → ✅ example抽出に特化した最小実装
- ❌ 車輪の再発明 → ✅ 標準ライブラリ活用

#### 4.2 文書解析機能
```python
# system/extractors/document_analyzer.py
class DocumentAnalyzer:
    def extract_sentences(self, document_path: str) -> List[str]:
        """文書から文を抽出"""
        
    def analyze_structure(self, document_path: str) -> Dict[str, Any]:
        """文書構造を解析（見出し、段落等）"""
```

**実装内容**:
- .md, .txt, .yaml ファイル対応
- 既存の`text_utils.extract_sentences()`を活用
- メタデータ抽出（位置情報、文脈）

#### 4.3 類似度マッチング機能
```python
# system/extractors/similarity_matcher.py
class SimilarityMatcher:
    def find_best_matches(self, document_sentences: List[str], 
                         schema_examples: List[str]) -> List[Dict]:
        """最適マッチングを実行"""
```

**実装内容**:
- sentence_transformers_server.pyの`/similarity`エンドポイント使用
- `client.calculate_similarity()`関数活用
- 閾値ベースのマッチング
- スコア順ソート

#### 4.4 スキーマ充填機能
```python
# system/extractors/schema_populator.py
class SchemaPopulator:
    def populate_schema(self, schema_template: Dict, 
                       match_results: List[Dict]) -> Dict:
        """マッチング結果でスキーマを充填"""
```

**実装内容**:
- マッチング結果の最適選択
- フィールドタイプに応じた変換
- 出力フォーマット調整

### Phase 2: メイン実行ファイル実装

#### 4.5 extractor.py（メイン実行 + CLI統合）
```python
# system/extractors/extractor.py
#!/usr/bin/env python3
"""抽出型要約ツール"""

def extract_to_schema(document_path: str, schema_path: str, 
                     output_path: str, threshold: float = 0.6) -> Dict:
    """メイン抽出機能"""
    # schema_parser, document_analyzer等の関数を組み合わせ

def main():
    """CLIのargparse処理"""
    parser = argparse.ArgumentParser(...)

if __name__ == "__main__":
    main()

# 実行例
python system/extractors/extractor.py \
  --document input.md \
  --schema character_schema.yaml \
  --output extracted_character.yaml
```

**実装内容**:
- **system/summarizersパターン**: 単一ファイルで機能とCLIを両方提供
- **直接実行可能**: `python extractor.py` で実行
- **モジュール利用可能**: `from system.extractors.extractor import extract_to_schema`
- **TDW一貫性**: 他のツールと同じアーキテクチャ

### Phase 3: テスト・検証

#### 4.6 動作テスト
- 単体テスト（各関数モジュール）
- 統合テスト（extractor.pyのE2E）
- 実際のスキーマ・文書での検証

## 5. データフロー

### 5.1 基本フロー
```
1. extractor.py CLI起動
   ↓
2. schema_parser.extract_schema_examples()
   ↓
3. document_analyzer.extract_sentences() 
   ↓
4. similarity_matcher.find_best_matches()
   （sentence_transformers_server経由）
   ↓
5. schema_populator.populate_schema()
   ↓
6. YAML出力
```

### 5.2 エラーハンドリング
- スキーマファイル不正
- 文書ファイル不正
- サーバー接続エラー
- 類似度計算エラー
- 出力ファイル書き込みエラー

## 6. 品質保証

### 6.1 テスト戦略
```python
# tests/unit/test_extractors/
├── test_schema_parser.py      # extract_schema_examples()等のテスト
├── test_document_analyzer.py  # extract_sentences()等のテスト  
├── test_similarity_matcher.py # find_best_matches()等のテスト
├── test_schema_populator.py   # populate_schema()等のテスト
└── test_extractor.py         # extract_to_schema()とCLIのE2Eテスト
```

### 6.2 評価指標
- **抽出精度**: example類似度85%以上
- **カバレッジ**: 必須フィールド充填率90%以上
- **処理速度**: 1000文字/秒以上
- **品質**: SchemaValidator通過率95%以上

## 7. 実装順序（MVP）

1. ✅ `sentence_transformers_server.py` - 類似度エンドポイント
2. ✅ `analysis_similarity.py` - 類似度計算ロジック  
3. ✅ `client.py` - 類似度計算クライアント
4. ⏳ `schema_parser.py` - 軽量スキーマ解析関数
5. ⏳ `document_analyzer.py` - 文書解析関数
6. ⏳ `similarity_matcher.py` - マッチング関数
7. ⏳ `schema_populator.py` - 充填関数
8. ⏳ `extractor.py` - メイン実行ファイル（CLI統合）


## 8. 期待される成果

### 8.1 定量的効果
- スキーマ記入時間: 30-60分 → 5-10分（80%削減）
- 作業精度: 手動のばらつき → example基準での一貫性
- 処理速度: リアルタイム処理

### 8.2 定性的効果
- ユーザー体験向上: 面倒な手作業の自動化
- 品質向上: example駆動による高品質保証
- 拡張性確保: 新規スキーマへの対応容易

## 9. リスク対策

### 9.1 技術的リスク
| リスク | 対策 |
|--------|------|
| 類似度精度不足 | 閾値調整、複数候補提示 |
| 処理速度低下 | 文分割最適化、並列処理 |
| メモリ不足 | ストリーミング処理 |

### 9.2 運用リスク
| リスク | 対策 |
|--------|------|
| 誤抽出 | 結果確認プロンプト、ログ出力 |
| スキーマ変更 | 自動フィールド検出 |
| サーバー障害 | 接続エラー処理、リトライ |

## 10. 次のアクション

### 今すぐ実装
1. **schema_parser.py**: 軽量スキーマ解析関数（`extract_schema_examples()`等）
2. **document_analyzer.py**: 文書解析関数（`extract_sentences()`等）  
3. **extractor.py**: メイン実行ファイル（最小限のMVP）

### 検証ポイント
- 実際のcharacter_schema.yamlでのテスト
- 小説文書からの抽出精度確認
- sentence_transformers_server.pyとの連携確認

### 設計方針の変更点
- ❌ cli.pyの個別実装 → ✅ extractor.py内でCLI統合
- ❌ クラスベース設計 → ✅ 関数ベース設計（system/summarizersパターン）
- ❌ 複雑なスキーマ解析 → ✅ 軽量なexample抽出関数

この実装方針に沿って、まず`schema_parser.py`から実装を開始します。