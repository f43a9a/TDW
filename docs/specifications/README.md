# TDW仕様書体系

## 概要

TDWシステムは段階的に成長するシステムのため、仕様書も「生きたドキュメント」として設計されています。
事前にすべてを定義するのではなく、実装と共に成長する仕様書体系を採用しています。

## 仕様書の3層構造

### 1. コア仕様（Core Specifications）
**変更頻度：低** - システムの基盤となる不変の仕様

- [instructions_spec.md](instructions_spec.md) - タスク定義の仕様 ✅
- [schema_spec.md](schema_spec.md) - スキーマ構造の仕様 ✅
- [pytest_spec.md](pytest_spec.md) - テスト仕様 📝
- [interface_spec.md](interface_spec.md) - コンポーネント間インターフェース 📝

### 2. 実装仕様（Implementation Specifications）
**変更頻度：中** - 具体的な実装の仕様

- [cli_tools_spec.md](cli_tools_spec.md) - CLIツールの仕様 📝
- [server_api_spec.md](server_api_spec.md) - サーバーAPI仕様 📝
- [workflow_spec.md](workflow_spec.md) - 実行ワークフロー 📝

### 3. カタログ仕様（Catalog Specifications）
**変更頻度：高** - 追加されていくコンポーネントのカタログ

- [schema_catalog.md](schema_catalog.md) - 利用可能なスキーマ一覧 📝
- [instruction_catalog.md](instruction_catalog.md) - タスクテンプレート一覧 📝
- [test_patterns.md](test_patterns.md) - テストパターン集 📝

## 仕様書の成長モデル

```
初期段階（MVP）
├── コア仕様を固定
├── 最小限の実装仕様
└── カタログは空

成長段階
├── コア仕様は不変
├── 実装仕様を拡充
└── カタログに事例追加

成熟段階
├── コア仕様は不変
├── 実装仕様が安定
└── カタログが充実
```

## 仕様書作成のルール

### 1. 段階的詳細化
```yaml
第1段階: インターフェース定義
  - 入出力の形式
  - 必須パラメータ
  
第2段階: 実装詳細
  - 処理フロー
  - エラーハンドリング
  
第3段階: 最適化・拡張
  - パフォーマンス仕様
  - 拡張ポイント
```

### 2. 実例駆動
- 抽象的な定義より具体例を重視
- 実際に動くサンプルを提供
- ユースケースから逆算

### 3. 増分的更新
- 新しいスキーマ追加 → schema_catalog.md更新
- 新しいテストパターン発見 → test_patterns.md追加
- APIエンドポイント追加 → server_api_spec.md更新

## 仕様書の相互参照

```mermaid
graph TD
    A[要件定義書] --> B[コア仕様]
    B --> C[instructions_spec]
    B --> D[schema_spec]
    B --> E[pytest_spec]
    
    C --> F[実装仕様]
    D --> F
    E --> F
    
    F --> G[cli_tools_spec]
    F --> H[server_api_spec]
    F --> I[workflow_spec]
    
    G --> J[カタログ]
    H --> J
    I --> J
    
    J --> K[schema_catalog]
    J --> L[instruction_catalog]
    J --> M[test_patterns]
```

## 仕様書のステータス

- ✅ 完了
- 📝 作成予定
- 🔄 更新中
- ⚠️ 要改訂
- 🗑️ 廃止予定

## 次のステップ

1. **pytest_spec.md** - スキーマに対応するテストの書き方
2. **cli_tools_spec.md** - CLIツールのインターフェース
3. **workflow_spec.md** - 典型的な使用フロー

## 仕様書メンテナンス指針

### 更新タイミング
- 新機能追加時：該当する仕様書を更新
- バグ修正時：仕様の不明確な点を明確化
- リファクタリング時：実装仕様を最新化

### レビューサイクル
- コア仕様：四半期ごと
- 実装仕様：月次
- カタログ：随時更新

### 廃止プロセス
1. 廃止予定マーク（🗑️）を付与
2. 1ヶ月の移行期間
3. 代替仕様への参照を追加
4. アーカイブへ移動

## 仕様書テンプレート

各仕様書は以下の構造に従います：

```markdown
# [仕様書名]

## メタデータ
metadata:
  version: "1.0.0"
  status: "draft|stable|deprecated"
  last_updated: "YYYY-MM-DD"
  author: "作成者"
  
## 概要
この仕様書の目的と範囲

## 詳細仕様
具体的な仕様内容

## 実例
動作する具体例

## 関連仕様
他の仕様書との関係

## 変更履歴
- v1.0.0: 初版
```