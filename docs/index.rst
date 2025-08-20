TDW Storytelling System Documentation
====================================

.. toctree::
   :maxdepth: 2
   :caption: Contents:

   overview
   storytelling/index
   schemas/index
   patterns/index
   workflow/index
   api/index
   development


Overview
========

TDW (Test-Driven Writing) System は、体系的な小説創作支援システムです。Christopher Bookerの「7つの基本プロット」理論に基づき、構造化されたストーリーテリング手法を提供します。

システムの特徴:

- **体系的創作手法**: 7つの基本プロット × 7つのメッセージパターン = 49の物語パターン
- **5段階創作フロー**: Overview → Character → Plot → Scene → Style の段階的制作
- **品質保証**: pytest（構造検証）+ textlint（文章品質）による二重チェック
- **知識ベース**: 57ファイルの包括的ストーリーパターン知識体系

Quick Start
===========

TDWシステムでの小説創作の基本フロー:

.. code-block:: bash

   # 1. instructions.yamlファイルの作成
   cp workspace/library/instructions/novel_creation_workflow.yaml my_novel.yaml

   # 2. 空欄補完による対話的設計
   python -m system.cli.workflow my_novel.yaml

   # 3. 品質検証の実行
   pytest workspace/library/tests/ -v
   textlint artifacts/*.md

   # 4. 成果物の確認
   ls artifacts/

