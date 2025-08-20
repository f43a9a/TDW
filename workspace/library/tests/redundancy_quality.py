"""作品品質検査用冗長性テスト

実際の作品ファイル（artifacts/）の非冗長性品質検証

実行例:
python3 -m pytest workspace/library/tests/redundancy_quality.py \
    --target-file workspace/library/projects/001/test_overview.yaml \
    --importance-full 0.8 \
    --importance-paragraph 0.7 \
    --importance-sentence 0.6
"""

import pytest


class TestRedundancy:
    """作品品質検査用冗長性テスト"""
    
    def test_server_availability(self):
        """冗長性分析サーバーが利用可能かテスト"""
        # 必要なモジュールを遅延インポート
        try:
            from system.library.pytest.sentence_transformers import client
        except ImportError:
            try:
                from system.library.clients.sentence_transformers import client
            except ImportError:
                pytest.fail("Sentence transformers client module not available. Start server with: python system/server/sentence_transformers_server.py")
        
        assert client.is_server_running(), \
            "Redundancy analysis server is not running. Start with: python system/server/sentence_transformers_server.py"
    
    def test_target_file_full_text(self, target_file, importance_thresholds):
        """指定ファイル全体の重要度テスト"""
        # 必要なモジュールを遅延インポート
        try:
            from system.library.pytest.sentence_transformers import client
        except ImportError:
            try:
                from system.library.clients.sentence_transformers import client
            except ImportError:
                pytest.fail("Sentence transformers client module not available. Start server with: python system/server/sentence_transformers_server.py")
        
        content = target_file.read_text(encoding='utf-8')
        threshold = importance_thresholds['full_text']
        
        importance = client.calculate_importance(content)
        importance_score = importance['average_importance']
        is_pass = client.evaluate_importance(importance_score, threshold)
        
        print(f"full_text importance={importance_score:.3f} {'PASS' if is_pass else 'FAIL'}")
        assert is_pass, f"Text importance too low: {importance_score:.3f} < {threshold}"
    
    def test_target_file_by_paragraph(self, target_file, importance_thresholds):
        """指定ファイルのパラグラフごと重要度テスト"""
        # 必要なモジュールを遅延インポート
        try:
            from system.library.pytest.sentence_transformers import client
        except ImportError:
            try:
                from system.library.clients.sentence_transformers import client
            except ImportError:
                pytest.fail("Sentence transformers client module not available. Start server with: python system/server/sentence_transformers_server.py")
        
        try:
            from system.library.pytest import text_utils
        except ImportError:
            try:
                from system.library.utils import text_utils
            except ImportError:
                pytest.fail("Text utils module not available")
        
        content = target_file.read_text(encoding='utf-8')
        paragraphs = text_utils.extract_paragraphs(content)
        threshold = importance_thresholds['paragraph']
        
        for i, paragraph in enumerate(paragraphs):
            importance = client.calculate_importance(paragraph)
            importance_score = importance['average_importance']
            is_pass = client.evaluate_importance(importance_score, threshold)
            
            print(f"paragraph_{i+1} importance={importance_score:.3f} {'PASS' if is_pass else 'FAIL'}")
            assert is_pass, f"paragraph_{i+1} importance too low: {importance_score:.3f} < {threshold}"
    
    def test_target_file_by_sentence(self, target_file, importance_thresholds):
        """指定ファイルの文ごと重要度テスト"""
        # 必要なモジュールを遅延インポート
        try:
            from system.library.pytest.sentence_transformers import client
        except ImportError:
            try:
                from system.library.clients.sentence_transformers import client
            except ImportError:
                pytest.fail("Sentence transformers client module not available. Start server with: python system/server/sentence_transformers_server.py")
        
        content = target_file.read_text(encoding='utf-8')
        threshold = importance_thresholds['sentence']
        
        sentence_analysis = client.calculate_sentence_importance(content)
        
        for i, result in enumerate(sentence_analysis):
            importance_score = result['importance']
            is_pass = client.evaluate_importance(importance_score, threshold)
            
            print(f"sentence_{i+1} importance={importance_score:.3f} {'PASS' if is_pass else 'FAIL'}")
            assert is_pass, f"sentence_{i+1} importance too low: {importance_score:.3f} < {threshold}"