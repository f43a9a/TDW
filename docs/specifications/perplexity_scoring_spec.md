# パープレキシティスコア化機能 仕様書

## 概要

本仕様書は、TDWシステムにおける文章の自然さを定量評価するパープレキシティスコア化機能の設計・実装について定義する。

### 目的
- 生成された文章の「流れの自然さ」を客観的に評価
- textlintの文法・スタイルチェックを補完する品質指標の提供
- pytestテストフレームワークでの自動品質検証

### スコープ
- 日本語文章のパープレキシティ計測機能
- 計測結果のスコア化とテスト統合
- ローカルサーバーによる高速化アーキテクチャ

## アーキテクチャ設計

### 全体構成

```
TDW System
├── perplexity-server (ローカルサーバー)
│   ├── Language Model (事前ロード済み)
│   ├── HTTP API (REST)
│   ├── Cache Layer (高速化)
│   └── Model Management
│
└── pytest-perplexity (Pythonクライアント)
    ├── HTTP Client
    ├── Calculation Functions (計測)
    ├── Scoring Functions (スコア化)
    └── Test Integration (pytest統合)
```

### 設計原則

#### 1. 機能分離
```python
# 計測機能（汎用・再利用可能）
def calculate_perplexity(text: str, model_endpoint: str) -> float
def calculate_sentence_perplexity(sentences: List[str]) -> List[float]

# スコア化機能（テスト特化）
def perplexity_to_score(perplexity: float, thresholds: Dict) -> str
def evaluate_text_naturalness(text: str) -> Dict[str, Any]
```

#### 2. ローカルサーバーアーキテクチャ
- **利点**: モデルロード時間の最小化、高速テスト実行
- **参考**: 既存textlint-serverの成功パターンを踏襲
- **実装**: HTTP APIによるクライアント・サーバー分離

#### 3. pytest統合
- 既存テストワークフローとの一貫性確保
- スキーマ定義での`pytest_command`設定
- `{target_directory}`プレースホルダー対応

## 機能仕様

### 1. パープレキシティ計測機能

#### 基本計測
```python
def calculate_perplexity(text: str, model_endpoint: str = "http://localhost:8083") -> float:
    """
    文章全体のパープレキシティを計測
    
    Args:
        text: 評価対象の日本語文章
        model_endpoint: パープレキシティサーバーのエンドポイント
        
    Returns:
        float: パープレキシティ値（低いほど自然）
    """
```

#### 詳細計測
```python
def calculate_sentence_perplexity(sentences: List[str], model_endpoint: str = None) -> List[float]:
    """
    文章を文単位に分割してパープレキシティを計測
    
    Args:
        sentences: 文のリスト
        model_endpoint: サーバーエンドポイント
        
    Returns:
        List[float]: 各文のパープレキシティ値
    """
```

### 2. スコア化機能

#### 基本スコア化
```python
def perplexity_to_score(perplexity: float, thresholds: Dict[str, tuple] = None) -> str:
    """
    パープレキシティ値をスコアに変換
    
    Args:
        perplexity: パープレキシティ値
        thresholds: スコア判定閾値
        
    Returns:
        str: "excellent" | "good" | "acceptable" | "poor"
    """
```

#### 総合評価
```python
def evaluate_text_naturalness(text: str) -> Dict[str, Any]:
    """
    文章の自然さを総合評価
    
    Returns:
        Dict containing:
        - overall_perplexity: 全体パープレキシティ
        - sentence_perplexities: 文別パープレキシティ
        - overall_score: 総合スコア
        - problematic_sentences: 問題のある文のリスト
    """
```

### 3. テスト統合

#### スキーマ設定例
```yaml
# character_schema.yaml
perplexity_validation:
  enabled: true
  server_url: "http://localhost:8083"
  thresholds:
    excellent: [0, 50]
    good: [51, 100]
    acceptable: [101, 200]
    poor: [201, float('inf')]
  target_fields:
    - "background.formative_experiences"
    - "personality.internal_conflict"
  pytest_command: "pytest workspace/library/helpers/pytest/test_perplexity.py {target_directory} -v"
```

#### テストケース例
```python
def test_character_perplexity_quality(valid_character_samples):
    """キャラクター設定文章の自然さテスト"""
    for sample in valid_character_samples:
        result = evaluate_text_naturalness(sample['background']['formative_experiences'])
        assert result['overall_score'] in ['excellent', 'good', 'acceptable']
```

## 技術仕様

### サーバー実装

#### エンドポイント設計
```
POST /calculate
Content-Type: application/json

Request:
{
  "text": "評価対象の文章",
  "mode": "overall" | "sentence",
  "options": {
    "cache": true,
    "model": "default"
  }
}

Response:
{
  "perplexity": 45.2,
  "sentence_perplexities": [42.1, 48.3],
  "processing_time": 0.123
}
```

#### 使用言語モデル
- **Primary**: rinna/japanese-gpt2-medium
- **Backup**: BERT-based approximation
- **選択理由**: 日本語対応、ローカル実行可能、適切なサイズ

### ディレクトリ構造

```
workspace/library/helpers/pytest/
├── perplexity/
│   ├── __init__.py
│   ├── calculator.py          # 計測機能
│   ├── scorer.py              # スコア化機能
│   ├── client.py              # HTTPクライアント
│   ├── test_perplexity.py     # テストケース
│   └── conftest.py            # pytestフィクスチャ

system/server/
├── perplexity_server.py       # Pythonサーバー実装
├── requirements.txt           # 依存関係
└── setup.sh                   # 自動セットアップ

docs/specifications/
└── perplexity_scoring_spec.md # 本仕様書
```

### 設定ファイル

#### サーバー設定
```yaml
# system/server/perplexity_config.yaml
server:
  host: "localhost"
  port: 8083
  workers: 1

model:
  name: "rinna/japanese-gpt2-medium"
  cache_size: 1000
  max_length: 1024

performance:
  timeout: 30
  batch_size: 16
  enable_cache: true
```

## 実装計画

### Phase 1: 基盤実装
- [ ] パープレキシティサーバーの基本実装
- [ ] 基本計測機能 (`calculate_perplexity`)
- [ ] 基本スコア化機能 (`perplexity_to_score`)
- [ ] pytestプラグイン基盤

### Phase 2: 統合・最適化
- [ ] 詳細計測機能 (`calculate_sentence_perplexity`)
- [ ] 総合評価機能 (`evaluate_text_naturalness`)
- [ ] キャッシュ機能実装
- [ ] 既存テストとの統合

### Phase 3: 拡張機能
- [ ] 複数モデル対応
- [ ] 詳細分析レポート
- [ ] 可視化機能
- [ ] パフォーマンス最適化

## 品質要件

### パフォーマンス
- **初回計測**: < 3秒（モデルロード含む）
- **2回目以降**: < 500ms（キャッシュ活用）
- **メモリ使用量**: < 2GB（モデル含む）

### 精度
- **基準**: 人間評価者との相関係数 > 0.7
- **再現性**: 同一テキストで一貫した結果
- **安定性**: 類似テキストで近似値

### 可用性
- **サーバー起動時間**: < 10秒
- **エラー許容**: 適切なフォールバック機能
- **依存関係**: 最小限の外部依存

## 検討事項・未解決問題

### 1. 言語モデル選択の妥当性

**課題**: 
- rinna/japanese-gpt2-mediumが日本語文章評価に最適か？
- モデルサイズと精度のトレードオフ
- 特定ドメイン（小説・技術文書）への最適化の必要性

**検討すべき代替案**:
- GPT-2の他のバリエーション
- BERT-based perplexity approximation
- 複数モデルのアンサンブル

### 2. スコア化閾値の設定方法

**課題**:
- 「自然さ」の定量的基準の設定根拠
- ジャンル別（小説・説明文・対話）の閾値差異
- 個人の文体差による評価のばらつき

**必要な検証**:
- 人間評価者による基準データセット作成
- 既存文章コーパスでの統計分析
- ドメイン特化の閾値調整

### 3. 計測単位の最適化

**課題**:
- 文・段落・全文のどのレベルが最も有効か？
- 文の境界検出の精度（特に対話文・箇条書き）
- 長文における局所的品質と全体品質の関係

**検証項目**:
- 各レベルでの評価精度比較
- 文分割アルゴリズムの選択
- 文脈を考慮した評価手法

### 4. パフォーマンス最適化戦略

**課題**:
- モデルロード時間の最小化手法
- 大量テキスト処理時のメモリ管理
- 並列処理による高速化の実現性

**検討事項**:
- モデルの軽量化・量子化
- バッチ処理の最適化
- GPUアクセラレーション活用

### 5. 既存ツールとの統合方針

**課題**:
- textlintとの役割分担と相互補完
- 重複する品質指標の整理
- 統合レポート機能の設計

**設計検討**:
- 品質指標の優先順位付け
- 複合スコアリング手法
- ユーザーフレンドリーな結果表示

## 参考資料

- [ADR-0006: パープレキシティスコア化機能のアーキテクチャ設計](../adr/0006-perplexity-scoring-architecture.md)
- [ADR-0003: textlint Performance Optimization](../adr/0003-textlint-performance-optimization.md)
- [pytest仕様書](pytest_spec.md)
- [既存textlint-serverアーキテクチャ](../tools/textlint-server.md)

## 更新履歴

| 日付 | バージョン | 更新内容 | 更新者 |
|------|------------|----------|--------|
| 2025-08-17 | 1.0.0 | 初版作成 | TDW Team |