#!/bin/bash
# TDW品質チェックスクリプト
# CLAUDE.mdの品質保証戦略に基づく包括的品質チェック

set -e  # エラーで即座に停止

echo "=== TDW Quality Check ==="
echo

# 仮想環境の確認・有効化
if [ ! -d ".venv" ]; then
    echo "Error: Virtual environment not found. Run 'python3 -m venv .venv' first"
    exit 1
fi

source .venv/bin/activate

echo "1. Running type checks with mypy..."
mypy system/ workspace/ --strict

echo
echo "2. Running linter with ruff..."
ruff check system/ workspace/

echo  
echo "3. Running formatter check with black..."
black --check system/ workspace/

echo
echo "4. Running tests with coverage..."
pytest --cov=system --cov=workspace --cov-report=term-missing --cov-fail-under=40

echo
echo "5. Running security scan with bandit..."
if command -v bandit >/dev/null 2>&1; then
    bandit -r system/ workspace/ -ll
else
    echo "Warning: bandit not installed, skipping security scan"
fi

echo
echo "=== All quality checks passed! ==="