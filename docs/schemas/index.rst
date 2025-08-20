Schema System
=============

TDWシステムで使用されるYAMLスキーマの詳細仕様です。

.. toctree::
   :maxdepth: 2

   overview-schema
   character-schema  
   plot-schema
   scene-schema
   style-schema

Schema Overview
===============

TDWシステムでは、小説創作の各段階に対応した5つの主要スキーマを定義しています。

Core Schemas
------------

1. **overview_schema.yaml**
   - 作品の基本コンセプトと設計方針
   - ジャンル、対象読者、テーマの定義
   - 全体構想の骨格設計

2. **character_schema.yaml** 
   - キャラクターの詳細設定
   - 心理的特性、成長アーク、関係性
   - MBTI理論に基づく性格分析

3. **plot_schema.yaml**
   - 物語の展開と構造設計
   - 対立、伏線、感情カーブの設計
   - キャラクター成長との統合

4. **scene_schema.yaml**
   - 個別シーンの詳細設計
   - 7要素フレームワーク
   - 環境、感情、技法の統合

5. **author_profile_schema.yaml**
   - MBTI基盤の架空作家ペルソナ
   - 文体、表現傾向、創作哲学
   - 人間中心の文章スタイル定義

Schema Design Principles
=========================

**階層化設計**
  大きな概念から詳細な要素への段階的詳細化。

**相互依存関係**
  各スキーマが他のスキーマと論理的に連携。

**品質保証統合**
  Pydanticによる型検証とtextlintによる内容検証。

**実用性重視**
  理論的完璧性より実際の創作における使いやすさを優先。

Validation Process
==================

**構造検証**
  .. code-block:: bash

     pytest workspace/library/tests/schema_validation.py -v

**内容検証**  
  .. code-block:: bash

     textlint artifacts/*.md --config .textlintrc.yml

**統合検証**
  両方の検証をパスした場合のみ次段階に進行。

Schema Evolution
================

**バージョン管理**
  各スキーマは semantic versioning で管理。

**後方互換性**
  既存データを破壊しない形でスキーマを拡張。

**実用フィードバック**
  実際の使用経験に基づくスキーマの改良。