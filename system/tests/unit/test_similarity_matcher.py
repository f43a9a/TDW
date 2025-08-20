"""similarity_matcherモジュールの単体テスト"""

from unittest.mock import Mock, patch
import pytest
from pathlib import Path
import sys

# extractorsモジュールをインポート
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from system.extractors.similarity_matcher import (
    check_similarity_server,
    calculate_text_similarity,
    find_similar_sentences,
    find_best_matches,
    select_best_match_per_field,
    calculate_overall_match_quality
)


class TestSimilarityMatcher:
    """類似度マッチングのテスト"""

    @patch('system.extractors.similarity_matcher.is_server_running')
    def test_check_similarity_server(self, mock_is_running) -> None:
        """類似度サーバーの動作確認"""
        mock_is_running.return_value = True
        assert check_similarity_server() is True
        
        mock_is_running.return_value = False
        assert check_similarity_server() is False

    @patch('system.extractors.similarity_matcher.is_server_running')
    @patch('system.extractors.similarity_matcher.calculate_similarity')
    def test_calculate_text_similarity_success(self, mock_calc_sim, mock_is_running) -> None:
        """テキスト類似度計算成功"""
        mock_is_running.return_value = True
        mock_calc_sim.return_value = {"similarity": 0.8}
        
        result = calculate_text_similarity("text1", "text2")
        
        assert result == 0.8
        mock_calc_sim.assert_called_once_with("text1", "text2")

    def test_calculate_text_similarity_empty_text(self) -> None:
        """空テキストの場合ValueError"""
        with pytest.raises(ValueError, match="Both texts must be non-empty"):
            calculate_text_similarity("", "text2")
        
        with pytest.raises(ValueError, match="Both texts must be non-empty"):
            calculate_text_similarity("text1", "  ")

    @patch('system.extractors.similarity_matcher.is_server_running')
    def test_calculate_text_similarity_server_not_running(self, mock_is_running) -> None:
        """サーバー未起動の場合RuntimeError"""
        mock_is_running.return_value = False
        
        with pytest.raises(RuntimeError, match="sentence_transformers_server is not running"):
            calculate_text_similarity("text1", "text2")

    @patch('system.extractors.similarity_matcher.calculate_text_similarity')
    @patch('system.extractors.similarity_matcher.is_server_running')
    def test_find_similar_sentences(self, mock_is_running, mock_calc_sim) -> None:
        """類似文検索"""
        mock_is_running.return_value = True
        mock_calc_sim.side_effect = [0.8, 0.4, 0.7]  # 3つの文の類似度
        
        reference_text = "これは参照テキストです"
        candidate_sentences = ["文1", "文2", "文3"]
        threshold = 0.6
        
        result = find_similar_sentences(reference_text, candidate_sentences, threshold)
        
        # 閾値0.6以上のものは文1(0.8)と文3(0.7)
        assert len(result) == 2
        assert result[0]["sentence"] == "文1"
        assert result[0]["similarity"] == 0.8
        assert result[0]["index"] == 0
        assert result[1]["sentence"] == "文3"
        assert result[1]["similarity"] == 0.7
        assert result[1]["index"] == 2

    def test_find_similar_sentences_empty_reference(self) -> None:
        """空の参照テキストの場合ValueError"""
        with pytest.raises(ValueError, match="Reference text cannot be empty"):
            find_similar_sentences("", ["文1", "文2"])

    def test_find_similar_sentences_empty_candidates(self) -> None:
        """空の候補文リストの場合空リスト"""
        result = find_similar_sentences("参照テキスト", [])
        assert result == []

    @patch('system.extractors.similarity_matcher.find_similar_sentences')
    @patch('system.extractors.similarity_matcher.is_server_running')
    def test_find_best_matches(self, mock_is_running, mock_find_similar) -> None:
        """最適マッチング検索"""
        mock_is_running.return_value = True
        
        # find_similar_sentencesのモック結果
        mock_find_similar.return_value = [
            {"sentence": "マッチした文", "similarity": 0.8, "index": 0}
        ]
        
        document_sentences = ["文1", "文2", "文3"]
        schema_examples = {
            "field1": ["例1", "例2"],
            "field2": ["例3"]
        }
        
        result = find_best_matches(document_sentences, schema_examples)
        
        assert "field1" in result
        assert "field2" in result
        assert len(result["field1"]) > 0
        assert result["field1"][0]["field_name"] == "field1"
        assert result["field1"][0]["matched_sentence"] == "マッチした文"
        assert result["field1"][0]["similarity"] == 0.8

    def test_find_best_matches_empty_inputs(self) -> None:
        """空入力の場合ValueError"""
        with pytest.raises(ValueError, match="Document sentences cannot be empty"):
            find_best_matches([], {"field1": ["例1"]})
        
        with pytest.raises(ValueError, match="Schema examples cannot be empty"):
            find_best_matches(["文1"], {})

    def test_select_best_match_per_field(self) -> None:
        """フィールドごとの最良マッチ選択"""
        field_matches = {
            "field1": [
                {"similarity": 0.7, "matched_sentence": "文1"},
                {"similarity": 0.9, "matched_sentence": "文2"},
                {"similarity": 0.6, "matched_sentence": "文3"}
            ],
            "field2": [
                {"similarity": 0.8, "matched_sentence": "文4"}
            ]
        }
        
        result = select_best_match_per_field(field_matches)
        
        assert result["field1"]["similarity"] == 0.9
        assert result["field1"]["matched_sentence"] == "文2"
        assert result["field2"]["similarity"] == 0.8
        assert result["field2"]["matched_sentence"] == "文4"

    def test_select_best_match_per_field_empty_matches(self) -> None:
        """空マッチの場合"""
        field_matches = {
            "field1": [],
            "field2": [{"similarity": 0.8, "matched_sentence": "文1"}]
        }
        
        result = select_best_match_per_field(field_matches)
        
        assert "field1" not in result
        assert "field2" in result

    def test_calculate_overall_match_quality(self) -> None:
        """全体マッチ品質計算"""
        field_matches = {
            "field1": [
                {"similarity": 0.8},
                {"similarity": 0.7}
            ],
            "field2": [
                {"similarity": 0.9}
            ],
            "field3": []  # マッチなし
        }
        
        result = calculate_overall_match_quality(field_matches)
        
        # field1(0.8), field2(0.9)の平均 = 0.85
        assert abs(result["average_similarity"] - 0.85) < 0.001
        # 3フィールド中2フィールドにマッチ = 2/3 ≈ 0.67
        assert abs(result["coverage_ratio"] - (2/3)) < 0.01

    def test_calculate_overall_match_quality_empty(self) -> None:
        """空マッチの品質計算"""
        result = calculate_overall_match_quality({})
        
        assert result["average_similarity"] == 0.0
        assert result["coverage_ratio"] == 0.0

    def test_calculate_overall_match_quality_no_matches(self) -> None:
        """マッチなしの品質計算"""
        field_matches = {
            "field1": [],
            "field2": []
        }
        
        result = calculate_overall_match_quality(field_matches)
        
        assert result["average_similarity"] == 0.0
        assert result["coverage_ratio"] == 0.0