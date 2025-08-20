"""pytest共通設定（軽量版）

カスタムコマンドライン引数と軽量フィクスチャを定義
重いインポートは各テストで遅延読み込み
"""

import pytest
from pathlib import Path

def pytest_addoption(parser):
    """pytest コマンドライン引数の追加"""
    parser.addoption(
        "--target-file", 
        action="store", 
        help="品質検査対象ファイルのパス"
    )
    parser.addoption(
        "--schema", 
        action="store", 
        help="使用するスキーマファイルのパス"
    )
    
    # パープレキシティ閾値
    parser.addoption(
        "--perplexity-full", 
        action="store", 
        type=float,
        help="全文パープレキシティ閾値 (必須)"
    )
    parser.addoption(
        "--perplexity-paragraph", 
        action="store", 
        type=float,
        help="段落パープレキシティ閾値 (必須)"
    )
    parser.addoption(
        "--perplexity-sentence", 
        action="store", 
        type=float,
        help="文パープレキシティ閾値 (必須)"
    )
    
    # 重要度閾値
    parser.addoption(
        "--importance-full", 
        action="store", 
        type=float,
        help="全文重要度閾値 (必須)"
    )
    parser.addoption(
        "--importance-paragraph", 
        action="store", 
        type=float,
        help="段落重要度閾値 (必須)"
    )
    parser.addoption(
        "--importance-sentence", 
        action="store", 
        type=float,
        help="文重要度閾値 (必須)"
    )


# 軽量フィクスチャ（重いインポートなし）
@pytest.fixture
def target_file(request):
    """テスト対象ファイルを取得"""
    target_file_arg = request.config.getoption("--target-file")
    if target_file_arg is None:
        pytest.fail("--target-file argument is required")
    
    target_path = Path(target_file_arg)
    if not target_path.exists():
        pytest.fail(f"Target file not found: {target_path}")
    
    return target_path


@pytest.fixture
def schema_file(request):
    """スキーマファイルを取得"""
    schema_file_arg = request.config.getoption("--schema")
    if schema_file_arg is None:
        pytest.fail("--schema argument is required")
    
    schema_path = Path(schema_file_arg)
    if not schema_path.exists():
        pytest.fail(f"Schema file not found: {schema_path}")
    
    return schema_path


@pytest.fixture
def perplexity_thresholds(request):
    """パープレキシティ閾値をコマンドライン引数から取得"""
    full_text = request.config.getoption("--perplexity-full")
    paragraph = request.config.getoption("--perplexity-paragraph")
    sentence = request.config.getoption("--perplexity-sentence")
    
    if full_text is None:
        pytest.fail("--perplexity-full argument is required")
    if paragraph is None:
        pytest.fail("--perplexity-paragraph argument is required")
    if sentence is None:
        pytest.fail("--perplexity-sentence argument is required")
    
    return {
        'full_text': full_text,
        'paragraph': paragraph,
        'sentence': sentence
    }


@pytest.fixture
def importance_thresholds(request):
    """重要度閾値をコマンドライン引数から取得"""
    full_text = request.config.getoption("--importance-full")
    paragraph = request.config.getoption("--importance-paragraph")
    sentence = request.config.getoption("--importance-sentence")
    
    if full_text is None:
        pytest.fail("--importance-full argument is required")
    if paragraph is None:
        pytest.fail("--importance-paragraph argument is required")
    if sentence is None:
        pytest.fail("--importance-sentence argument is required")
    
    return {
        'full_text': full_text,
        'paragraph': paragraph,
        'sentence': sentence
    }