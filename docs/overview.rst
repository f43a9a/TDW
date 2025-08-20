TDW Storytelling System Overview
==================================

TDW (Test-Driven Writing) System は、体系的な小説創作支援システムです。
Christopher Bookerの「Seven Basic Plots」理論を基盤とし、構造化されたストーリーテリング手法を提供します。

System Architecture
====================

Core Philosophy
---------------

**ツールキット志向**
  TDWはシステムではなく**ツールキット**です:

  - **有機的成長**: 実際の需要に基づいて機能を追加
  - **需要駆動開発**: 具体的な利用ケースが発生してから機能実装
  - **実用性第一**: 「早く動くものを作る」より「正しく動き続けるものを作る」

**5段階創作フロー**
  .. code-block:: yaml

     Overview → Character → Plot → Scene → Style
     概要設計  → 人物造形 → 筋書  → 場面  → 文体

**品質保証統合**
  - **構造検証**: pytest による YAML スキーマ検証
  - **文章品質**: textlint による日本語品質チェック
  - **段階的確認**: 各フェーズで品質をパスするまで次に進まない

Story Pattern Knowledge Base
=============================

7つの基本プロット
-----------------

Christopher Bookerの理論に基づく基本プロット:

1. **Quest（探求）**: 目標への旅路と障害の克服
2. **Voyage and Return（冒険と帰還）**: 異世界体験と成長
3. **Rags to Riches（立身出世）**: 身分上昇と自己実現
4. **Comedy（喜劇）**: 混乱から調和への転換
5. **Tragedy（悲劇）**: 転落と破滅の物語
6. **Rebirth（再生）**: 死と再生のサイクル
7. **Monster（怪物）**: 脅威との対決と勝利

7つのメッセージパターン
-----------------------

各プロットに適用可能なメッセージの型:

1. **Moral（道徳的）**: 善悪の区別と教訓
2. **Paradoxical（逆説的）**: 矛盾と複雑性の受容
3. **Social（社会的）**: 社会問題と改革の必要性
4. **Educational（教育的）**: 学習と成長の重要性
5. **Philosophical（哲学的）**: 存在と意味の探求
6. **Emotional（感情的）**: 人間関係と感情の描写
7. **Existential（実存的）**: 人生の意味と選択の責任

49の物語パターン
---------------

7つのプロット × 7つのメッセージ = **49の組み合わせパターン**

各パターンには以下が定義されています:

- **5段階構造**: Opening → Development → Climax → Resolution → Denouement
- **キャラクター動機**: プロットとメッセージに基づく行動原理
- **対立の核心**: 物語を推進する根本的な葛藤
- **解決のアプローチ**: 問題解決の哲学的・実践的手法

Performance Optimization
=========================

HTTP Server Architecture
-------------------------

textlintの実行を従来のプロセス起動から HTTP サーバー経由に変更することで、
**18倍の性能向上** を実現しました。

従来のアプローチ:
  .. code-block:: python

     # 毎回新しいプロセスを起動（低速）
     subprocess.run(['textlint', '--format', 'json', 'file.md'])

新しいアプローチ:
  .. code-block:: python

     # HTTP経由で永続化されたtextlintプロセスを活用（高速）
     response = requests.post('http://127.0.0.1:8080/lint', 
                            json={'text': text})

パフォーマンス結果:
  - 従来: 約108秒 (プロセス起動オーバーヘッド)
  - 新方式: 約6秒 (HTTP通信のみ)
  - **改善率: 18倍高速化**

Quality Assurance
==================

Static Analysis Tools
----------------------

以下の静的解析ツールを統合し、コード品質を保証:

.. list-table:: Quality Tools
   :header-rows: 1

   * - Tool
     - Purpose
     - Coverage
   * - mypy
     - Type checking
     - Strict mode
   * - ruff
     - Linting & formatting
     - 120 char limit
   * - black
     - Code formatting
     - PEP 8 compliance
   * - pytest-cov
     - Test coverage
     - 80%+ requirement

Test Coverage Requirements
---------------------------

- **全体カバレッジ**: 80%以上
- **コアロジック**: 90%以上  
- **エラーハンドリング**: 100%

CI/CD Integration
=================

GitHub Actions による継続的品質保証:

.. code-block:: yaml

   # 品質チェック自動化
   - name: Run type checking
     run: mypy system/ workspace/ --strict
   
   - name: Run linter  
     run: ruff check system/ workspace/
     
   - name: Run tests with coverage
     run: pytest --cov=system --cov=workspace --cov-fail-under=80

Development Workflow
====================

実装チェックリスト:

1. **ドキュメント優先**
   - [ ] 仕様書の作成・更新
   - [ ] ADRの記録（設計判断がある場合）

2. **実装フェーズ**
   - [ ] スケルトン実装
   - [ ] インターフェース定義
   - [ ] テストケース作成（実装前）
   - [ ] 本実装

3. **品質保証**
   - [ ] 型ヒントの完全性
   - [ ] エラーハンドリング
   - [ ] ログ出力
   - [ ] 品質チェック通過

4. **統合・デプロイ**
   - [ ] ドキュメント更新
   - [ ] コードレビュー
   - [ ] CI/CD パイプライン通過