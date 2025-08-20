#!/usr/bin/env python3
"""Markdownファイル検証ツール

markdown-it-pyを使用してMarkdownファイルの構造と内容を検証
CLAUDE.mdの原則に従い、既存ツールを最大限活用
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Union
from dataclasses import dataclass, field
from markdown_it import MarkdownIt
import re
import yaml


@dataclass
class MarkdownValidationRule:
    """Markdown検証ルール定義"""
    
    # 文字数制限
    min_total_chars: Optional[int] = None
    max_total_chars: Optional[int] = None
    
    # 見出しごとの文字数制限
    heading_char_limits: Dict[str, Dict[str, int]] = field(default_factory=dict)
    # 例: {"はじめに": {"min": 100, "max": 500}}
    
    # 段落数
    min_paragraphs: Optional[int] = None
    max_paragraphs: Optional[int] = None
    
    # 必須用語
    required_terms: List[str] = field(default_factory=list)
    
    # 必須見出し
    required_headings: List[str] = field(default_factory=list)
    
    # 見出しレベルの制限
    max_heading_level: Optional[int] = None
    min_heading_level: Optional[int] = None


class MarkdownValidator:
    """Markdownファイルの構造と内容を検証するバリデーター"""
    
    def __init__(self, markdown_path: Optional[Path] = None, rules_path: Optional[Path] = None):
        """
        Args:
            markdown_path: 検証対象のMarkdownファイルパス
            rules_path: 検証ルールを定義したYAMLファイルパス
        """
        self.md = MarkdownIt()
        self.markdown_path = markdown_path
        self.rules_path = rules_path
        self.content = ""
        self.tokens = []
        self.rules: Optional[MarkdownValidationRule] = None
        
        if markdown_path and markdown_path.exists():
            self.load_markdown(markdown_path)
            
        if rules_path and rules_path.exists():
            self.load_rules(rules_path)
    
    def load_markdown(self, markdown_path: Path) -> None:
        """Markdownファイルを読み込み"""
        if not markdown_path.exists():
            raise FileNotFoundError(f"Markdown file not found: {markdown_path}")
        
        self.markdown_path = markdown_path
        self.content = markdown_path.read_text(encoding='utf-8')
        self.tokens = self.md.parse(self.content)
    
    def load_rules(self, rules_path: Path) -> None:
        """検証ルールをYAMLファイルから読み込み"""
        if not rules_path.exists():
            raise FileNotFoundError(f"Rules file not found: {rules_path}")
        
        self.rules_path = rules_path
        with open(rules_path, 'r', encoding='utf-8') as f:
            rules_data = yaml.safe_load(f)
        
        self.rules = MarkdownValidationRule(
            min_total_chars=rules_data.get('min_total_chars'),
            max_total_chars=rules_data.get('max_total_chars'),
            heading_char_limits=rules_data.get('heading_char_limits', {}),
            min_paragraphs=rules_data.get('min_paragraphs'),
            max_paragraphs=rules_data.get('max_paragraphs'),
            required_terms=rules_data.get('required_terms', []),
            required_headings=rules_data.get('required_headings', []),
            max_heading_level=rules_data.get('max_heading_level'),
            min_heading_level=rules_data.get('min_heading_level')
        )
    
    def analyze(self) -> Dict[str, Any]:
        """Markdownファイルを解析して各種メトリクスを取得"""
        if not self.content:
            raise ValueError("No content loaded. Please load a markdown file first.")
        
        analysis = {
            "total_chars": len(self.content),
            "total_chars_without_whitespace": len(re.sub(r'\s+', '', self.content)),
            "paragraph_count": 0,
            "headings": [],
            "heading_sections": {},
            "terms_found": {}
        }
        
        # トークンを解析
        current_heading = None
        current_heading_level = 0
        section_content = []
        
        for i, token in enumerate(self.tokens):
            # 段落のカウント
            if token.type == "paragraph_open":
                analysis["paragraph_count"] += 1
            
            # 見出しの処理
            elif token.type == "heading_open":
                # 前のセクションを保存
                if current_heading:
                    analysis["heading_sections"][current_heading] = {
                        "level": current_heading_level,
                        "content": "\n".join(section_content),
                        "char_count": sum(len(c) for c in section_content)
                    }
                    section_content = []
                
                # 新しい見出しの情報を取得
                current_heading_level = int(token.tag[1])
                
                # 次のトークンから見出しテキストを取得
                if i + 1 < len(self.tokens) and self.tokens[i + 1].type == "inline":
                    current_heading = self.tokens[i + 1].content
                    analysis["headings"].append({
                        "level": current_heading_level,
                        "text": current_heading
                    })
            
            # セクション内のコンテンツ収集
            elif token.type == "inline" and current_heading:
                # 見出し自体のテキストは除外
                if i > 0 and self.tokens[i - 1].type != "heading_open":
                    section_content.append(token.content)
        
        # 最後のセクションを保存
        if current_heading:
            analysis["heading_sections"][current_heading] = {
                "level": current_heading_level,
                "content": "\n".join(section_content),
                "char_count": sum(len(c) for c in section_content)
            }
        
        # 用語の検索
        if self.rules and self.rules.required_terms:
            content_lower = self.content.lower()
            for term in self.rules.required_terms:
                analysis["terms_found"][term] = term.lower() in content_lower
        
        return analysis
    
    def validate(self, rules: Optional[MarkdownValidationRule] = None) -> Dict[str, Any]:
        """検証ルールに基づいてMarkdownファイルを検証"""
        if rules:
            self.rules = rules
        
        if not self.rules:
            raise ValueError("No validation rules defined. Please load rules or provide them.")
        
        analysis = self.analyze()
        
        validation_result = {
            "is_valid": True,
            "errors": [],
            "warnings": [],
            "metrics": {
                "total_chars": analysis["total_chars"],
                "paragraph_count": analysis["paragraph_count"],
                "heading_count": len(analysis["headings"])
            }
        }
        
        # 全体文字数チェック
        if self.rules.min_total_chars and analysis["total_chars"] < self.rules.min_total_chars:
            validation_result["errors"].append(
                f"Total character count ({analysis['total_chars']}) is below minimum ({self.rules.min_total_chars})"
            )
            validation_result["is_valid"] = False
        
        if self.rules.max_total_chars and analysis["total_chars"] > self.rules.max_total_chars:
            validation_result["errors"].append(
                f"Total character count ({analysis['total_chars']}) exceeds maximum ({self.rules.max_total_chars})"
            )
            validation_result["is_valid"] = False
        
        # 段落数チェック
        if self.rules.min_paragraphs and analysis["paragraph_count"] < self.rules.min_paragraphs:
            validation_result["errors"].append(
                f"Paragraph count ({analysis['paragraph_count']}) is below minimum ({self.rules.min_paragraphs})"
            )
            validation_result["is_valid"] = False
        
        if self.rules.max_paragraphs and analysis["paragraph_count"] > self.rules.max_paragraphs:
            validation_result["errors"].append(
                f"Paragraph count ({analysis['paragraph_count']}) exceeds maximum ({self.rules.max_paragraphs})"
            )
            validation_result["is_valid"] = False
        
        # 必須見出しチェック
        existing_headings = [h["text"] for h in analysis["headings"]]
        for required_heading in self.rules.required_headings:
            if required_heading not in existing_headings:
                validation_result["errors"].append(
                    f"Required heading '{required_heading}' not found"
                )
                validation_result["is_valid"] = False
        
        # 見出しごとの文字数チェック
        for heading, limits in self.rules.heading_char_limits.items():
            if heading in analysis["heading_sections"]:
                section = analysis["heading_sections"][heading]
                char_count = section["char_count"]
                
                if "min" in limits and char_count < limits["min"]:
                    validation_result["errors"].append(
                        f"Section '{heading}' character count ({char_count}) is below minimum ({limits['min']})"
                    )
                    validation_result["is_valid"] = False
                
                if "max" in limits and char_count > limits["max"]:
                    validation_result["errors"].append(
                        f"Section '{heading}' character count ({char_count}) exceeds maximum ({limits['max']})"
                    )
                    validation_result["is_valid"] = False
            else:
                validation_result["warnings"].append(
                    f"Section '{heading}' specified in rules but not found in document"
                )
        
        # 必須用語チェック
        for term in self.rules.required_terms:
            if not analysis["terms_found"].get(term, False):
                validation_result["errors"].append(
                    f"Required term '{term}' not found in document"
                )
                validation_result["is_valid"] = False
        
        # 見出しレベルチェック
        if self.rules.max_heading_level:
            for heading in analysis["headings"]:
                if heading["level"] > self.rules.max_heading_level:
                    validation_result["warnings"].append(
                        f"Heading '{heading['text']}' has level {heading['level']}, exceeds max level {self.rules.max_heading_level}"
                    )
        
        return validation_result
    
    def get_section_content(self, heading: str) -> Optional[str]:
        """特定の見出しセクションの内容を取得"""
        analysis = self.analyze()
        if heading in analysis["heading_sections"]:
            return analysis["heading_sections"][heading]["content"]
        return None
    
    def get_heading_structure(self) -> List[Dict[str, Any]]:
        """見出し構造を階層的に取得"""
        analysis = self.analyze()
        return analysis["headings"]