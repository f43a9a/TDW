"""作品品質検査用パープレキシティテスト

実際の作品ファイル（artifacts/）の品質検証

実行例:
python3 -m pytest workspace/library/tests/perplexity_quality.py \
    --target-file workspace/library/projects/001/test_overview.yaml \
    --perplexity-full 50.0 \
    --perplexity-paragraph 40.0 \
    --perplexity-sentence 30.0
"""

import pytest


class TestPerplexity:
    """作品品質検査用パープレキシティテスト"""
    
    def test_server_availability(self):
        """パープレキシティサーバーが利用可能かテスト"""
        # 必要なモジュールを遅延インポート
        try:
            from system.library.pytest.transformers import client
        except ImportError:
            try:
                from system.library.clients.transformers import client
            except ImportError:
                pytest.fail("Transformers client module not available. Start server with: python system/server/transformers_server.py")
        
        assert client.is_server_running("http://localhost:8081"), \
            "Perplexity server is not running. Start with: python system/server/transformers_server.py"
    
    def test_target_file_full_text(self, target_file, perplexity_thresholds):
        """指定ファイルの全体パープレキシティテスト"""
        # 必要なモジュールを遅延インポート
        try:
            from system.library.pytest.transformers import client
        except ImportError:
            try:
                from system.library.clients.transformers import client
            except ImportError:
                pytest.fail("Transformers client module not available. Start server with: python system/server/transformers_server.py")
        
        content = target_file.read_text(encoding='utf-8')
        threshold = perplexity_thresholds['full_text']
        
        perplexity = client.calculate_perplexity(content)
        is_pass = client.evaluate_perplexity(perplexity, threshold)
        
        print(f"full_text perplexity={perplexity:.1f} {'PASS' if is_pass else 'FAIL'}")
        assert is_pass, f"Text perplexity too high: {perplexity:.1f} > {threshold}"
    
    def test_target_file_by_paragraph(self, target_file, perplexity_thresholds):
        """指定ファイルのパラグラフごとパープレキシティテスト"""
        # 必要なモジュールを遅延インポート
        try:
            from system.library.pytest.transformers import client
        except ImportError:
            try:
                from system.library.clients.transformers import client
            except ImportError:
                pytest.fail("Transformers client module not available. Start server with: python system/server/transformers_server.py")
        
        try:
            from system.library.pytest import text_utils
        except ImportError:
            try:
                from system.library.utils import text_utils
            except ImportError:
                pytest.fail("Text utils module not available")
        
        content = target_file.read_text(encoding='utf-8')
        paragraphs = text_utils.extract_paragraphs(content)
        threshold = perplexity_thresholds['paragraph']
        
        for i, paragraph in enumerate(paragraphs):
            perplexity = client.calculate_perplexity(paragraph)
            is_pass = client.evaluate_perplexity(perplexity, threshold)
            
            print(f"paragraph_{i+1} perplexity={perplexity:.1f} {'PASS' if is_pass else 'FAIL'}")
            assert is_pass, f"paragraph_{i+1} perplexity too high: {perplexity:.1f} > {threshold}"
    
    def test_target_file_by_sentence(self, target_file, perplexity_thresholds):
        """指定ファイルの文ごとパープレキシティテスト"""
        # 必要なモジュールを遅延インポート
        try:
            from system.library.pytest.transformers import client
        except ImportError:
            try:
                from system.library.clients.transformers import client
            except ImportError:
                pytest.fail("Transformers client module not available. Start server with: python system/server/transformers_server.py")
        
        content = target_file.read_text(encoding='utf-8')
        threshold = perplexity_thresholds['sentence']
        
        sentences = client.calculate_sentence_perplexity(content)
        
        for i, result in enumerate(sentences):
            perplexity = result['perplexity']
            is_pass = client.evaluate_perplexity(perplexity, threshold)
            
            print(f"sentence_{i+1} perplexity={perplexity:.1f} {'PASS' if is_pass else 'FAIL'}")
            assert is_pass, f"sentence_{i+1} perplexity too high: {perplexity:.1f} > {threshold}"