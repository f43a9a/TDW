#!/usr/bin/env python3
"""
マークダウン品質検証スクリプト
キャラクター個性反映とシーン構成の品質をチェック
"""

import pytest
import yaml
import re
import argparse
from pathlib import Path
from typing import Dict, List, Any

class MarkdownValidator:
    def __init__(self, markdown_file: str, rules_file: str):
        self.markdown_file = Path(markdown_file)
        self.rules_file = Path(rules_file)
        
        # マークダウン内容を読み込み
        with open(self.markdown_file, 'r', encoding='utf-8') as f:
            self.content = f.read()
            
        # 検証ルールを読み込み
        with open(self.rules_file, 'r', encoding='utf-8') as f:
            self.rules = yaml.safe_load(f)
    
    def test_total_char_count(self):
        """全体文字数チェック"""
        char_count = len(self.content.replace(' ', '').replace('\n', ''))
        min_chars = self.rules.get('min_total_chars', 0)
        max_chars = self.rules.get('max_total_chars', float('inf'))
        
        assert min_chars <= char_count <= max_chars, \
            f"文字数が範囲外: {char_count} (期待: {min_chars}-{max_chars})"
        
        print(f"✅ 全体文字数: {char_count} 文字 (範囲: {min_chars}-{max_chars})")
    
    def test_paragraph_count(self):
        """段落数チェック"""
        paragraphs = [p for p in self.content.split('\n\n') if p.strip()]
        paragraph_count = len(paragraphs)
        
        min_paragraphs = self.rules.get('min_paragraphs', 0)
        max_paragraphs = self.rules.get('max_paragraphs', float('inf'))
        
        assert min_paragraphs <= paragraph_count <= max_paragraphs, \
            f"段落数が範囲外: {paragraph_count} (期待: {min_paragraphs}-{max_paragraphs})"
        
        print(f"✅ 段落数: {paragraph_count} 段落 (範囲: {min_paragraphs}-{max_paragraphs})")
    
    def test_heading_structure(self):
        """見出し構造チェック"""
        headings = re.findall(r'^(#{1,6})\s+(.+)$', self.content, re.MULTILINE)
        
        if not headings:
            pytest.skip("見出しが見つかりません")
        
        max_level = self.rules.get('max_heading_level', 6)
        min_level = self.rules.get('min_heading_level', 1)
        
        for level_str, title in headings:
            level = len(level_str)
            assert min_level <= level <= max_level, \
                f"見出しレベルが範囲外: {title} (レベル{level})"
        
        print(f"✅ 見出し構造: {len(headings)} 個の見出し確認")
    
    def test_heading_char_limits(self):
        """見出しごとの文字数制限チェック"""
        heading_limits = self.rules.get('heading_char_limits', {})
        if not heading_limits:
            pytest.skip("見出し文字数制限が設定されていません")
        
        # 見出しごとにコンテンツを分割
        lines = self.content.split('\n')
        current_section = ""
        current_heading = None
        
        for line in lines:
            heading_match = re.match(r'^##\s+(.+)$', line)
            if heading_match:
                # 前のセクションをチェック
                if current_heading and current_heading in heading_limits:
                    char_count = len(current_section.replace(' ', '').replace('\n', ''))
                    min_chars = heading_limits[current_heading]['min']
                    max_chars = heading_limits[current_heading]['max']
                    
                    assert min_chars <= char_count <= max_chars, \
                        f"{current_heading}: 文字数範囲外 {char_count} (期待: {min_chars}-{max_chars})"
                    
                    print(f"✅ {current_heading}: {char_count} 文字 (範囲: {min_chars}-{max_chars})")
                
                # 新しいセクション開始
                current_heading = heading_match.group(1)
                current_section = ""
            else:
                current_section += line + '\n'
        
        # 最後のセクションをチェック
        if current_heading and current_heading in heading_limits:
            char_count = len(current_section.replace(' ', '').replace('\n', ''))
            min_chars = heading_limits[current_heading]['min']
            max_chars = heading_limits[current_heading]['max']
            
            assert min_chars <= char_count <= max_chars, \
                f"{current_heading}: 文字数範囲外 {char_count} (期待: {min_chars}-{max_chars})"
            
            print(f"✅ {current_heading}: {char_count} 文字 (範囲: {min_chars}-{max_chars})")
    
    def test_required_keywords(self):
        """必須キーワードチェック"""
        required_keywords = self.rules.get('required_keywords', {})
        if not required_keywords:
            pytest.skip("必須キーワードが設定されていません")
        
        for category, keywords in required_keywords.items():
            print(f"\n📝 {category}のキーワードチェック:")
            for keyword in keywords:
                assert keyword in self.content, \
                    f"必須キーワード '{keyword}' が {category} で見つかりません"
                
                # 出現回数をカウント
                count = self.content.count(keyword)
                print(f"  ✅ '{keyword}': {count} 回出現")
    
    def test_expression_variety(self):
        """同一表現の過度な繰り返しチェック"""
        variety_check = self.rules.get('expression_variety_check', {})
        if not variety_check:
            pytest.skip("表現バリエーションチェックが設定されていません")
        
        print(f"\n🎭 表現バリエーションチェック:")
        
        # キャラクター別の口癖チェック
        for pattern_name, pattern_config in variety_check.items():
            if pattern_name.endswith('_speech_patterns'):
                self._check_speech_pattern_variety(pattern_name, pattern_config)
        
        # 一般的な繰り返しチェック
        if 'general_repetition_check' in variety_check:
            self._check_general_repetition(variety_check['general_repetition_check'])
    
    def _check_speech_pattern_variety(self, pattern_name: str, config: Dict):
        """キャラクター別口癖のバリエーションチェック"""
        base_expr = config['base_expression']
        max_occur = config['max_occurrences']
        variations = config['variations']
        required_ratio = config.get('required_variation_ratio', 0.5)
        severity = config.get('severity', '注意')
        
        # 基本表現の出現回数
        base_count = self.content.count(base_expr)
        
        # バリエーションの出現回数
        variation_counts = {}
        total_variations = 0
        for variation in variations:
            count = self.content.count(variation)
            if count > 0:
                variation_counts[variation] = count
                total_variations += count
        
        # 結果表示
        character = pattern_name.replace('_speech_patterns', '')
        print(f"\n  👤 {character}の表現パターン:")
        print(f"    基本表現 '{base_expr}': {base_count} 回")
        
        # 警告判定
        if base_count > max_occur:
            print(f"    ⚠️  {severity}: '{base_expr}'が{base_count}回出現 (推奨: {max_occur}回以下)")
            print(f"    💡 代替表現候補: {', '.join(variations)}")
        else:
            print(f"    ✅ '{base_expr}'の使用頻度は適切 ({max_occur}回以下)")
        
        # バリエーション使用状況
        if variation_counts:
            print(f"    🎨 使用されたバリエーション:")
            for var, count in variation_counts.items():
                print(f"      - '{var}': {count} 回")
        else:
            print(f"    ⚠️ バリエーションが使用されていません")
        
        # バリエーション比率チェック
        total_expr = base_count + total_variations
        if total_expr > 0:
            variation_ratio = total_variations / total_expr
            if variation_ratio < required_ratio:
                print(f"    ⚠️ バリエーション不足: {variation_ratio:.1%} (推奨: {required_ratio:.0%}以上)")
            else:
                print(f"    ✅ バリエーション比率: {variation_ratio:.1%}")
    
    def _check_general_repetition(self, config: Dict):
        """一般的な過度な繰り返しチェック"""
        warning_threshold = config.get('warning_threshold', 4)
        error_threshold = config.get('error_threshold', 6)
        
        # 3文字以上のフレーズを抽出して頻度をカウント
        phrases = re.findall(r'[ぁ-んァ-ヶー一-龯]{3,}', self.content)
        phrase_counts = {}
        for phrase in phrases:
            phrase_counts[phrase] = phrase_counts.get(phrase, 0) + 1
        
        # 高頻度フレーズをチェック
        print(f"\n  🔍 高頻度フレーズチェック:")
        has_warning = False
        has_error = False
        
        for phrase, count in sorted(phrase_counts.items(), key=lambda x: x[1], reverse=True):
            if count >= error_threshold:
                print(f"    ❌ エラー: '{phrase}' が {count} 回出現 (上限: {error_threshold-1}回)")
                has_error = True
            elif count >= warning_threshold:
                print(f"    ⚠️  警告: '{phrase}' が {count} 回出現 (推奨: {warning_threshold-1}回以下)")
                has_warning = True
        
        if not has_warning and not has_error:
            print(f"    ✅ 過度な繰り返しは検出されませんでした")
        
        # アサーション（エラーレベルのみ失敗とする）
        error_phrases = [p for p, c in phrase_counts.items() if c >= error_threshold]
        if error_phrases:
            assert False, f"過度な繰り返し: {error_phrases}"

class TestMarkdownValidation:
    @pytest.fixture(autouse=True)
    def setup(self, request):
        """テスト用のセットアップ"""
        # コマンドライン引数から取得
        parser = argparse.ArgumentParser()
        parser.add_argument('--target-file', required=True)
        parser.add_argument('--rules-file', required=True)
        
        # pytest の既知の引数を除外
        import sys
        args = []
        i = 0
        while i < len(sys.argv):
            if sys.argv[i] == '--target-file' and i + 1 < len(sys.argv):
                args.extend([sys.argv[i], sys.argv[i + 1]])
                i += 2
            elif sys.argv[i] == '--rules-file' and i + 1 < len(sys.argv):
                args.extend([sys.argv[i], sys.argv[i + 1]])
                i += 2
            else:
                i += 1
        
        if len(args) >= 4:
            parsed_args = parser.parse_args(args)
            self.validator = MarkdownValidator(
                parsed_args.target_file,
                parsed_args.rules_file
            )
        else:
            pytest.skip("--target-file と --rules-file が必要です")
    
    def test_total_char_count(self):
        self.validator.test_total_char_count()
    
    def test_paragraph_count(self):
        self.validator.test_paragraph_count()
    
    def test_heading_structure(self):
        self.validator.test_heading_structure()
    
    def test_heading_char_limits(self):
        self.validator.test_heading_char_limits()
    
    def test_required_keywords(self):
        self.validator.test_required_keywords()
    
    def test_expression_variety(self):
        self.validator.test_expression_variety()

if __name__ == "__main__":
    # 直接実行された場合
    import sys
    if len(sys.argv) >= 3:
        validator = MarkdownValidator(sys.argv[1], sys.argv[2])
        validator.test_total_char_count()
        validator.test_paragraph_count()
        validator.test_heading_structure()
        validator.test_heading_char_limits()
        validator.test_required_keywords()
        validator.test_expression_variety()
        print("\n🎉 すべての検証をパスしました！")
    else:
        print("使用方法: python markdown_validation.py <markdown_file> <rules_file>")