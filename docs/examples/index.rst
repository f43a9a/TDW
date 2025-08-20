Examples and Tutorials
======================

This section provides practical examples and tutorials for using the TDW System.

.. toctree::
   :maxdepth: 2

   basic_usage
   schema_validation
   textlint_integration
   performance_optimization


Basic Usage Examples
====================

Schema Validation Example
--------------------------

Example of validating YAML data against a schema:

.. code-block:: python

   from pathlib import Path
   from workspace.library.helpers.pytest.validators import SchemaValidator

   # Load schema and validate data
   schema_path = Path("schema/character.yaml")
   validator = SchemaValidator(schema_path)

   # Sample data to validate
   character_data = {
       "basic_info": {
           "name": "田中太郎",
           "age": 25
       },
       "profile": {
           "occupation": "エンジニア",
           "skills": ["Python", "JavaScript", "Docker"]
       }
   }

   # Perform validation
   result = validator.validate(character_data)
   
   if result.is_valid:
       print("✅ Validation successful!")
       print(f"Validated data: {result.data}")
   else:
       print("❌ Validation failed:")
       for error in result.errors:
           print(f"  - {error}")

TextLint Integration Example
----------------------------

Example of using the TextLint wrapper for text quality checking:

.. code-block:: python

   from workspace.library.helpers.pytest.plugins.textlint_wrapper import (
       TextlintWrapper, create_textlint_wrapper
   )

   # Initialize TextLint wrapper
   textlint = create_textlint_wrapper()

   # Text to check
   sample_text = """
   これは文章の品質をチェックするためのサンプルテキストです。
   文章の構造や表現の適切性を検証します。
   """

   # Perform text checking
   result = textlint.check(sample_text)

   print(f"Errors found: {result.error_count}")
   print(f"Warnings found: {result.warning_count}")
   print(f"Text is clean: {result.is_clean}")

   # Display detailed results
   if result.errors:
       print("\n🚨 Errors:")
       for error in result.errors:
           print(f"  Line {error.line}: {error.message} ({error.rule_id})")

   if result.warnings:
       print("\n⚠️  Warnings:")
       for warning in result.warnings:
           print(f"  Line {warning.line}: {warning.message} ({warning.rule_id})")

Batch Processing Example
------------------------

Example of processing multiple text fields simultaneously:

.. code-block:: python

   # Multiple text fields for batch processing
   text_fields = {
       "title": "記事のタイトル",
       "introduction": "これは記事の導入部分です。",
       "main_content": "本文の内容をここに記述します。詳細な説明が含まれています。",
       "conclusion": "まとめの部分です。"
   }

   # Batch processing
   batch_results = textlint.check_batch(text_fields)

   # Process results for each field
   for field_name, result in batch_results.items():
       print(f"\n📄 Field: {field_name}")
       print(f"   Errors: {result.error_count}")
       print(f"   Warnings: {result.warning_count}")
       print(f"   Status: {'✅ Clean' if result.is_clean else '❌ Issues found'}")

Test Data Management Example
----------------------------

Example of managing test data files:

.. code-block:: python

   from pathlib import Path
   from workspace.library.helpers.pytest.test_data import (
       load_test_data, 
       load_test_data_set,
       find_test_data_dir
   )

   # Load single test data file
   test_file = Path("test_data/valid/character_sample.yaml")
   character_data = load_test_data(test_file)
   print(f"Loaded character: {character_data['basic_info']['name']}")

   # Load multiple test data files
   test_dir = Path("test_data/valid")
   test_data_set = load_test_data_set(test_dir)
   
   print(f"Found {len(test_data_set)} test files:")
   for file_key, data in test_data_set.items():
       print(f"  - {file_key}: {list(data.keys())}")

   # Find test data directory
   schema_dir = Path("schema/novels")
   valid_data_dir = find_test_data_dir(schema_dir, "valid")
   invalid_data_dir = find_test_data_dir(schema_dir, "invalid")
   
   print(f"Valid test data: {valid_data_dir}")
   print(f"Invalid test data: {invalid_data_dir}")

Advanced Integration Example
============================

Complete Workflow Example
--------------------------

Example showing the complete TDW workflow:

.. code-block:: python

   import asyncio
   from pathlib import Path
   from typing import Dict, Any

   async def complete_document_validation(
       schema_path: Path,
       document_data: Dict[str, Any],
       text_fields: Dict[str, str]
   ) -> Dict[str, Any]:
       """Complete document validation workflow"""
       
       results = {
           "schema_validation": None,
           "text_quality": None,
           "overall_status": "pending"
       }
       
       try:
           # Step 1: Schema validation
           validator = SchemaValidator(schema_path)
           schema_result = validator.validate(document_data)
           results["schema_validation"] = {
               "is_valid": schema_result.is_valid,
               "errors": schema_result.errors,
               "warnings": schema_result.warnings
           }
           
           # Step 2: Text quality checking (if schema is valid)
           if schema_result.is_valid:
               textlint = create_textlint_wrapper()
               text_results = textlint.check_batch(text_fields)
               
               total_errors = sum(r.error_count for r in text_results.values())
               total_warnings = sum(r.warning_count for r in text_results.values())
               
               results["text_quality"] = {
                   "total_errors": total_errors,
                   "total_warnings": total_warnings,
                   "field_results": {
                       field: {
                           "errors": result.error_count,
                           "warnings": result.warning_count,
                           "is_clean": result.is_clean
                       }
                       for field, result in text_results.items()
                   }
               }
               
               # Determine overall status
               if total_errors == 0 and len(schema_result.errors) == 0:
                   results["overall_status"] = "passed"
               elif total_errors > 0 or len(schema_result.errors) > 0:
                   results["overall_status"] = "failed"
               else:
                   results["overall_status"] = "warnings_only"
           else:
               results["overall_status"] = "schema_invalid"
               
       except Exception as e:
           results["overall_status"] = "error"
           results["error"] = str(e)
       
       return results

   # Usage example
   async def main():
       schema_path = Path("schema/article.yaml")
       
       document_data = {
           "metadata": {
               "title": "技術記事のサンプル",
               "author": "山田太郎",
               "category": "programming"
           },
           "content": {
               "sections": ["introduction", "main", "conclusion"],
               "word_count": 1500
           }
       }
       
       text_fields = {
           "title": "技術記事のサンプル",
           "introduction": "この記事では、TDWシステムの使用方法について説明します。",
           "main_content": "詳細な実装方法と具体例を示します。",
           "conclusion": "TDWシステムを活用することで、高品質な文書作成が可能になります。"
       }
       
       results = await complete_document_validation(
           schema_path, document_data, text_fields
       )
       
       print(f"Overall Status: {results['overall_status']}")
       print(f"Schema Valid: {results['schema_validation']['is_valid']}")
       print(f"Text Errors: {results['text_quality']['total_errors']}")
       print(f"Text Warnings: {results['text_quality']['total_warnings']}")

   # Run the example
   if __name__ == "__main__":
       asyncio.run(main())

Error Handling Examples
=======================

Proper Error Handling
----------------------

Example of implementing proper error handling according to TDW principles:

.. code-block:: python

   from workspace.library.helpers.pytest.validators import (
       SchemaValidator, 
       ValidationError
   )

   def safe_document_validation(schema_path: Path, data: Dict[str, Any]) -> Dict[str, Any]:
       """Safe document validation with proper error handling"""
       
       try:
           # Attempt schema validation
           validator = SchemaValidator(schema_path)
           result = validator.validate(data)
           
           return {
               "status": "success",
               "is_valid": result.is_valid,
               "errors": result.errors,
               "warnings": result.warnings,
               "data": result.data
           }
           
       except FileNotFoundError as e:
           # Schema file not found
           return {
               "status": "error",
               "error_type": "schema_not_found",
               "message": f"Schema file not found: {e}",
               "is_valid": False
           }
           
       except ValidationError as e:
           # Validation configuration error
           return {
               "status": "error", 
               "error_type": "validation_config_error",
               "message": f"Validation configuration error: {e}",
               "is_valid": False
           }
           
       except Exception as e:
           # Unexpected error - follow "no fallback" principle
           return {
               "status": "error",
               "error_type": "unexpected_error", 
               "message": f"Unexpected error occurred: {e}",
               "is_valid": False
           }

Performance Optimization Examples
=================================

HTTP Server Performance
-----------------------

Example of optimizing TextLint server performance:

.. code-block:: python

   import time
   from typing import List, Dict
   from concurrent.futures import ThreadPoolExecutor

   def benchmark_textlint_performance():
       """Benchmark TextLint performance: Direct vs HTTP Server"""
       
       sample_texts = [
           "これはテストテキストです。" * 10,
           "文章の品質をチェックします。" * 15,
           "パフォーマンステストを実行中です。" * 20
       ] * 10  # 30 texts total
       
       # HTTP Server approach (recommended)
       textlint = create_textlint_wrapper()
       
       start_time = time.time()
       
       # Process texts using HTTP server
       for text in sample_texts:
           result = textlint.check(text)
           
       http_server_time = time.time() - start_time
       
       print(f"HTTP Server approach: {http_server_time:.2f} seconds")
       print(f"Texts processed: {len(sample_texts)}")
       print(f"Average time per text: {http_server_time/len(sample_texts):.3f} seconds")
       
       return http_server_time

   def parallel_batch_processing():
       """Example of parallel batch processing for improved performance"""
       
       # Large set of text fields to process
       text_fields = {
           f"section_{i}": f"これはセクション{i}のテキストです。品質チェックが必要です。"
           for i in range(100)
       }
       
       textlint = create_textlint_wrapper()
       
       # Split into batches for parallel processing
       batch_size = 20
       batches = []
       field_items = list(text_fields.items())
       
       for i in range(0, len(field_items), batch_size):
           batch = dict(field_items[i:i + batch_size])
           batches.append(batch)
       
       start_time = time.time()
       
       # Process batches in parallel
       with ThreadPoolExecutor(max_workers=4) as executor:
           futures = [
               executor.submit(textlint.check_batch, batch)
               for batch in batches
           ]
           
           # Collect results
           all_results = {}
           for future in futures:
               batch_results = future.result()
               all_results.update(batch_results)
       
       parallel_time = time.time() - start_time
       
       print(f"Parallel batch processing: {parallel_time:.2f} seconds")
       print(f"Total fields processed: {len(text_fields)}")
       print(f"Batches: {len(batches)}")
       print(f"Average time per field: {parallel_time/len(text_fields):.3f} seconds")
       
       return all_results

   # Run performance examples
   if __name__ == "__main__":
       print("=== TDW Performance Examples ===\n")
       
       print("1. HTTP Server Performance:")
       benchmark_textlint_performance()
       
       print("\n2. Parallel Batch Processing:")
       results = parallel_batch_processing()
       
       # Summary statistics
       total_errors = sum(r.error_count for r in results.values())
       total_warnings = sum(r.warning_count for r in results.values())
       clean_fields = sum(1 for r in results.values() if r.is_clean)
       
       print(f"\nResults Summary:")
       print(f"  Total errors: {total_errors}")
       print(f"  Total warnings: {total_warnings}")
       print(f"  Clean fields: {clean_fields}/{len(results)}")