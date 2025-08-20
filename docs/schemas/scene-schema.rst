Scene Schema  
============

個別シーンの詳細構造を定義する7要素フレームワークスキーマです。

Purpose
=======

scene_schema.yaml は小説創作プロセスの第4段階で使用され、以下を定義します:

- シーンの基本アイデンティティと目的
- 7つの構造要素による詳細設計
- 環境・感情・技法の統合
- 他シーンとの連続性

7-Element Framework
===================

TDWシステム独自の7要素フレームワーク:

1. **Scene Identity**: シーンの基本情報
2. **Structural Elements**: 構造的要素  
3. **Character Dynamics**: キャラクター力学
4. **Environmental Details**: 環境描写
5. **Narrative Techniques**: 語り技法
6. **Emotional Arc**: 感情の推移
7. **Technical Specifications**: 技術仕様

Schema Structure
================

Scene Identity
--------------

.. code-block:: yaml

   scene_identity:
     scene_name: "シーン名称"
     scene_number: 1
     primary_purpose: "このシーンの主要目的"
     story_function: "物語全体における役割"

Structural Elements  
-------------------

.. code-block:: yaml

   structural_elements:
     opening_situation: "シーン開始時の状況"
     central_conflict: "このシーンの中心的対立"
     turning_point: "転換点・変化の瞬間"
     resolution: "シーン内での解決・変化"

Character Dynamics
------------------

.. code-block:: yaml

   character_dynamics:
     present_characters:
       - name: "キャラクター名"
         role: "このシーンでの役割"
         objective: "シーン内での目標"
     relationship_changes:
       - "関係性の変化1"
       - "関係性の変化2"

Environmental Details
---------------------

.. code-block:: yaml

   environmental_details:
     setting:
       location: "場所・空間"
       time: "時間設定"
       atmosphere: "雰囲気・空気感"
     sensory_elements:
       visual: "視覚的要素"
       auditory: "聴覚的要素"
       other_senses: "その他の感覚要素"

Narrative Techniques
--------------------

.. code-block:: yaml

   narrative_techniques:
     point_of_view: "視点・語り手"
     narrative_voice: "語りの声・調子"
     pacing: "ペース・リズム"
     literary_devices:
       - "使用する文学技法1"
       - "使用する文学技法2"

Emotional Arc
-------------

.. code-block:: yaml

   emotional_arc:
     initial_emotion: "開始時の感情状態"
     emotional_journey:
       - stage: "段階1"
         emotion: "感情"
         trigger: "きっかけ"
     final_emotion: "終了時の感情状態"
     reader_experience: "読者に与える感情体験"

Technical Specifications
------------------------

.. code-block:: yaml

   technical_specifications:
     estimated_length: "推定文字数"
     difficulty_level: "執筆難易度"
     required_research: "必要な調査・リサーチ"
     potential_challenges: "想定される執筆上の課題"

Integration Points
==================

**前後のシーンとの連続性**
- 情報の引き継ぎ
- 感情状態の変化  
- 時間・場所の移行

**全体構造との整合性**
- プロット進行への寄与
- テーマ表現への貢献
- キャラクター成長への影響

Validation Guidelines
=====================

**必須要素チェック**
- 7要素すべての記述
- シーンの明確な目的
- 他シーンとの関連性

**品質確認項目**
- 感情アークの自然さ
- 環境描写の適切性
- 技法選択の妥当性

**一貫性検証**
- キャラクター行動の動機
- 設定の論理的整合性
- 時系列の正確性

Usage Best Practices
====================

**設計順序**
1. シーンの基本目的の明確化
2. 構造要素の骨格設計
3. キャラクター動機の確認
4. 環境・技法の詳細化

**効果的活用法**
- 複数シーンの並列設計
- 感情アークの可視化
- 技術的課題の事前把握

**よくある失敗**
- 目的の不明確さ
- 環境描写の不足
- 感情変化の急激さ

Example Usage
=============

.. code-block:: yaml

   scene_identity:
     scene_name: "血液音の初回発見"
     scene_number: 3
     primary_purpose: "主人公が血液音の美しさに初めて触れる"
     story_function: "物語の転換点、狂気への入り口"

   emotional_arc:
     initial_emotion: "技術的興味・好奇心"
     emotional_journey:
       - stage: "発見"
         emotion: "驚き・困惑"
         trigger: "予期せぬ音の美しさ"
       - stage: "理解"
         emotion: "陶酔・恍惚"
         trigger: "音の複雑な構造の把握"
       - stage: "執着"
         emotion: "強い欲求・渇望"
         trigger: "より深い探求への衝動"
     final_emotion: "美的執着の始まり"
     reader_experience: "美しさと不気味さが混在する複雑な感情"