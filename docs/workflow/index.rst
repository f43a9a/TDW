Creative Workflow System
========================

TDWシステムの5段階創作ワークフローの詳細ガイドです。

.. toctree::
   :maxdepth: 2

   workflow-overview
   phase-details
   quality-assurance
   artifact-management

Workflow Overview
=================

TDWシステムは以下の5段階ワークフローで構成されています:

.. code-block:: yaml

   Phase 1: Overview   → 作品概要の設計
   Phase 2: Character  → 人物造形
   Phase 3: Plot       → 筋書きの構築  
   Phase 4: Scene      → 個別シーンの設計
   Phase 5: Style      → 文体・執筆スタイルの確立

Workflow Philosophy
===================

**段階的詳細化**
  大きな概念から細部への体系的アプローチ。

**依存関係管理**
  前段階の成果物を次段階の入力として活用。

**品質ゲート**
  各段階で品質基準をクリアしてから次に進行。

**対話的決定**
  空欄補完による柔軟な設計プロセス。

Implementation Details
======================

Instructions.yaml Structure
----------------------------

.. code-block:: yaml

   # 基本情報
   task_name: "小説創作ワークフロー"
   description: "5段階創作プロセス"
   
   # 段階定義
   phases:
     - name: "概要設計"
       schema: "overview_schema.yaml"
       dependencies: []
       
     - name: "キャラクター設計"  
       schema: "character_schema.yaml"
       dependencies: ["概要設計"]
       
     # ... 他の段階

Quality Assurance Integration
=============================

**構造検証**
  各段階でpytestによるスキーマ適合性チェック。

**内容検証**
  textlintによる日本語品質・読みやすさチェック。

**統合確認**
  全段階完了後の整合性検証。

Artifact Management
===================

**生成物管理**
  各段階で生成されるファイルの体系的管理。

**バージョン管理**
  Git統合による変更履歴の追跡。

**テンプレート活用**
  再利用可能なテンプレートシステム。

Workflow Execution
==================

**自動化レベル**
  - 手動実行: 完全な創作者コントロール
  - 半自動実行: 基本構造の自動生成＋手動調整
  - 参照実行: パターン知識の参照＋独自創作

**柔軟性確保**
  標準ワークフローの部分的省略・カスタマイズ対応。

**品質追跡**
  各段階の品質メトリクスの記録・分析。

Advanced Features
=================

**パターン推薦**
  作品特性に基づく最適パターンの推薦。

**品質予測**
  過去データに基づく品質予測。

**協調創作**
  複数創作者による協調ワークフロー。