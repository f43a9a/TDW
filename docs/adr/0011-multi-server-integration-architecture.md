# ADR-0011: マルチサーバー統合アーキテクチャ

## ステータス
承認済み

## 背景
TDWシステムの進化により、複数の専門サーバーが必要となった。各機能の専門性と性能要求に応じて、以下のサーバーシステムが独立稼働している：

1. **textlint_server.py** (8080): 文章品質チェック
2. **transformers_server.py** (8081): 文章困惑度計算・生成AI  
3. **start_textlint_server.py** (8082): textlint起動管理
4. **sentence_transformers_server.py** (8084): 重要度分析・意味分析

### アーキテクチャ課題
- **サーバー間連携**: 各サーバーの独立性を保ちつつ統合的な品質保証を実現
- **ポート管理**: 競合回避と体系的な番号管理
- **依存関係**: 異なる機械学習ライブラリの共存
- **障害伝播**: 単一サーバー障害が全体に影響しない設計
- **統一品質保証**: 分散システムでの一貫した品質基準

## 決定

### 統合アーキテクチャ：独立サーバー + 統一クライアント
**マイクロサービス風のアーキテクチャ**を採用：

```
TDW Client (pytest + CLI)
    ↓ HTTP REST API
┌─────────────────────────────┐
│ Distributed Server Layer   │
├─────────────────────────────┤
│ textlint_server    :8080    │ ← 文章品質（Node.js）
│ transformers_server :8081   │ ← 困惑度・生成AI（Python + transformers）
│ start_textlint     :8082    │ ← textlint管理（Python bridge）
│ sentence_transformers_server :8084 │ ← 重要度・意味分析（Python + sentence-transformers）
└─────────────────────────────┘
```

### ポート体系設計
```yaml
ポート割り当て体系:
  8080: textlint (Node.js) - 基盤となる文章品質
  8081: perplexity (Python) - AI品質分析
  8082: start_textlint (Python) - textlint bridge
  8083: [予約] - 将来拡張用
  8084: importance (Python) - 意味分析
  8085-8089: [予約] - 追加サーバー用
```

**決定理由**：
- 機能別に明確なポート分離
- 8083予約による拡張性確保
- 技術スタック別のグルーピング（Node.js: 808x、Python: 808x）

### 技術スタック分離戦略

#### Node.js系（8080-8082）
```javascript
// textlint生態系の活用
textlint_server.py → Node.js textlint_engine
start_textlint_server.py → Python bridge → Node.js
```

#### Python系（8081, 8084+）
```python
# 機械学習・NLP特化
transformers_server.py → transformers + torch
sentence_transformers_server.py → sentence-transformers + spaCy
```

### 統一クライアントアーキテクチャ
```python
# workspace/library/tests/ 配下での統合クライアント
class TDWQualityClient:
    def textlint_check(text) → POST :8080/check
    def perplexity_score(text) → POST :8081/calculate  
    def importance_analysis(text) → POST :8084/calculate
    
    def integrated_quality_check(text):
        # 全サーバーへの並列アクセス
        return {
            "textlint": self.textlint_check(text),
            "perplexity": self.perplexity_score(text), 
            "importance": self.importance_analysis(text)
        }
```

### 障害分離設計
各サーバーの独立性確保：

1. **個別ヘルスチェック**
```python
GET :8080/health → textlint状態
GET :8081/health → perplexity状態
GET :8084/health → importance状態
```

2. **グレースフル・デグラデーション**
```python
# 一部サーバー不通時の動作継続
if textlint_available:
    run_textlint_checks()
if perplexity_available:
    run_perplexity_analysis()
# 利用可能な機能のみ実行
```

3. **依存関係の最小化**
- 各サーバーは独立したrequirements.txt
- 共通ライブラリの重複許可（安定性優先）
- データ共有なし（HTTP APIのみ）

## 結果

### 運用安定性
- **単一障害耐性**: 1つのサーバー障害が他に影響しない
- **独立スケーリング**: 負荷に応じたサーバー別最適化
- **段階的デプロイ**: サーバー単位での更新・ロールバック

### 開発効率性
```yaml
開発チーム分離:
  textlint: Node.js専門チーム
  ML系: Python + AI専門チーム
  統合: pytest + TDWコアチーム

技術スタック最適化:
  - textlint: Node.js生態系の活用
  - perplexity: PyTorch + transformers最適化
  - importance: spaCy + sentence-transformers特化
```

### 統合品質保証
```python
# workspace/library/tests/conftest.py での統合テスト
def test_integrated_quality_pipeline():
    results = tdw_client.integrated_quality_check(test_text)
    assert results["textlint"]["errors"] == 0
    assert results["perplexity"]["score"] < threshold
    assert results["importance"]["high_priority_count"] > 0
```

## 学んだ教訓

### 成功要因
1. **技術スタック尊重**: Node.js、Pythonそれぞれの最適活用
2. **境界明確化**: REST APIによる言語・環境横断
3. **独立性確保**: 各サーバーの自律稼働
4. **統一インターフェース**: クライアント側でのAPI統一

### 運用課題
1. **サーバー管理複雑化**: 4つのプロセス監視・管理
2. **ネットワーク依存**: サーバー間通信の遅延・障害リスク
3. **デバッグ困難性**: 分散システムでのトラブルシューティング

### 技術的制約
- **メモリ使用量**: 各サーバーでのモデル重複ロード
- **起動時間**: 複数サーバーの順次初期化
- **ポート消費**: 多数のポート占有

## 今後の方針

### 継続的改善
- **オーケストレーション**: Docker Composeでの統合管理検討
- **監視システム**: 統合ヘルスチェック・ログ集約
- **キャッシュ共有**: Redis等での計算結果キャッシュ

### 拡張可能性
```yaml
追加予定サーバー:
  summarization_server :8085 - 要約生成
  translation_server   :8086 - 多言語対応
  style_analysis_server:8087 - 文体分析
```

### アーキテクチャ進化
- **API Gateway**: 統一エンドポイントでのルーティング
- **負荷分散**: 高負荷サーバーのスケールアウト対応
- **設定管理**: 統一設定システムでの運用簡素化

このADRは、TDWシステムの分散アーキテクチャの基盤を確立し、将来的なサーバー追加・統合の指針となる。