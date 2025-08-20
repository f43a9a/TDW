#!/usr/bin/env python3
"""Markdown検証のプロトタイプ - markdown-it-pyを使用した調査"""

from markdown_it import MarkdownIt
from markdown_it.tree import SyntaxTreeNode
from typing import Dict, List, Any, Optional
import re

# markdown-it-pyを初期化
md = MarkdownIt()

def analyze_markdown(content: str) -> Dict[str, Any]:
    """Markdownファイルを解析して各種メトリクスを取得"""
    
    # Tokenベースの解析
    tokens = md.parse(content)
    
    # AST (Abstract Syntax Tree) を使った解析
    md_with_tree = MarkdownIt().use(lambda md: md.enable('table'))
    tree = SyntaxTreeNode(md.parse(content))
    
    result = {
        "total_chars": len(content),
        "total_chars_without_whitespace": len(re.sub(r'\s+', '', content)),
        "headings": {},
        "paragraphs": 0,
        "tokens": [],
        "tree_structure": str(tree.pretty())[:500]  # 最初の500文字だけ
    }
    
    # トークンを解析
    current_heading = None
    current_heading_content = []
    paragraph_count = 0
    
    for token in tokens:
        result["tokens"].append({
            "type": token.type,
            "tag": token.tag,
            "content": token.content[:50] if token.content else None
        })
        
        # 見出しの処理
        if token.type == "heading_open":
            if current_heading:
                # 前の見出しセクションを保存
                result["headings"][current_heading] = {
                    "content": "".join(current_heading_content),
                    "char_count": sum(len(c) for c in current_heading_content)
                }
            current_heading_content = []
            
        elif token.type == "inline" and token.level == 1:
            # 見出しのテキスト
            if tokens[tokens.index(token) - 1].type == "heading_open":
                current_heading = token.content
                
        # 段落のカウント
        elif token.type == "paragraph_open":
            paragraph_count += 1
            
        # 見出しセクション内のコンテンツ収集
        if current_heading and token.type == "inline":
            current_heading_content.append(token.content)
    
    # 最後の見出しセクションを保存
    if current_heading:
        result["headings"][current_heading] = {
            "content": "".join(current_heading_content),
            "char_count": sum(len(c) for c in current_heading_content)
        }
    
    result["paragraphs"] = paragraph_count
    
    return result


def check_required_terms(content: str, terms: List[str]) -> Dict[str, bool]:
    """指定された用語が文書内に含まれているかチェック"""
    
    result = {}
    content_lower = content.lower()
    
    for term in terms:
        result[term] = term.lower() in content_lower
    
    return result


def analyze_heading_structure(content: str) -> List[Dict[str, Any]]:
    """見出し構造を詳細に解析"""
    
    tokens = md.parse(content)
    headings = []
    current_level = 0
    
    for i, token in enumerate(tokens):
        if token.type == "heading_open":
            level = int(token.tag[1])  # h1 -> 1, h2 -> 2, etc.
            
            # 次のトークンから見出しテキストを取得
            heading_text = ""
            if i + 1 < len(tokens) and tokens[i + 1].type == "inline":
                heading_text = tokens[i + 1].content
            
            # この見出し以下のコンテンツを収集
            section_content = []
            j = i + 3  # heading_open, inline, heading_close の次から
            
            while j < len(tokens):
                next_token = tokens[j]
                
                # 同じレベル以上の見出しが来たら終了
                if next_token.type == "heading_open":
                    next_level = int(next_token.tag[1])
                    if next_level <= level:
                        break
                
                # インラインコンテンツを収集
                if next_token.type == "inline":
                    section_content.append(next_token.content)
                
                j += 1
            
            headings.append({
                "level": level,
                "text": heading_text,
                "section_content": "\n".join(section_content),
                "section_char_count": sum(len(c) for c in section_content)
            })
    
    return headings


# テスト用のMarkdownサンプル
sample_markdown = """
# メインタイトル

これは導入段落です。ここでは基本的な説明を行います。

## サブセクション1

詳細な内容がここに入ります。
複数の段落を含むことができます。

これは2つ目の段落です。

### サブサブセクション

さらに詳細な内容。

## サブセクション2

別のセクションの内容です。
重要な用語: Python, Markdown, 検証

## まとめ

最終的なまとめの段落。
"""

if __name__ == "__main__":
    print("=" * 60)
    print("Markdown-it-py 調査結果")
    print("=" * 60)
    
    # 基本解析
    result = analyze_markdown(sample_markdown)
    
    print("\n【基本メトリクス】")
    print(f"全体文字数: {result['total_chars']}")
    print(f"空白除く文字数: {result['total_chars_without_whitespace']}")
    print(f"段落数: {result['paragraphs']}")
    
    print("\n【見出しごとの文字数】")
    for heading, info in result["headings"].items():
        print(f"  {heading}: {info['char_count']}文字")
    
    # 詳細な見出し構造解析
    print("\n【詳細な見出し構造】")
    headings = analyze_heading_structure(sample_markdown)
    for h in headings:
        indent = "  " * (h["level"] - 1)
        print(f"{indent}{'#' * h['level']} {h['text']} ({h['section_char_count']}文字)")
    
    # 用語チェック
    print("\n【用語チェック】")
    required_terms = ["Python", "Markdown", "検証", "Ruby", "JavaScript"]
    term_results = check_required_terms(sample_markdown, required_terms)
    for term, found in term_results.items():
        status = "✓" if found else "✗"
        print(f"  {status} {term}")
    
    # トークン情報（デバッグ用）
    print("\n【トークン情報（最初の10個）】")
    for token in result["tokens"][:10]:
        print(f"  {token['type']}: {token['tag']} - {token['content']}")