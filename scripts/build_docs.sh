#!/bin/bash
# Sphinx documentation build script

set -e  # Exit on any error

echo "🔧 Building Sphinx documentation..."

# Navigate to docs directory
cd "$(dirname "$0")/../docs"

# Activate virtual environment
source ../.venv/bin/activate

# Clean previous build
echo "🧹 Cleaning previous build..."
make clean

# Build HTML documentation
echo "📚 Building HTML documentation..."
make html

# Check if build was successful
if [ -f "_build/html/index.html" ]; then
    echo "✅ Documentation build successful!"
    echo "📄 Documentation available at: docs/_build/html/index.html"
    echo "🌐 To view: open file://$(pwd)/_build/html/index.html"
else
    echo "❌ Documentation build failed!"
    exit 1
fi

# Optional: Open documentation in default browser (Linux with xdg-open)
if command -v xdg-open &> /dev/null; then
    echo "🌐 Opening documentation in browser..."
    xdg-open "_build/html/index.html"
fi