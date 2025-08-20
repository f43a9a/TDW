#!/usr/bin/env python3
"""Markdown検証ツール

markdown-it-pyを使用してMarkdownファイルの構造と内容を検証
CLAUDE.mdの原則に従い、既存ツールを最大限活用
"""

import argparse
import sys
from pathlib import Path
from typing import Any, Dict, Optional

# モジュールをインポート
try:
    from .markdown_validator import MarkdownValidator, MarkdownValidationRule
except ImportError:
    try:
        from markdown_validator import MarkdownValidator, MarkdownValidationRule
    except ImportError as e:
        raise ImportError(f"Failed to import required modules: {e}. Make sure you're running from the correct directory.") from e


def _validate_prerequisites(markdown_path: str, rules_path: Optional[str], verbose: bool) -> MarkdownValidator:
    """検証の前提条件を確認し、バリデーターを準備

    Args:
        markdown_path: Markdownファイルのパス
        rules_path: 検証ルールファイルのパス
        verbose: 詳細出力フラグ

    Returns:
        MarkdownValidator: 初期化されたバリデーター

    Raises:
        FileNotFoundError: ファイルが見つからない
        ValueError: 無効なファイル形式
    """
    # 1. Markdownファイルの存在確認
    markdown_path_obj = Path(markdown_path)
    if not markdown_path_obj.exists():
        raise FileNotFoundError(f"Markdown file not found: {markdown_path}")

    if verbose:
        print(f"✓ Markdown file found: {markdown_path}")

    # 2. ルールファイルの存在確認
    if rules_path:
        rules_path_obj = Path(rules_path)
        if not rules_path_obj.exists():
            raise FileNotFoundError(f"Rules file not found: {rules_path}")
        
        if verbose:
            print(f"✓ Rules file found: {rules_path}")

    # 3. バリデーター初期化
    validator = MarkdownValidator(
        markdown_path=markdown_path_obj,
        rules_path=Path(rules_path) if rules_path else None
    )

    if verbose:
        print("✓ Validator initialized")

    return validator


def _perform_validation_core(validator: MarkdownValidator, verbose: bool) -> Dict[str, Any]:
    """検証のコア処理

    Args:
        validator: 初期化されたバリデーター
        verbose: 詳細出力フラグ

    Returns:
        Dict[str, Any]: 検証結果
    """
    # 1. ドキュメント解析
    if verbose:
        print("Analyzing document structure...")

    analysis = validator.analyze()

    if verbose:
        print(f"✓ Total characters: {analysis['total_chars']}")
        print(f"✓ Paragraphs: {analysis['paragraph_count']}")
        print(f"✓ Headings: {len(analysis['headings'])}")

    # 2. 検証実行
    if verbose:
        print("Validating against rules...")

    validation_result = validator.validate()

    if verbose:
        print(f"✓ Validation completed: {'PASS' if validation_result['is_valid'] else 'FAIL'}")

    return validation_result


def _process_validation_results(validation_result: Dict[str, Any], verbose: bool) -> None:
    """検証結果の処理と出力

    Args:
        validation_result: 検証結果
        verbose: 詳細出力フラグ
    """
    # 1. 結果表示
    if validation_result['is_valid']:
        print("✓ Validation successful")
    else:
        print("✗ Validation failed")

    # 2. エラー・警告表示
    if validation_result['errors']:
        print("\nErrors:")
        for error in validation_result['errors']:
            print(f"  • {error}")

    if validation_result['warnings']:
        print("\nWarnings:")
        for warning in validation_result['warnings']:
            print(f"  • {warning}")

    # 3. メトリクス表示
    if verbose and 'metrics' in validation_result:
        print("\nMetrics:")
        for key, value in validation_result['metrics'].items():
            print(f"  {key}: {value}")


def validate_markdown(markdown_path: str, rules_path: Optional[str] = None,
                     verbose: bool = False) -> Dict[str, Any]:
    """メイン検証機能：Markdownファイルを検証

    Args:
        markdown_path: 入力Markdownファイルのパス
        rules_path: 検証ルールファイルのパス
        verbose: 詳細情報の表示

    Returns:
        Dict[str, Any]: 検証結果

    Raises:
        FileNotFoundError: ファイルが見つからない
        ValueError: 無効なパラメータ
    """
    # 開始メッセージ
    if verbose:
        print(f"Starting validation of {markdown_path}")

    # フェーズ1: 前提条件確認
    validator = _validate_prerequisites(markdown_path, rules_path, verbose)

    # フェーズ2: 検証実行
    validation_result = _perform_validation_core(validator, verbose)

    # フェーズ3: 結果処理
    _process_validation_results(validation_result, verbose)

    # 結果返却
    return validation_result


def analyze_markdown(markdown_path: str, verbose: bool = False) -> Dict[str, Any]:
    """Markdownファイルの解析のみ実行

    Args:
        markdown_path: 入力Markdownファイルのパス
        verbose: 詳細情報の表示

    Returns:
        Dict[str, Any]: 解析結果
    """
    if verbose:
        print(f"Analyzing structure of {markdown_path}")

    validator = MarkdownValidator(markdown_path=Path(markdown_path))
    analysis = validator.analyze()

    # 基本情報表示
    print(f"Total characters: {analysis['total_chars']}")
    print(f"Paragraphs: {analysis['paragraph_count']}")
    print(f"Headings: {len(analysis['headings'])}")

    if verbose:
        print("\nHeading structure:")
        for heading in analysis['headings']:
            indent = "  " * (heading['level'] - 1)
            print(f"{indent}{'#' * heading['level']} {heading['text']}")

        print("\nSection character counts:")
        for heading, info in analysis['heading_sections'].items():
            print(f"  {heading}: {info['char_count']} chars")

    return analysis


def extract_section(markdown_path: str, section_name: str) -> Optional[str]:
    """特定セクションの内容を抽出

    Args:
        markdown_path: 入力Markdownファイルのパス
        section_name: 抽出するセクション名

    Returns:
        Optional[str]: セクション内容
    """
    validator = MarkdownValidator(markdown_path=Path(markdown_path))
    content = validator.get_section_content(section_name)

    if content:
        print(content)
        return content
    else:
        print(f"Section '{section_name}' not found", file=sys.stderr)
        return None


def check_terms(markdown_path: str, terms: list[str], verbose: bool = False) -> Dict[str, bool]:
    """指定された用語の存在をチェック

    Args:
        markdown_path: 入力Markdownファイルのパス
        terms: チェックする用語のリスト
        verbose: 詳細情報の表示

    Returns:
        Dict[str, bool]: 用語チェック結果
    """
    # 仮のルールを作成
    rules = MarkdownValidationRule(required_terms=terms)
    validator = MarkdownValidator(markdown_path=Path(markdown_path))
    validator.rules = rules

    analysis = validator.analyze()
    term_results = analysis['terms_found']

    if verbose:
        print(f"Checking {len(terms)} terms in {markdown_path}")

    print("Term check results:")
    for term, found in term_results.items():
        status = "✓" if found else "✗"
        print(f"  {status} {term}")

    return term_results


def main() -> int:
    """CLIメイン実行関数"""
    parser = argparse.ArgumentParser(
        description='Markdown検証ツール - 文書構造と内容を検証',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  # 基本的な検証
  python markdown_validator.py --markdown document.md --rules rules.yaml

  # 詳細出力で検証
  python markdown_validator.py --markdown document.md --rules rules.yaml --verbose

  # 解析のみ実行
  python markdown_validator.py --markdown document.md --analyze-only

  # 特定セクションの抽出
  python markdown_validator.py --markdown document.md --extract-section "はじめに"

  # 用語チェック
  python markdown_validator.py --markdown document.md --check-terms TDW Python Ruby
        """
    )

    parser.add_argument(
        '--markdown', '-m',
        required=True,
        help='入力Markdownファイルのパス (.md)'
    )

    parser.add_argument(
        '--rules', '-r',
        help='検証ルールファイルのパス (.yaml)'
    )

    parser.add_argument(
        '--analyze-only', '-a',
        action='store_true',
        help='検証せず解析のみ実行'
    )

    parser.add_argument(
        '--extract-section', '-e',
        help='指定セクションの内容を抽出'
    )

    parser.add_argument(
        '--check-terms', '-c',
        nargs='+',
        help='指定した用語の存在をチェック'
    )

    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='詳細情報を表示'
    )

    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='実際の処理は行わず、計画のみ表示'
    )

    args = parser.parse_args()

    # ファイル存在確認
    markdown_path = Path(args.markdown)
    if not markdown_path.exists():
        raise FileNotFoundError(f"Markdown file not found: {markdown_path}")

    if args.rules:
        rules_path = Path(args.rules)
        if not rules_path.exists():
            raise FileNotFoundError(f"Rules file not found: {rules_path}")

    # Dry run モード
    if args.dry_run:
        print("=== DRY RUN MODE ===")
        print(f"Markdown: {markdown_path}")
        print(f"Rules: {args.rules or 'None (default rules)'}")
        if args.analyze_only:
            print("Mode: Analysis only")
        elif args.extract_section:
            print(f"Mode: Extract section '{args.extract_section}'")
        elif args.check_terms:
            print(f"Mode: Check terms {args.check_terms}")
        else:
            print("Mode: Full validation")
        print("No actual processing will be performed.")
        return 0

    # メイン処理実行
    try:
        if args.extract_section:
            # セクション抽出モード
            content = extract_section(str(markdown_path), args.extract_section)
            return 0 if content else 1

        elif args.check_terms:
            # 用語チェックモード
            term_results = check_terms(str(markdown_path), args.check_terms, args.verbose)
            all_found = all(term_results.values())
            return 0 if all_found else 1

        elif args.analyze_only:
            # 解析のみモード
            analyze_markdown(str(markdown_path), args.verbose)
            return 0

        else:
            # 検証モード
            result = validate_markdown(
                markdown_path=str(markdown_path),
                rules_path=args.rules,
                verbose=args.verbose
            )

            # 結果サマリー出力
            if not args.verbose:
                status = "✓ Validation passed" if result['is_valid'] else "✗ Validation failed"
                print(f"{status}")

            return 0 if result['is_valid'] else 1

    except KeyboardInterrupt:
        print("\nInterrupted by user", file=sys.stderr)
        return 1

    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    import sys
    sys.exit(main())