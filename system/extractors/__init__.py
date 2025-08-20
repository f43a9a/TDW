"""抽出型要約システム

TDWの抽出型要約システムは、既存ドキュメントからスキーマのexampleと類似した部分を抽出し、
スキーマフィールドを自動充填するツールキットです。

主要モジュール:
- schema_parser: スキーマからexample抽出
- document_analyzer: 文書解析・文分割
- similarity_matcher: 類似度マッチング
- schema_populator: スキーマ充填・出力
- extractor: メイン実行ファイル
"""

__version__ = "1.0.0"
