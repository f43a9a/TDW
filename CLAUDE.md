# CLAUDE.md - TDWストーリーテリングシステム開発方針

## システム概要

TDWは**Christopher Bookerの「Seven Basic Plots」理論を実装した体系的小説創作支援システム**です。

### 核心的特徴
- **57ファイル知識ベース**: 7つの基本プロット × 7つのメッセージパターン + 基本パターン = 包括的物語理論実装
- **5段階創作フロー**: Overview → Character → Plot → Scene → Style の段階的制作プロセス
- **統合品質保証**: pytest（構造検証）+ textlint（文章品質）による二重チェックシステム
- **MBTI基盤ペルソナ**: 架空作家プロファイルによる一貫した文体制御

### 実装完了状況
- ✅ 基本プロットパターン 7ファイル
- ✅ メッセージパターン 7ファイル  
- ✅ 組み合わせパターン 43ファイル
- ✅ 5つの基本スキーマ（overview, character, plot, scene, author_profile）
- ✅ 統合創作ワークフロー（novel_creation_workflow.yaml）

## 1. 開発理念

本プロジェクトは、理論的基盤（Christopher Booker理論）と実用的品質保証（UNIX哲学）を統合した堅牢なシステム開発を目指します。「早く動くものを作る」のではなく、「正しく動き続けるものを作る」ことを最優先とします。

### 1.1 ツールキット志向

TDWはシステムではなく**ツールキット**です。以下の原則で運営されます：

#### 有機的成長の原則
- **使いながら育てる**: 実際の需要に基づいて機能を追加
- **システム構築禁止**: 大規模な事前設計・一括実装を避ける
- **需要駆動開発**: 具体的な利用ケースが発生してから機能実装

#### 実用性第一
```bash
# ❌ 悪い例：システム思考
「文章品質検査システムを構築しよう」
→ 設計書作成 → 全機能実装 → 統合テスト

# ✅ 良い例：ツールキット思考  
「今、この文書の重要度を知りたい」
→ 最小限の重要度分析ツール作成 → 使用 → 改善
```

#### 漸進的拡張
- **MVP優先**: 最小限の動作する機能から開始
- **実用フィードバック**: 実際の利用での問題発見・解決
- **必要に応じた統合**: 複数ツールの組み合わせで価値が生まれた時点で統合検討

#### 需要検証の原則
新機能は以下の条件を満たす場合のみ実装：
- [ ] **明確な利用ケース**: 「〇〇の時に××したい」が明確
- [ ] **既存ツール不足**: 現在のツールでは解決できない
- [ ] **実用頻度**: 定期的な利用が予想される

### 1.2 TDWストーリーテリングシステムの基本的な使い方

#### 5段階創作ワークフロー
TDWシステムは段階的な小説創作ワークフローを提供します：

```yaml
Overview → Character → Plot → Scene → Style
概要設計 → 人物造形 → 筋書構築 → 場面設計 → 文体確立
```

#### 基本概念
- **Christopher Bookerパターン**: 7つの基本プロット理論の実装
- **メッセージパターン**: 道徳的・逆説的・社会的・教育的・哲学的・感情的・実存的の7類型
- **5段階スキーマ**: overview, character, plot, scene, author_profile による体系的設計
- **空欄補完**: null/TBD 部分をユーザーとの対話で決定
- **品質検証**: pytest（構造チェック）+ textlint（文章品質）による二重保証

#### 知識ベース活用
57ファイルの包括的物語パターン知識ベース：
- **基本プロット**: 7ファイル（quest.yaml, comedy.yaml等）
- **メッセージパターン**: 7ファイル（moral.yaml, philosophical.yaml等）  
- **組み合わせパターン**: 43ファイル（quest_moral.yaml等）
- **空欄補完**: 実行時にユーザーとの対話で詳細を決定
- **品質検証**: pytest（構造チェック）+ textlint（文章品質）

#### 実行フロー
1. **タスク定義**: instructions.yamlで作成したいものを構造化
2. **空欄補完**: null/TBD部分をユーザーとの対話で決定
3. **段階的作成**: 依存関係に基づいてアーティファクトを順次作成
4. **品質保証**: 各段階でスキーマ検証・文章品質チェック
5. **成果物生成**: 検証をパスした完成ファイル

#### 重要な原則
- **勝手な成果物作成禁止**: 必ずinstructions.yamlベースで実行
- **品質検証必須**: pytest + textlintをパスするまで完了とみなさない
- **対話的決定**: 空欄は推測せず、必ずユーザーに確認
- **段階的実行**: 大きなタスクを小さなアーティファクトに分割

#### 参考資料と実装例

**詳細なドキュメント（必読）**:
- **docs/guides/user_guide.md**: TDWシステムの具体的な使用例とやり取りパターン
- **docs/specifications/instructions_spec.md**: instructions.yamlの書き方詳細仕様
- **workspace/library/README.md**: スキーマテンプレートの使用方法

**実際のファイル例**:
- **workspace/library/instructions/novel_creation_workflow.yaml**: 5段階創作ワークフローの実例
- **workspace/library/schemas/novels/overview_schema.yaml**: 概要設計スキーマ
- **workspace/library/knowledge/storypatterns/combinations/quest_moral.yaml**: パターン組み合わせ例

**実行フローの詳細**:
1. instructions.yaml読み込み → タスク構造把握
2. 空欄検出（`reference_doc: null`等）→ ユーザーに質問
3. 依存関係順にアーティファクト作成（`dependencies`参照）
4. 各段階でスキーマ検証（pytest）+ 文章品質（textlint）
5. artifacts/ディレクトリに完成ファイル出力

**ユーザーとの対話パターン**:
- 空欄発見時（reference_doc: null等）: 「○○の参考資料について教えてください」
- 依存関係確認時: 前段階の成果物を自動参照（`dependencies`で指定）
- 提案時: 「3パターン生成しました。どれがいいですか？」
- 確認時: 「この方向で進めてOK？」
- エラー時: 「テストが失敗しました。修正しますか？」

**重要な区別**:
- `reference_doc: null` = 空欄補完対象（ユーザーに質問）
- `dependencies: ["前段階"]` = 自動参照（前段階の成果物を使用）

#### TDWシステム実行例

```bash
# 1. 基本ワークフローのコピー
cp workspace/library/instructions/novel_creation_workflow.yaml my_novel.yaml

# 2. 対話的創作プロセスの実行
python -m system.cli.workflow my_novel.yaml
# → Overview設計 → Character造形 → Plot構築 → Scene設計 → Style確立

# 3. 品質検証の実行
pytest workspace/library/tests/schema_validation.py -v
textlint artifacts/*.md --config .textlintrc.yml

# 4. 成果物の確認
ls artifacts/
# → my_novel_overview.yaml, my_novel_character.yaml, my_novel_plot.yaml 等
```

#### パターン参照例

```bash
# Quest + Moral パターンの参照
cat workspace/library/knowledge/storypatterns/combinations/quest_moral.yaml

# 基本プロットパターンの一覧
ls workspace/library/knowledge/storypatterns/plot_patterns/

# メッセージパターンの一覧  
ls workspace/library/knowledge/storypatterns/message_patterns/
```

## 2. UNIX哲学の実践

### 2.1 基本原則

#### 単一責任の原則（Do One Thing Well）
- 各CLIツールは単一の明確な目的を持つ
- 複合的な処理は、ツールの組み合わせで実現する

#### テキストストリームによる連携
- パイプライン処理で各ツールが標準入出力で連携
- 疎結合の維持でツール間の依存関係を最小化

#### 沈黙は金（Rule of Silence）
- 正常終了時は必要最小限の出力
- 進捗表示は`--verbose`オプション使用時のみ
- エラーは標準エラー出力へ

### 2.2 フォールバック禁止の原則

エラーを隠蔽するフォールバック処理は禁止。失敗は明確に伝える。

## 3. 車輪の再発明禁止原則

### 3.1 既存ツール活用の徹底

- **検証システム**: Pydanticを使用、カスタム検証器は作らない
- **エラーメッセージ**: ツールが提供するメッセージをそのまま活用
- **文章処理**: textlint、spaCy等の既存ツールをラップ

### 3.2 開発フェーズ

1. **既存ツール調査・選定**: 機能要件に最適なツールを選定
2. **アダプター層実装**: TDWスキーマと既存ツールの橋渡し
3. **CLIインターフェース実装**: 薄いCLI層、ビジネスロジックは既存ツールに委譲

### 3.3 実装禁止事項

1. **車輪の再発明の禁止** - 既存の優秀なツールを活用する
2. **フォールバックの禁止** - エラーは明示的に処理
3. **エラーメッセージの手書き禁止** - ツールが提供するメッセージを活用
4. **既存ツールより劣る自作の禁止** - 高品質な既存実装を尊重

## 4. 品質保証戦略

### 4.1 テスト戦略

#### テストカバレッジ目標
- 全体: 80%以上
- コアロジック: 90%以上
- エラーハンドリング: 100%

#### テストピラミッド
- 単体テスト (60%): 純粋関数、クラスメソッド、エラーケース
- 統合テスト (30%): ツール間連携、APIモック使用
- E2Eテスト (10%): 実際のファイルI/O、CLIコマンド実行

### 4.2 静的解析ツール

- **mypy**: 型ヒント検証（strict mode）
- **ruff**: リンター・フォーマッター
- **black**: コードフォーマット
- **pytest**: テスト実行・カバレッジ測定

## 5. エラー処理方針

### 5.1 エラーの分類

- **InputError**: 入力データに関するエラー（exit_code: 2）
- **ProcessingError**: 処理中のエラー（exit_code: 3）
- **ConfigurationError**: 設定に関するエラー（exit_code: 4）

### 5.2 基本方針

- エラーは適切な例外クラスで分類
- 標準エラー出力への明確なメッセージ
- 適切な終了コード設定

## 6. 開発ワークフロー

### 6.1 実装チェックリスト

- [ ] 仕様書の作成・更新
- [ ] ADRの記録（設計判断がある場合）
- [ ] テストケース作成（実装前）
- [ ] 本実装
- [ ] 型ヒント・エラーハンドリング
- [ ] 品質チェック通過
- [ ] ドキュメント更新

### 6.2 継続的改善

#### 定期レビュー
- テストカバレッジの推移
- 静的解析の警告数
- パフォーマンスメトリクス
- ドキュメントの更新状況

#### メトリクス収集
実行時間、メモリ使用量、入力サイズ等のパフォーマンスメトリクスを継続監視

## 7. ドキュメント第一主義

### 7.1 必須ドキュメント

#### 仕様書群
- 機能仕様書、技術仕様書、API仕様書、データ仕様書

#### ADR (Architecture Decision Records)
重要な設計判断は必ずADRで記録・共有

### 7.2 各ツールのREADME

- 解決する単一の問題を明確に記述
- 使用方法、オプション、入出力仕様
- エラーコード、実行例

## 8. 実装禁止事項

### 8.1 モック実装の禁止

**絶対的禁止**: インストール時間や実装困難を理由としたモック版・簡易版の作成

```python
# ❌ 絶対にやってはいけない例
def calculate_mock_perplexity(text):
    """モック実装 - 後で本実装に置き換え予定"""
    return random.random() * 100  # 禁止！
```

**理由**:
- モックは必ず技術的負債となる
- 後で作り直すことが確定している無駄な作業
- モックと本実装の差分によるバグの温床
- テストの信頼性を著しく損なう

**正しいアプローチ**:
```python
# ✅ 最初から本実装
def calculate_perplexity(text):
    """実際のモデルを使用した本実装"""
    # インストールに15分かかっても、本物を使う
    return actual_model.calculate(text)
```

**例外なし**: 
- 「インストールに時間がかかる」→ 待つ
- 「環境構築が複雑」→ 正しく構築する
- 「テストのため」→ 本実装でテストする

### 8.2 その他の禁止事項（既存）

1. **車輪の再発明の禁止** - 既存の優秀なツールを活用する
2. **フォールバックの禁止** - エラーは明示的に処理
3. **エラーメッセージの手書き禁止** - ツールが提供するメッセージを活用
4. **ドキュメントなし実装の禁止** - 先にドキュメント、後に実装  
5. **テストなしマージの禁止** - カバレッジ80%未満は不可
6. **型ヒントなしコードの禁止** - mypyのstrict modeで検証
7. **単一責任違反の禁止** - 一つのツールは一つの仕事
8. **暗黙的な依存の禁止** - 全ての依存は明示的に
9. **既存ツールより劣る自作の禁止** - 高品質な既存実装を尊重

## 9. 参考資料

- [The Art of Unix Programming](http://www.catb.org/~esr/writings/taoup/html/)
- [Python Type Hints Best Practices](https://docs.python.org/3/library/typing.html)
- [Test Driven Development](https://www.amazon.com/Test-Driven-Development-Kent-Beck/dp/0321146530)
- [Architecture Decision Records](https://adr.github.io/)