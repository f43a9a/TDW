Overview Schema
===============

作品の基本コンセプトと全体設計を定義するスキーマです。

Purpose
=======

overview_schema.yaml は小説創作プロセスの第1段階で使用され、以下を定義します:

- 作品の基本的なアイデンティティ
- ジャンルと対象読者の明確化  
- 中心テーマとメッセージ
- 全体的な執筆アプローチ

Schema Structure
================

Basic Information
-----------------

.. code-block:: yaml

   work_identity:
     title: "作品タイトル"
     genre: "主要ジャンル"
     target_audience: "想定読者層"
     work_length: "作品規模"

Concept Definition
------------------

.. code-block:: yaml

   core_concept:
     central_idea: "中心的アイデア・コンセプト"
     unique_elements: 
       - "独自要素1"
       - "独自要素2"
     value_proposition: "作品が提供する価値"

Theme Integration
-----------------

.. code-block:: yaml

   theme_structure:
     primary_theme: "主要テーマ"
     secondary_themes:
       - "副次テーマ1" 
       - "副次テーマ2"
     message: "作品が伝えるメッセージ"

Writing Approach
----------------

.. code-block:: yaml

   writing_approach:
     narrative_style: "語りのスタイル"
     tone: "作品の調子・雰囲気"
     technical_approach: "技術的アプローチ"

Validation Rules
================

**Required Fields**
  すべての基本情報は必須項目です。

**Length Constraints**
  - タイトル: 1-50文字
  - 中心的アイデア: 50-500文字
  - メッセージ: 100-1000文字

**Consistency Checks**
  - ジャンルと対象読者の整合性
  - テーマとメッセージの一貫性
  - 技術的アプローチの実現可能性

Usage Guidelines
================

**設計順序**
1. 基本アイデンティティの確立
2. ユニークな要素の特定
3. テーマ・メッセージの明確化
4. 執筆アプローチの決定

**よくある注意点**
- 過度に複雑なテーマ設定
- 対象読者の曖昧さ
- ジャンル特性の理解不足

**品質確認ポイント**
- コンセプトの明確性
- 実現可能性の評価
- 市場性の考慮

Example Usage
=============

.. code-block:: yaml

   work_identity:
     title: "血液の音色"
     genre: "心理ホラー・芸術小説"
     target_audience: "文学的読者層"
     work_length: "中編（50,000-80,000文字）"

   core_concept:
     central_idea: "美の追求が人間性を侵食する恐怖を描く"
     unique_elements:
       - "血液音という独特の美的体験"
       - "音響技師という特殊な職業設定"
     value_proposition: "芸術と狂気の境界線を探求する知的体験"

   theme_structure:
     primary_theme: "美と狂気の関係性"
     secondary_themes:
       - "人間性vs芸術性の対立"
       - "愛と執着の違い"
     message: "真の美は人間性を犠牲にしてまで追求すべきものではない"