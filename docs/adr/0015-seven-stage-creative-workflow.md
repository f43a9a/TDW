# ADR-0015: 7段階創作ワークフローシステムの導入

## Status
Proposed

## Context

現在のTDWシステムでは、character_schema.yaml、location_schema.yaml、object_schema.yamlの3つのスキーマにより物語の構成要素を管理している。しかし、実際の創作プロセスにおいて「概要からの段階的詳細化」「ストーリーパターンの実践活用」「プロット・シーン・文体の体系的管理」が不足しており、完全な創作支援には限界があった。

特に以下の課題が顕在化している：
1. **断片的な要素管理**: キャラ・場所・モノは定義できるが、全体的な物語設計が困難
2. **ストーリーパターン体系の分離**: 49パターンのブループリント体系が独立しており、実際の創作に活用されていない
3. **段階的品質保証の欠如**: 概要→完成まで一貫した品質管理システムが存在しない
4. **創作フロー非対応**: 実際の小説制作プロセスと合致しないツール構成

## Decision

7段階の創作ワークフローシステムを導入し、概要から完成まで一貫した創作支援を実現する。

### 7段階ワークフロー
1. **概要決定** (overview_schema.yaml)
2. **要素詳細化** (character/location/object_schema.yaml)
3. **構造設計** (storypattern/knowledge/ 参照)
4. **プロット構築** (plot_schema.yaml)
5. **シーン設計** (scene_schema.yaml)
6. **文体決定** (style_schema.yaml)
7. **本制作実行**

### 新規スキーマ設計
- **overview_schema.yaml**: 作品コンセプト・ストーリーパターン選択・核となる要素
- **plot_schema.yaml**: 可変長展開・パターン役割割り当て・対立調和記法
- **scene_schema.yaml**: シーン詳細・プロット連携・要素統合
- **style_schema.yaml**: 文体・表現技法・textlint連携

### ナレッジベース整備
```
storypattern/knowledge/
├── plot_patterns/      # 7つの基本プロット
├── message_patterns/   # 7つのメッセージパターン
└── combinations/       # 49種類の組み合わせ（必要時参照）
```

### dependencies管理拡張
instructions.yamlを拡張し、7段階のdependencies管理と段階別品質保証を実現。

## Consequences

### 良い点
- **完全な創作支援**: 概要から完成まで一貫したワークフロー
- **ストーリーパターン実用化**: 49パターン体系の実際の創作への活用
- **段階的品質保証**: 各段階でのpytest + textlint検証
- **学習効果向上**: 体系的な創作手順の習得支援
- **UNIX哲学準拠**: 各スキーマの単一責任と組み合わせによる価値創出
- **実証済み基盤**: Case 03, 05等の成功パターンを基盤とした設計

### 悪い点
- **複雑性増加**: 7つのスキーマ管理の学習コスト
- **初期実装負荷**: 新規4スキーマの開発・検証作業
- **ナレッジベース整備**: 49パターンの体系的整理作業
- **既存ワークフロー変更**: 現在の3スキーマベースからの移行コスト

## Alternatives Considered

### 代替案1: 既存3スキーマの拡張のみ
- **却下理由**: 段階的詳細化の自然なフローを実現困難。ストーリーパターン体系との統合も不十分。

### 代替案2: プロット機能のみ追加
- **却下理由**: 概要設計・シーン詳細・文体管理が欠如し、完全な創作支援に至らない。

### 代替案3: 全機能統合スキーマ
- **却下理由**: UNIX哲学の単一責任原則に反する。保守性・拡張性が低下。

### 代替案4: 外部ツール連携重視
- **却下理由**: TDW固有のストーリーパターン体系活用が困難。統合性が低下。

## 関連
- ADR-0002: UNIX philosophy-based test separation
- ADR-0009: Schema expansion methodology
- ADR-0013: pytest quality testing unification
- storypattern/test_case/Blueprint_TestCase_03_Parallel.md
- storypattern/test_case/Blueprint_TestCase_05_Converging.md
- storypattern_comprehensive_review.md

## 変更履歴
- 2025-08-19: 初版作成