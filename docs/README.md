# TDW Documentation Structure

本プロジェクトのドキュメント体系と管理方針について説明します。

## ドキュメント構造

```
docs/
├── README.md                    # このファイル - ドキュメント体系の説明
├── specifications/              # 仕様書群
│   ├── functional_spec.md       # 機能仕様書
│   ├── technical_spec.md        # 技術仕様書
│   ├── api_spec.md             # API仕様書
│   ├── data_spec.md            # データ仕様書
│   └── security_spec.md        # セキュリティ仕様書
├── adr/                        # Architecture Decision Records
│   ├── template.md             # ADRテンプレート
│   ├── 0001-directory-structure.md
│   ├── 0002-unix-philosophy-test-separation.md
│   ├── 0003-textlint-performance-optimization.md
│   └── 0004-textlint-engine-api-evaluation.md
├── tools/                      # 各ツールのドキュメント
│   ├── importance-analyzer.md   # 重要度分析ツール
│   ├── textlint-wrapper.md     # textlint統合ツール
│   └── yaml-validator.md       # YAML検証ツール
├── guides/                     # 開発・運用ガイド
│   ├── development_guide.md    # 開発者ガイド
│   ├── testing_guide.md        # テスト実行ガイド
│   ├── deployment_guide.md     # デプロイメントガイド
│   └── troubleshooting.md      # トラブルシューティング
├── references/                 # 参考資料
│   ├── unix_philosophy.md      # UNIX哲学の参考資料
│   ├── coding_standards.md     # コーディング規約
│   └── glossary.md            # 用語集
└── templates/                  # テンプレート集
    ├── tool_readme_template.md # ツール用READMEテンプレート
    ├── test_template.py        # テストコードテンプレート
    └── tool_template.py        # ツール実装テンプレート
```

## ドキュメント管理原則

### 1. 実装前文書化
- コードを書く前に必ず仕様書を作成
- 設計判断はADRとして記録
- インターフェースは先に文書化

### 2. 常に最新状態を維持
- コード変更時は関連ドキュメントも同時更新
- レビュー時はドキュメントの整合性も確認
- CI/CDでドキュメントの鮮度チェックを実施

### 3. 読み手を意識した記述
- 新しい開発者が理解できる記述
- 具体的な例とコードサンプルを含める
- なぜそうするかの理由も記載

### 4. 構造化された情報
- 一貫したフォーマット
- 目次とクロスリファレンス
- 検索しやすいファイル名と構造

## ドキュメント作成・更新手順

### 新機能開発時
1. `specifications/` に機能仕様を記述
2. 設計判断があれば `adr/` にADRを作成
3. `tools/` に個別ツールドキュメントを作成
4. 実装完了後、ドキュメントの最終確認・更新

### バグ修正時
1. 必要に応じて仕様書の修正・明確化
2. トラブルシューティングガイドに追記
3. 既存ドキュメントとの整合性確認

### レビュー時確認項目
- [ ] 仕様書とコードの整合性
- [ ] ADRに記録された決定事項の遵守
- [ ] 新機能のドキュメント化
- [ ] 既存ドキュメントの更新必要性

## ドキュメント品質基準

### 必須要件
- 日本語で記述（技術用語は英語併記可）
- Markdownフォーマット
- 見出し構造の適切な使用
- コードブロックのシンタックスハイライト

### 推奨要件
- 図解やフローチャートの活用
- 実行可能なサンプルコード
- よくある質問（FAQ）セクション
- 関連ドキュメントへのリンク

## ツール
- [markdownlint](https://github.com/DavidAnson/markdownlint) でMarkdownの品質チェック
- [textlint](https://textlint.github.io/) で日本語文章の校正
- [mermaid](https://mermaid.js.org/) で図解作成

---

## 最新のアーキテクチャ決定

### ADR-0002: UNIX哲学に基づくテスト分離
- **目的**: 単一責任原則に基づくテストアーキテクチャ
- **成果**: スキーマ検証とtextlint品質チェックの完全分離
- **パフォーマンス**: 105秒→6秒（18倍高速化）

### ADR-0003: textlintパフォーマンス最適化  
- **手法**: HTTPサーバー型バッチ処理アーキテクチャ
- **配置**: `system/server/textlint_server.py`
- **効果**: プロセス起動オーバーヘッドの根本的解決

### ADR-0004: TextLint Engine API実装案の評価
- **結果**: 代替実装案を却下、現行実装を継続
- **理由**: API不安定性、現行実装の実用的性能（6秒）
- **教訓**: Proven Solutionの価値、実用性優先の原則

詳細は各ADRを参照してください。

---

## 📚 Sphinx Documentation

### 新しいドキュメントシステム

プロジェクトにSphinxベースの包括的なドキュメントシステムを追加しました:

- **場所**: `docs/` ディレクトリ（Sphinx形式）
- **自動生成**: Python コードからAPIドキュメントを自動生成
- **GitHub Pages**: 自動デプロイメント設定済み
- **テーマ**: Read the Docs テーマ使用

### 主要ファイル

- **[index.rst](./index.rst)** - メインドキュメントページ
- **[conf.py](./conf.py)** - Sphinx設定ファイル
- **[api/](./api/)** - 自動生成されるAPIリファレンス
- **[examples/](./examples/)** - 実践的な使用例とサンプルコード

### ビルド方法

```bash
# ドキュメント依存関係のインストール
pip install -e ".[docs]"

# ドキュメントのビルド
cd docs/
make html

# 便利なスクリプト
./scripts/build_docs.sh
```

### GitHub Pages 自動デプロイ

- **ワークフロー**: `.github/workflows/docs.yml`
- **自動更新**: main/master ブランチへのプッシュ時
- **URL**: プロジェクトのGitHub Pages URL

---

最終更新: 2025-08-17  
作成者: Development Team  
レビュー: パフォーマンス最適化・アーキテクチャ分離・Sphinxドキュメント完了