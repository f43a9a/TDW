System Architecture
===================

TDW System の全体アーキテクチャと各コンポーネントの詳細設計について説明します。

Overall Architecture
====================

.. code-block:: text

   TDW System Architecture
   
   ┌─────────────────────────────────────────────────────────┐
   │                    User Interface                       │
   │  CLI Tools, Web Interface, IDE Integrations           │
   └─────────────────┬───────────────────────────────────────┘
                     │
   ┌─────────────────▼───────────────────────────────────────┐
   │                Core System Layer                        │
   │  ┌─────────────┐  ┌──────────────┐  ┌────────────────┐ │
   │  │ Validators  │  │ TextLint     │  │ Analyzers      │ │
   │  │ (Schema)    │  │ Server       │  │ (Importance)   │ │
   │  └─────────────┘  └──────────────┘  └────────────────┘ │
   └─────────────────┬───────────────────────────────────────┘
                     │
   ┌─────────────────▼───────────────────────────────────────┐
   │                Data Layer                               │
   │  ┌─────────────┐  ┌──────────────┐  ┌────────────────┐ │
   │  │ YAML        │  │ Test Data    │  │ Configuration  │ │
   │  │ Schemas     │  │ Files        │  │ Files          │ │
   │  └─────────────┘  └──────────────┘  └────────────────┘ │
   └─────────────────────────────────────────────────────────┘

Core Components
===============

System Server Layer
-------------------

**TextLint Server** (``system/server/textlint_server.py``)
  HTTP ベースの高性能 textlint 実行エンジン

  主な機能:
    - 永続化されたtextlintプロセス管理
    - RESTful API提供 (``/lint``, ``/health``)
    - バッチ処理サポート
    - 18倍の性能向上を実現

  API エンドポイント:
    .. code-block:: python

       POST /lint
       {
         "text": "検証対象テキスト",
         "config_file": "textlint設定ファイルパス"
       }

       GET /health
       # サーバー状態確認

Workspace Library Layer
-----------------------

**Schema Validators** (``workspace/library/helpers/pytest/validators.py``)
  Pydantic ベースのスキーマ検証システム

  設計原則:
    - 車輪の再発明禁止 - Pydanticの検証機能を活用
    - エラーメッセージはPydanticが自動生成
    - 動的モデル生成による柔軟性

  使用例:
    .. code-block:: python

       validator = SchemaValidator(schema_path)
       result = validator.validate(yaml_data)
       
       if not result.is_valid:
           for error in result.errors:
               print(f"Validation error: {error}")

**TextLint Wrapper** (``workspace/library/helpers/pytest/plugins/textlint_wrapper.py``)
  HTTP サーバー経由のtextlint実行ラッパー

  主な特徴:
    - フォールバック禁止原則の実装
    - 構造化されたエラー結果
    - バッチ処理サポート
    - 自動サーバー管理

**Test Data Helpers** (``workspace/library/helpers/pytest/test_data.py``)
  テストデータファイル管理ヘルパー

  機能:
    - YAML ファイルの安全な読み込み
    - テストデータセットの管理
    - スキーマディレクトリとの連携

Data Flow Architecture
======================

Schema Validation Flow
----------------------

.. code-block:: text

   YAML Data Input
         │
         ▼
   ┌─────────────────┐
   │ Schema Loader   │ ── schema.yaml
   └─────────┬───────┘
             │
             ▼
   ┌─────────────────┐
   │ Pydantic Model  │ ── Dynamic model generation
   │ Generator       │
   └─────────┬───────┘
             │
             ▼
   ┌─────────────────┐
   │ Data Validation │ ── Automatic type conversion
   └─────────┬───────┘    & constraint checking
             │
             ▼
   ┌─────────────────┐
   │ Result Object   │ ── ValidationResult with
   └─────────────────┘    errors/warnings/data

TextLint Processing Flow
------------------------

.. code-block:: text

   Text Input
         │
         ▼
   ┌─────────────────┐
   │ TextLint        │ ── HTTP POST /lint
   │ Wrapper         │
   └─────────┬───────┘
             │
             ▼
   ┌─────────────────┐
   │ HTTP Server     │ ── Persistent textlint process
   │ (Port 8080)     │
   └─────────┬───────┘
             │
             ▼
   ┌─────────────────┐
   │ TextLint        │ ── Rule-based text analysis
   │ Engine          │
   └─────────┬───────┘
             │
             ▼
   ┌─────────────────┐
   │ Structured      │ ── TextlintResult with
   │ Results         │    errors/warnings/metadata
   └─────────────────┘

Error Handling Architecture
============================

Error Classification
--------------------

.. code-block:: python

   class ToolError(Exception):
       """ツール基底例外クラス"""
       exit_code = 1

   class InputError(ToolError):
       """入力データに関するエラー"""
       exit_code = 2

   class ProcessingError(ToolError):
       """処理中のエラー"""
       exit_code = 3

   class ConfigurationError(ToolError):
       """設定に関するエラー"""
       exit_code = 4

No Fallback Principle
---------------------

フォールバック禁止原則の実装例:

.. code-block:: python

   # ❌ 悪い例：エラーを隠蔽するフォールバック
   def analyze_text(text):
       try:
           return advanced_analysis(text)
       except:
           return simple_analysis(text)  # 静かに機能劣化

   # ✅ 良い例：明示的なエラー処理
   def analyze_text(text):
       try:
           return advanced_analysis(text)
       except AnalysisError as e:
           raise ToolError(f"Analysis failed: {e}")  # 失敗を明確に伝達

Performance Considerations
==========================

HTTP Server Optimization
-------------------------

**Connection Pooling**
  リクエスト間でのコネクション再利用

**Process Persistence**
  textlintプロセスの永続化によるオーバーヘッド削減

**Batch Processing**
  複数テキストの並列処理サポート

**Memory Management**
  適切なリソース管理とクリーンアップ

Scalability Design
------------------

**Horizontal Scaling**
  複数HTTPサーバーインスタンスによる負荷分散

**Vertical Scaling**
  CPUコア数に応じた並列処理数調整

**Resource Monitoring**
  メモリ使用量とレスポンス時間の監視

Security Considerations
=======================

Input Validation
-----------------

- 全ての外部入力に対する厳格な検証
- Pydantic による型安全な処理
- ファイルパスのサニタイゼーション

Process Isolation
-----------------

- textlint プロセスの適切な分離
- リソース制限の実装
- タイムアウト処理

Configuration Security
----------------------

- 設定ファイルのアクセス制御
- 機密情報の環境変数管理
- ログ出力における機密情報の除外