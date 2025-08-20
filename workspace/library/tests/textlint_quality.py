"""作品品質検査用textlint文章品質チェックテスト

実際の作品ファイル（artifacts/）の文章品質検査を目的とする
シンプルなsubprocess直接実行で高速・正確な品質検証を実現

実行例:
python3 -m pytest workspace/library/tests/textlint_quality.py \
    --target-file workspace/library/projects/001/test_overview.yaml
"""

import subprocess
import json
from pathlib import Path
import pytest


class TestTextlintQuality:
    """作品品質検査用textlint品質チェック"""
    
    def test_textlint_available(self):
        """textlintが利用可能かテスト"""
        # ローカルtextlint（プラグイン対応）を優先
        textlint_paths = [
            "./node_modules/.bin/textlint",  # ローカル（プラグイン使用可能）
            "textlint"                       # グローバル（フォールバック）
        ]
        
        for textlint_cmd in textlint_paths:
            try:
                result = subprocess.run(
                    [textlint_cmd, "--version"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                if result.returncode == 0:
                    return  # 利用可能
            except (subprocess.TimeoutExpired, FileNotFoundError):
                continue
        
        pytest.fail("textlint is not available. Install with: npm install textlint")

    def test_target_file_quality(self, target_file):
        """指定されたファイルの文章品質検証（直接textlint実行）"""
        
        # ローカルtextlintを優先（YAMLプラグイン対応のため）
        textlint_cmd = "./node_modules/.bin/textlint"
        if not Path(textlint_cmd).exists():
            textlint_cmd = "textlint"
        
        # textlint設定ファイルを探す
        config_file = self._find_textlint_config(target_file)
        
        # textlintコマンド構築
        cmd = [textlint_cmd, "--format", "json"]
        if config_file:
            cmd.extend(["--config", config_file])
        cmd.append(str(target_file))
        
        # textlint実行
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30
            )
            
            # 結果の解析
            if result.returncode == 0:
                # エラーなし
                return
            
            # エラーがある場合はJSONをパース
            try:
                output = json.loads(result.stdout) if result.stdout.strip() else []
                
                total_errors = 0
                total_warnings = 0
                error_details = []
                
                for file_result in output:
                    for message in file_result.get('messages', []):
                        if message.get('severity', 1) >= 2:
                            total_errors += 1
                        else:
                            total_warnings += 1
                        
                        error_details.append(
                            f"Line {message.get('line', '?')}: {message.get('message', 'Unknown error')} "
                            f"({message.get('ruleId', 'unknown-rule')})"
                        )
                
                if total_errors > 0:
                    error_summary = f"{total_errors} errors, {total_warnings} warnings"
                    detailed_errors = '; '.join(error_details[:3])  # 最初の3個だけ表示
                    if len(error_details) > 3:
                        detailed_errors += f" ... and {len(error_details) - 3} more"
                    
                    pytest.fail(f"Textlint quality check failed for {target_file}: {error_summary}. Details: {detailed_errors}")
                    
            except json.JSONDecodeError:
                # JSON解析失敗、stderr出力を確認
                error_output = result.stderr.strip() if result.stderr else "Unknown error"
                pytest.fail(f"Textlint execution failed for {target_file}: {error_output}")
                
        except subprocess.TimeoutExpired:
            pytest.fail(f"Textlint execution timed out for {target_file}")
        except FileNotFoundError:
            pytest.fail(f"textlint command not found. Install with: npm install textlint")
        except Exception as e:
            pytest.fail(f"Textlint execution error for {target_file}: {str(e)}")
    
    def _find_textlint_config(self, target_file):
        """textlint設定ファイルを探す"""
        search_paths = [
            Path.cwd() / ".textlintrc",
            target_file.parent / ".textlintrc",
            target_file.parent.parent / ".textlintrc"
        ]
        
        for config_path in search_paths:
            if config_path.exists():
                return str(config_path)
        
        return None