"""作品品質検査用スキーマ検証テスト

実際の作品ファイル（artifacts/）の品質検査を目的とする
システム単体テストは system/tests/unit/test_validators.py を参照

実行例:
python3 -m pytest workspace/library/tests/schema_validation.py \
    --target-file workspace/library/projects/001/test_overview.yaml \
    --schema workspace/library/schemas/novels/overview_schema.yaml
"""

import pytest
import yaml
from system.library.schemas.yaml.schema_validator import SchemaValidator


class TestSchemaValidation:
    """作品品質検査用スキーマ検証"""

    def test_target_file_validation(self, target_file, schema_file) -> None:
        """指定されたファイルのスキーマ検証"""
        
        validator = SchemaValidator(schema_file)
        
        # ファイルを読み込み
        with open(target_file, 'r', encoding='utf-8') as f:
            data = yaml.safe_load(f)
        
        result = validator.validate(data)
        assert result.is_valid, f"Validation failed for {target_file}: {result.errors}"