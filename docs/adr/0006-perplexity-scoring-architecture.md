# ADR-0006: パープレキシティスコア化機能のアーキテクチャ設計

## Status
Proposed

## Context

### 現在の課題
- TDWシステムにおいて、生成された文章の「自然さ」を定量的に評価する手段が不足
- textlintは文法・スタイルチェックを提供するが、文章の流れの自然さは測定できない
- 手動レビューに依存した品質評価では効率性と客観性に限界

### パープレキシティとは
- 言語モデルが次の単語/文字を予測する際の困難度を示す指標
- 低いパープレキシティ = 予測しやすい（自然な文章）
- 高いパープレキシティ = 予測困難（不自然・複雑な文章）
- 文章の流れの自然さを定量的に評価可能

### 要件
1. **機能要件**
   - 日本語文章のパープレキシティを文章/段落単位で計測
   - 計測結果をスコア化して品質評価に活用
   - 既存のpytestテストフレームワークに統合

2. **非機能要件**
   - 高速性：ローカルサーバーによるモデルロード最適化
   - 再利用性：計測機能とスコア化機能の分離
   - 拡張性：他のテキスト品質指標との統合可能性

## Decision

### アーキテクチャ選択

#### 1. ローカルサーバーアーキテクチャの採用
textlint-serverと同様の方式を採用：
```
TDW System
├── perplexity-server (Node.js/Python)
│   ├── Language Model (事前ロード)
│   ├── HTTP API
│   └── Cache Layer
└── pytest-perplexity (Python Client)
    ├── HTTP Client
    ├── Scoring Functions
    └── Test Integration
```

#### 2. 機能分離設計
```python
# 計測関数（再利用可能）
def calculate_perplexity(text: str, model_endpoint: str) -> float
def calculate_sentence_perplexity(sentences: List[str]) -> List[float]

# スコア化関数（テスト特化）
def perplexity_to_score(perplexity: float, thresholds: Dict) -> str
def evaluate_text_naturalness(text: str) -> Dict[str, Any]
```

#### 3. 言語モデル選択
- **Primary**: GPT-2 Japanese (rinna/japanese-gpt2-medium)
- **Alternative**: BERT-based models for perplexity approximation
- **Rationale**: 
  - 日本語対応
  - ローカル実行可能
  - 適切なモデルサイズ（速度と精度のバランス）

#### 4. 実装段階
```
Phase 1: Core Implementation
├── perplexity-server基盤構築
├── 基本計測機能実装
└── pytest統合

Phase 2: Optimization & Integration
├── キャッシュ機能実装
├── スコア化ロジック最適化
└── 既存テストとの統合

Phase 3: Enhancement
├── 複数モデル対応
├── 詳細分析機能
└── 可視化機能
```

## Alternatives Considered

### 1. インライン実装（サーバーなし）
**Pros**: シンプルな実装
**Cons**: 
- 毎回のモデルロードでパフォーマンス劣化
- メモリ使用量の増大
- テスト実行時間の大幅増加

**Decision**: パフォーマンス要件を満たさないため却下

### 2. 外部API使用（OpenAI GPT等）
**Pros**: 高精度、実装コスト低
**Cons**:
- ネットワーク依存
- コスト発生
- レート制限
- データプライバシー懸念

**Decision**: ローカル実行要件に反するため却下

### 3. 単一統合関数アプローチ
**Pros**: 実装が簡単
**Cons**:
- 再利用性の低下
- テスト可能性の低下
- 機能拡張時の複雑化

**Decision**: 再利用性要件に反するため却下

## Consequences

### Positive
- **高速化達成**: サーバーアーキテクチャによりモデルロード時間を最小化
- **再利用性**: 計測機能を他のツールでも活用可能
- **テスト統合**: 既存のpytestワークフローにシームレス統合
- **品質向上**: 定量的な文章品質評価により客観的品質保証

### Negative
- **複雑性増加**: サーバー管理とクライアント実装が必要
- **依存関係**: Node.jsまたはPythonサーバーへの依存
- **初期コスト**: モデルダウンロードと初期設定のオーバーヘッド

### Mitigation Strategies
- **複雑性**: textlint-serverの成功パターンを踏襲し、設定を最小化
- **依存関係**: Dockerコンテナ化によるポータビリティ確保
- **初期コスト**: 自動セットアップスクリプト提供

## Implementation Notes

### Directory Structure
```
workspace/library/helpers/pytest/
├── perplexity/
│   ├── __init__.py
│   ├── calculator.py      # 計測関数
│   ├── scorer.py          # スコア化関数
│   ├── client.py          # HTTPクライアント
│   └── test_perplexity.py # テストケース

system/server/
├── perplexity_server.py   # Python実装
└── perplexity_server.js   # Node.js実装（代替）
```

### Configuration Example
```yaml
# schema.yaml
perplexity_validation:
  enabled: true
  server_url: "http://localhost:8083"
  thresholds:
    excellent: 0-50
    good: 51-100
    acceptable: 101-200
    poor: 201+
  pytest_command: "pytest test_perplexity.py {target_directory} -v"
```

## References
- ADR-0003: textlint Performance Optimization
- docs/specifications/pytest_spec.md
- 既存textlint-serverアーキテクチャ