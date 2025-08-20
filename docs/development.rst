Development Guide
=================

This guide provides comprehensive information for developers working on the TDW System.

Development Philosophy
======================

TDW System は UNIX哲学に基づいて開発されており、以下の原則を厳格に守ります:

Core Principles
---------------

**Do One Thing Well (単一責任の原則)**
  各ツールは明確に定義された単一の目的を持つ

**No Fallback Policy (フォールバック禁止)**
  エラーは隠蔽せず、明示的に処理する

**Don't Reinvent the Wheel (車輪の再発明禁止)**  
  既存の優秀なツールを積極的に活用する

**Documentation First (ドキュメント第一主義)**
  実装前にドキュメントを整備する

Development Workflow
====================

Implementation Checklist
-------------------------

各機能実装時に確認する項目:

**1. Documentation Phase**
  - [ ] 仕様書の作成・更新
  - [ ] ADR記録（設計判断がある場合）
  - [ ] API仕様の定義

**2. Design Phase**  
  - [ ] スケルトン実装
  - [ ] インターフェース定義
  - [ ] テストケース作成（実装前）

**3. Implementation Phase**
  - [ ] 本実装
  - [ ] 型ヒントの完全性
  - [ ] エラーハンドリング
  - [ ] ログ出力

**4. Quality Assurance**
  - [ ] 品質チェック通過
  - [ ] テストカバレッジ80%以上
  - [ ] ドキュメント更新

**5. Integration**
  - [ ] コードレビュー
  - [ ] CI/CDパイプライン通過

Code Quality Standards
======================

Static Analysis Tools
---------------------

必須ツール設定 (``pyproject.toml``):

.. code-block:: toml

   [tool.mypy]
   python_version = "3.9"
   strict = true
   warn_return_any = true
   warn_unused_configs = true
   disallow_untyped_defs = true

   [tool.ruff]
   line-length = 120
   target-version = "py39"

   [tool.ruff.lint]
   select = ["E", "F", "I", "N", "W", "B", "C90", "D"]
   ignore = ["D203", "D213", "D415", "E501"]

   [tool.black]
   line-length = 120
   target-version = ['py39']

Quality Gates
-------------

品質チェックスクリプト:

.. code-block:: bash

   #!/bin/bash
   set -e  # エラーで即座に停止

   echo "1. Running type checks with mypy..."
   mypy system/ workspace/ --strict

   echo "2. Running linter with ruff..."
   ruff check system/ workspace/

   echo "3. Running formatter check..."
   black --check system/ workspace/

   echo "4. Running tests with coverage..."
   pytest --cov=system --cov=workspace --cov-fail-under=80

   echo "✅ All quality checks passed!"

Test Strategy
=============

Test Coverage Requirements
--------------------------

- **全体カバレッジ**: 80%以上
- **コアロジック**: 90%以上
- **エラーハンドリング**: 100%

Test Pyramid Structure
----------------------

.. code-block:: text

           /\
          /  \  E2Eテスト (10%)
         /    \   - 実際のファイルI/O
        /      \   - CLIコマンド実行
       /--------\
      /          \  統合テスト (30%)
     /            \   - ツール間連携
    /              \   - APIモック使用
   /________________\
  /                  \ 単体テスト (60%)
                        - 純粋関数
                        - クラスメソッド
                        - エラーケース

Test Naming Convention
----------------------

.. code-block:: python

   def test_[対象]_[条件]_[期待結果]():
       """
       例：
       test_schema_validator_valid_data_returns_success()
       test_textlint_wrapper_invalid_text_raises_error()
       test_test_data_loader_missing_file_raises_file_not_found()
       """

Example Test Implementation
---------------------------

.. code-block:: python

   import pytest
   from pathlib import Path
   from workspace.library.helpers.pytest.validators import SchemaValidator

   class TestSchemaValidator:
       """SchemaValidator comprehensive test suite"""

       @pytest.fixture
       def valid_schema_path(self, tmp_path: Path) -> Path:
           """Create a temporary valid schema file"""
           schema_content = {
               "schema_name": "TestSchema",
               "version": "1.0",
               "required_fields": {
                   "basic_info": {
                       "name": {"type": "string", "min_length": 1}
                   }
               }
           }
           schema_file = tmp_path / "test_schema.yaml"
           with open(schema_file, 'w') as f:
               yaml.dump(schema_content, f)
           return schema_file

       def test_validator_initialization_valid_schema_succeeds(
           self, valid_schema_path: Path
       ) -> None:
           """Test successful validator initialization with valid schema"""
           validator = SchemaValidator(valid_schema_path)
           
           assert validator.schema_path == valid_schema_path
           assert validator.schema is not None
           assert validator.schema["schema_name"] == "TestSchema"

       def test_validator_initialization_missing_file_raises_file_not_found(
           self
       ) -> None:
           """Test validator initialization with missing schema file"""
           nonexistent_path = Path("/nonexistent/schema.yaml")
           
           with pytest.raises(FileNotFoundError) as exc_info:
               SchemaValidator(nonexistent_path)
           
           assert "Schema file not found" in str(exc_info.value)

Error Handling Guidelines
=========================

Error Classification
--------------------

.. code-block:: python

   # Error hierarchy implementation
   class ToolError(Exception):
       """Base tool exception"""
       exit_code = 1

   class InputError(ToolError):
       """Input data related errors"""
       exit_code = 2

   class ProcessingError(ToolError):
       """Processing errors"""
       exit_code = 3

   class ConfigurationError(ToolError):
       """Configuration errors"""
       exit_code = 4

No Fallback Implementation
--------------------------

.. code-block:: python

   # ❌ 悪い例：エラーを隠蔽するフォールバック
   def process_data(data):
       try:
           return advanced_processing(data)
       except:
           return simple_processing(data)  # 静かに機能劣化

   # ✅ 良い例：明示的なエラー処理
   def process_data(data):
       try:
           return advanced_processing(data)
       except ProcessingError as e:
           raise ToolError(f"Processing failed: {e}")  # 失敗を明確に伝達

Logging Strategy
================

Structured Logging Configuration
--------------------------------

.. code-block:: python

   import logging
   import structlog
   from pathlib import Path

   # Basic logging setup
   logging.basicConfig(
       level=logging.INFO,
       format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
       handlers=[
           logging.FileHandler(Path.home() / '.tdw' / 'tdw.log'),
           logging.StreamHandler()  # --verboseの時のみ
       ]
   )

   # Structured logging for better analysis
   structlog.configure(
       processors=[
           structlog.stdlib.filter_by_level,
           structlog.stdlib.add_logger_name,
           structlog.stdlib.add_log_level,
           structlog.processors.TimeStamper(fmt="iso"),
           structlog.processors.JSONRenderer()
       ],
       context_class=dict,
       logger_factory=structlog.stdlib.LoggerFactory(),
   )

Performance Optimization
========================

HTTP Server Optimization
-------------------------

**Connection Management**
  .. code-block:: python

     # Reuse HTTP connections for better performance
     session = requests.Session()
     session.headers.update({'Content-Type': 'application/json'})
     
     # Use session for all requests
     response = session.post('http://127.0.0.1:8080/lint', 
                           json={'text': text})

**Batch Processing**
  .. code-block:: python

     # Process multiple texts in single request
     text_fields = {
         'field1': 'text1',
         'field2': 'text2',
         'field3': 'text3'
     }
     
     # Single HTTP request for multiple texts
     results = textlint.check_batch(text_fields)

**Resource Management**
  .. code-block:: python

     import atexit
     
     class ResourceManager:
         def __init__(self):
             self.server = None
             atexit.register(self.cleanup)
         
         def cleanup(self):
             if self.server:
                 self.server.stop()

Memory Optimization
-------------------

**Lazy Loading**
  .. code-block:: python

     class SchemaValidator:
         def __init__(self, schema_path: Path):
             self.schema_path = schema_path
             self._schema = None  # Lazy loading
             self._model = None
         
         @property
         def schema(self):
             if self._schema is None:
                 self._schema = self._load_schema()
             return self._schema

**Generator Usage**
  .. code-block:: python

     def process_large_dataset(file_path: Path):
         """Process large datasets using generators"""
         with open(file_path, 'r') as f:
             for line in f:  # Generator - memory efficient
                 yield process_line(line)

CI/CD Integration
=================

GitHub Actions Workflow
-----------------------

.. code-block:: yaml

   name: Quality Assurance

   on:
     push:
       branches: [ main, develop ]
     pull_request:
       branches: [ main ]

   jobs:
     quality-check:
       runs-on: ubuntu-latest
       
       steps:
       - uses: actions/checkout@v3
       
       - name: Set up Python
         uses: actions/setup-python@v4
         with:
           python-version: '3.9'
           
       - name: Install dependencies
         run: |
           python -m pip install --upgrade pip
           pip install -r requirements.txt
           
       - name: Run type checking
         run: mypy system/ workspace/ --strict
         
       - name: Run linter
         run: ruff check system/ workspace/
         
       - name: Run formatter check
         run: black --check system/ workspace/
         
       - name: Run tests with coverage
         run: |
           pytest --cov=system --cov=workspace \
                  --cov-report=xml --cov-report=term \
                  --cov-fail-under=80
                  
       - name: Upload coverage to Codecov
         uses: codecov/codecov-action@v3
         with:
           file: ./coverage.xml

Local Development Setup
=======================

Environment Setup
-----------------

.. code-block:: bash

   # Clone repository
   git clone <repository-url>
   cd TDW

   # Create virtual environment
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate

   # Install dependencies
   pip install -r requirements.txt
   pip install -r requirements-dev.txt

   # Install pre-commit hooks
   pre-commit install

Development Scripts
-------------------

**Quality Check Script** (``scripts/quality_check.sh``):
  .. code-block:: bash

     #!/bin/bash
     ./scripts/quality_check.sh

**Test Runner** (``scripts/run_tests.sh``):
  .. code-block:: bash

     #!/bin/bash
     pytest --cov=system --cov=workspace --cov-report=html

**Documentation Build** (``scripts/build_docs.sh``):
  .. code-block:: bash

     #!/bin/bash
     cd docs/
     make html
     open _build/html/index.html

Commit Message Convention
=========================

Format
------

.. code-block:: text

   <type>(<scope>): <subject>

   <body>

   <footer>

Types:
  - ``feat``: 新機能
  - ``fix``: バグ修正  
  - ``docs``: ドキュメントのみ
  - ``style``: フォーマット変更
  - ``refactor``: リファクタリング
  - ``test``: テスト追加・修正
  - ``chore``: ビルドプロセス等

Example:
  .. code-block:: text

     feat(validator): implement dynamic Pydantic model generation

     - Add YAML schema to Pydantic model conversion
     - Implement field constraint validation
     - Add comprehensive error handling with structured messages

     Closes #123
     
Continuous Improvement
======================

Metrics Collection
-----------------

.. code-block:: python

   from dataclasses import dataclass
   from datetime import datetime
   from typing import Optional

   @dataclass
   class PerformanceMetrics:
       tool_name: str
       execution_time: float
       memory_usage: int
       input_size: int
       timestamp: datetime
       error_count: int = 0
       
       def to_json(self) -> dict:
           return {
               "tool_name": self.tool_name,
               "execution_time": self.execution_time,
               "memory_usage": self.memory_usage,
               "input_size": self.input_size,
               "timestamp": self.timestamp.isoformat(),
               "error_count": self.error_count
           }

Review Process
--------------

Weekly reviews should include:
  - テストカバレッジの推移
  - 静的解析の警告数
  - パフォーマンスメトリクス
  - ドキュメントの更新状況
  - セキュリティ脆弱性チェック

Prohibited Practices
====================

**Absolute Prohibitions:**

1. **車輪の再発明** - 既存の優秀なツール活用を最優先
2. **フォールバック** - エラーは明示的に処理、隠蔽禁止
3. **ドキュメントなし実装** - 先ドキュメント、後実装
4. **テストなしマージ** - カバレッジ80%未満は不可
5. **型ヒントなしコード** - mypy strict mode必須
6. **単一責任違反** - 一ツール一仕事の原則厳守
7. **暗黙的依存** - 全依存関係を明示的に宣言
8. **既存ツールより劣る自作** - 高品質な既存実装を尊重