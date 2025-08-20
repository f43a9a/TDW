# ADR-0007: パープレキシティ機能実装決定事項

## Status
Accepted

## Context

パープレキシティスコア化機能の仕様策定において、理論的検討だけでは決定できない技術選択が多数存在する。「やってみないとわからない」問題を解決するため、実装を通じた検証アプローチを採用する。

## Decision

### 1. 実装優先アプローチ
**理論検討より実装検証を優先**

```python
# 最小実装でまず動かす
def calculate_perplexity(text: str) -> float:
    """rinna/japanese-gpt2-mediumで実装開始"""
    
def perplexity_to_score(perplexity: float) -> str:
    """仮閾値で実装、後で調整"""
```

### 2. 言語モデル選択
**Decision**: rinna/japanese-gpt2-mediumで開始
**Rationale**: 
- 議論するより実装して評価
- 後で他モデルと比較検証
- 日本語対応済みで導入コスト低

### 3. 閾値設定
**Decision**: 暫定的な閾値で開始
```python
DEFAULT_THRESHOLDS = {
    'excellent': (0, 50),
    'good': (51, 100),
    'acceptable': (101, 200),
    'poor': (201, float('inf'))
}
```
**Rationale**: 理論値より実測データで調整

### 4. 計測単位
**Decision**: 全文・文単位の両方実装
**Rationale**: 使い分けは実際の使用例で判断

### 5. 実装戦略
**段階的実装 + 継続的検証**

#### Phase 1: 最小動作実装 (1週間)
```
- サーバー基盤
- 基本計測機能
- pytest統合
- 1つのテストファイルで動作確認
```

#### Phase 2: 実測データ収集 (1週間)
```
- 既存artifacts/のファイルで計測
- 閾値の妥当性検証
- パフォーマンス測定
- 問題点の特定
```

#### Phase 3: 最適化・調整 (1週間)
```
- データに基づく閾値調整
- 必要に応じてモデル変更
- パフォーマンス改善
- 本格的テスト統合
```

## Alternatives Considered

### 1. 完全な事前検討アプローチ
**Pros**: 理論的に完璧な設計
**Cons**: 
- 検討時間が膨大
- 実際の使用場面との乖離リスク
- 完璧主義による実装遅延

**Decision**: 実装検証の方が効率的なため却下

### 2. 複数モデル同時実装
**Pros**: 比較データが一度に取得可能
**Cons**: 
- 実装コストが3倍
- 初期段階で不要な複雑性
- デバッグ困難

**Decision**: 段階的実装の方が現実的なため却下

## Consequences

### Positive
- **高速な問題発見**: 実装により隠れた課題が早期発見
- **データドリブン改善**: 実測値に基づく最適化
- **段階的リスク管理**: 小さく始めて大きく育てる
- **学習効果**: 実装を通じた技術習得

### Negative
- **一時的な非最適性**: 初期実装は最適解でない可能性
- **作り直しリスク**: 大幅な設計変更が必要になる可能性
- **実験的コスト**: 複数回の試行錯誤が必要

### Mitigation
- **柔軟な設計**: 後から変更しやすい構造
- **明確な検証指標**: 何を測定するか事前定義
- **時間制限**: 各フェーズに明確な期限設定

## Implementation Plan

### Week 1: 最小実装
```bash
# 目標: 1つのファイルでパープレキシティが計測できる
mkdir -p workspace/library/helpers/pytest/perplexity
touch system/server/perplexity_server.py

# 成功条件
pytest test_perplexity.py artifacts/characters/luna_restart.yaml -v
# -> luna_restart.yaml: perplexity=XX.X, score=good
```

### Week 2: データ収集
```bash
# 目標: 全artifacts/ファイルのパープレキシティデータ取得
python scripts/measure_all_perplexity.py
# -> perplexity_data.csv with actual values

# 検証項目
- 閾値の妥当性（人間の感覚との一致度）
- パフォーマンス（処理時間・メモリ使用量）
- エラーケース（長文・特殊文字・空文字等）
```

### Week 3: 最適化
```bash
# データに基づく改善
- 閾値調整
- 必要に応じてモデル変更
- パフォーマンス改善
- エラーハンドリング強化

# 最終確認
pytest workspace/library/schemas/novels/ artifacts/ -v
# -> すべてPASS
```

## Success Criteria

### 技術的成功指標
- [ ] サーバー起動時間 < 10秒
- [ ] 計測時間 < 1秒/文書
- [ ] メモリ使用量 < 2GB
- [ ] pytest統合完了

### 品質指標
- [ ] 人間評価との大まかな一致（主観的）
- [ ] 明らかに不自然な文章で高パープレキシティ
- [ ] 自然な文章で低パープレキシティ
- [ ] 一貫した結果（同一文章で同一値）

### プロセス指標
- [ ] 3週間での機能完成
- [ ] 実測データに基づく閾値設定
- [ ] 改善点の文書化

## Next Actions

1. **即座に開始**: 最小サーバー実装
2. **1日後**: 基本計測機能実装
3. **3日後**: pytest統合完了
4. **1週間後**: 初回データ収集開始

## References
- docs/specifications/perplexity_scoring_spec.md
- 既存textlint-serverアーキテクチャ
- ADR-0003: textlint Performance Optimization