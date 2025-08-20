# TDW ストーリーパターン・ナレッジベース

## 概要

このディレクトリは、TDW 7段階創作ワークフローシステムで使用する49パターンのストーリーナレッジを管理します。

## 構造

```
workspace/library/knowledge/storypatterns/
├── plot_patterns/          # 7つの基本プロット（クリストファー・ブッカー準拠）
├── message_patterns/       # 7つのメッセージパターン
├── combinations/          # 49種類の組み合わせパターン（7×7）
└── README.md             # このファイル
```

## 基本設計思想

### 必要時参照システム
- 全49パターンを覚える必要なし
- overview_schema.yamlでの選択後に必要分のみ参照
- 段階的理解をサポート

### 実証済み基盤
- Case 03（並行プロット）: Quest × Educational + Tragedy × Moral
- Case 05（収束プロット）: Quest × Emotional + Tragedy × Social + Rebirth × Educational
- 既存テストケースの成功例を基盤として展開

## 活用方法

### Stage 3: ストーリー構造設計
1. overview_schema.yamlで選択したパターンを確認
2. 該当するcombinations/ファイルを参照
3. プロット展開の理解とplot_schema.yamlでの具体化

### plot_schema.yamlでの役割割り当て
各フェーズに具体的なパターン役割を割り当て：
```yaml
pattern_role:
  - "【Quest】冒険への呼び声"
  - "【Educational】仲間との絆の発見"
```

## ファイル命名規則

### combinations/
- `quest_moral.yaml` - 探求 × 道徳的
- `tragedy_paradoxical.yaml` - 悲劇 × 逆説的
- `rebirth_educational.yaml` - 再生 × 教訓的

### 英語名対応
- OvercomingTheMonster → overcoming_monster
- RagsToRiches → rags_to_riches
- Quest → quest
- VoyageAndReturn → voyage_and_return
- Comedy → comedy
- Tragedy → tragedy
- Rebirth → rebirth

### メッセージパターン日本語名
- 道徳的 → moral
- 逆説的 → paradoxical
- 社会的 → social
- 教訓的 → educational
- 宗教的/哲学的 → philosophical
- 感情的 → emotional
- 存在論的 → existential

## 更新履歴

- 2025-08-19: 初版作成、ディレクトリ構造確立