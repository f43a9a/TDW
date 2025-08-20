"""テキストユーティリティのテスト"""


from system.library.utils.text_utils import extract_text_fields


class TestTextUtils:
    """テキストユーティリティ関数のテスト"""

    def test_extract_text_fields_simple(self) -> None:
        """単純な構造からテキストフィールドを抽出"""
        data = {
            "name": "田中太郎",
            "age": 30,
            "description": "エンジニア"
        }

        result = extract_text_fields(data)

        # 文字列のみが抽出される
        assert "name" in result
        assert result["name"] == "田中太郎"
        assert "description" in result
        assert result["description"] == "エンジニア"

        # 数値は抽出されない
        assert "age" not in result

    def test_extract_text_fields_nested(self) -> None:
        """ネストされた構造からテキストフィールドを抽出"""
        data = {
            "basic": {
                "name": "佐藤花子",
                "title": "看護師"
            },
            "details": {
                "bio": "医療に従事",
                "experience": 5
            }
        }

        result = extract_text_fields(data)

        # ネストされたパスで抽出
        assert "basic.name" in result
        assert result["basic.name"] == "佐藤花子"
        assert "basic.title" in result
        assert result["basic.title"] == "看護師"
        assert "details.bio" in result
        assert result["details.bio"] == "医療に従事"

        # 数値は抽出されない
        assert "details.experience" not in result

    def test_extract_text_fields_list(self) -> None:
        """リストを含む構造からテキストフィールドを抽出"""
        data = {
            "skills": ["Python", "JavaScript", "Go"],
            "projects": [
                {"name": "Project A", "status": "active"},
                {"name": "Project B", "status": "completed"}
            ]
        }

        result = extract_text_fields(data)

        # リストの要素も抽出
        assert "skills[0]" in result
        assert result["skills[0]"] == "Python"
        assert "skills[1]" in result
        assert result["skills[1]"] == "JavaScript"
        assert "skills[2]" in result
        assert result["skills[2]"] == "Go"

        # リスト内の辞書も処理
        assert "projects[0].name" in result
        assert result["projects[0].name"] == "Project A"
        assert "projects[0].status" in result
        assert result["projects[0].status"] == "active"

    def test_extract_text_fields_empty(self) -> None:
        """空のデータ構造の処理"""
        assert extract_text_fields({}) == {}
        assert extract_text_fields(None) == {}
        assert extract_text_fields([]) == {}

    def test_extract_text_fields_special_chars(self) -> None:
        """特殊文字を含むテキストの処理"""
        data = {
            "text1": "改行を\n含むテキスト",
            "text2": "タブを\t含むテキスト",
            "text3": "",  # 空文字列
            "text4": "   ",  # 空白のみ
        }

        result = extract_text_fields(data)

        # 特殊文字も保持される
        assert result["text1"] == "改行を\n含むテキスト"
        assert result["text2"] == "タブを\t含むテキスト"

        # 空文字列も抽出される（フィルタリングは呼び出し側の責任）
        assert "text3" in result
        assert result["text3"] == ""
        assert "text4" in result
        assert result["text4"] == "   "
