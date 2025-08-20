# 要約機能技術仕様書

## システムアーキテクチャ

### 1. 全体構成

```
TDW Summarization Architecture

┌─────────────────────────────────────────────────────────┐
│                 CLI Layer                               │
│  ┌─────────────────┐  ┌─────────────────────────────┐   │
│  │ tdw-compress    │  │ tdw-extract                 │   │
│  │ (圧縮型要約)      │  │ (抽出型要約)                 │   │
│  └─────────────────┘  └─────────────────────────────┘   │
└─────────────────┬───────────────┬─────────────────────────┘
                  │               │
┌─────────────────▼───────────────▼─────────────────────────┐
│                Core Engine Layer                         │
│  ┌─────────────────┐  ┌─────────────────────────────────┐ │
│  │ AbstractiveSum  │  │ ExtractiveSummarizer           │ │
│  │ marizer         │  │ ├─ TFIDFSummarizer             │ │
│  │ ├─ OpenAISumm   │  │ ├─ TextRankSummarizer          │ │
│  │ ├─ ClaudeSumm   │  │ └─ BERTSummarizer              │ │
│  │ └─ LocalSumm    │  │                                 │ │
│  └─────────────────┘  └─────────────────────────────────┘ │
└─────────────────┬───────────────┬─────────────────────────┘
                  │               │
┌─────────────────▼───────────────▼─────────────────────────┐
│                Support Layer                             │
│  ┌─────────────────┐  ┌─────────────────────────────────┐ │
│  │ Text Processor  │  │ Quality Metrics                │ │
│  │ ├─ Tokenizer    │  │ ├─ ROUGE Calculator            │ │
│  │ ├─ Segmenter    │  │ ├─ Score Validator             │ │
│  │ └─ Normalizer   │  │ └─ Performance Monitor         │ │
│  └─────────────────┘  └─────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

### 2. 核となるコンポーネント

#### 2.1 BaseSummarizer（抽象基底クラス）
```python
from abc import ABC, abstractmethod
from typing import List, Dict, Any
from dataclasses import dataclass

@dataclass
class SummaryResult:
    text: str
    confidence: float
    processing_time: float
    metadata: Dict[str, Any]

class BaseSummarizer(ABC):
    """要約器の基底クラス - UNIX哲学に基づく設計"""
    
    @abstractmethod
    def summarize(self, text: str, **options) -> SummaryResult:
        """テキストを要約する"""
        pass
    
    @abstractmethod
    def validate_input(self, text: str) -> bool:
        """入力の妥当性を検証"""
        pass
```

#### 2.2 ディレクトリ構造
```
system/
├── summarizers/
│   ├── __init__.py
│   ├── base.py                    # BaseSummarizer
│   ├── extractive/
│   │   ├── __init__.py
│   │   ├── tfidf_summarizer.py
│   │   ├── textrank_summarizer.py
│   │   └── bert_summarizer.py
│   ├── abstractive/
│   │   ├── __init__.py
│   │   ├── openai_summarizer.py
│   │   ├── claude_summarizer.py
│   │   └── local_summarizer.py
│   └── utils/
│       ├── __init__.py
│       ├── text_processor.py
│       ├── quality_metrics.py
│       └── config_manager.py
└── cli/
    ├── __init__.py
    ├── compress.py               # tdw-compress コマンド
    ├── extract.py                # tdw-extract コマンド
    └── common.py                 # 共通機能
```

## 実装詳細

### 3. 抽出型要約の実装

#### 3.1 TF-IDF要約器
```python
from typing import List, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class TFIDFSummarizer(BaseSummarizer):
    """TF-IDFベースの抽出型要約器"""
    
    def __init__(self, language: str = "japanese"):
        self.language = language
        self.vectorizer = self._create_vectorizer()
    
    def summarize(self, text: str, num_sentences: int = 5, **options) -> SummaryResult:
        """TF-IDFで重要文を抽出"""
        start_time = time.time()
        
        # 1. 前処理
        sentences = self._segment_sentences(text)
        if len(sentences) <= num_sentences:
            return self._create_result(sentences, 1.0, time.time() - start_time)
        
        # 2. TF-IDF計算
        tfidf_matrix = self.vectorizer.fit_transform(sentences)
        
        # 3. 文の重要度計算
        scores = self._calculate_importance_scores(tfidf_matrix)
        
        # 4. 上位文選択
        top_indices = np.argsort(scores)[-num_sentences:][::-1]
        selected_sentences = [sentences[i] for i in sorted(top_indices)]
        
        # 5. 結果構築
        avg_score = np.mean([scores[i] for i in top_indices])
        processing_time = time.time() - start_time
        
        return self._create_result(
            selected_sentences, 
            avg_score, 
            processing_time,
            {"algorithm": "tfidf", "scores": scores.tolist()}
        )
```

#### 3.2 TextRank要約器
```python
import networkx as nx

class TextRankSummarizer(BaseSummarizer):
    """TextRankアルゴリズムベースの要約器"""
    
    def summarize(self, text: str, num_sentences: int = 5, **options) -> SummaryResult:
        """TextRankで重要文を抽出"""
        start_time = time.time()
        
        # 1. 文分割
        sentences = self._segment_sentences(text)
        
        # 2. 類似度グラフ構築
        similarity_matrix = self._build_similarity_matrix(sentences)
        
        # 3. TextRankスコア計算
        graph = nx.from_numpy_array(similarity_matrix)
        scores = nx.pagerank(graph)
        
        # 4. 上位文選択
        ranked_sentences = sorted(
            [(scores[i], i, sentences[i]) for i in range(len(sentences))],
            reverse=True
        )
        
        selected = ranked_sentences[:num_sentences]
        selected_sentences = [item[2] for item in sorted(selected, key=lambda x: x[1])]
        
        processing_time = time.time() - start_time
        avg_score = np.mean([item[0] for item in selected])
        
        return self._create_result(
            selected_sentences,
            avg_score,
            processing_time,
            {"algorithm": "textrank", "graph_nodes": len(sentences)}
        )
```

### 4. 圧縮型要約の実装

#### 4.1 OpenAI要約器
```python
import openai
from typing import Optional

class OpenAISummarizer(BaseSummarizer):
    """OpenAI GPT-4を使用した圧縮型要約器"""
    
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4"):
        self.client = openai.OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self.model = model
    
    def summarize(self, text: str, length: str = "medium", style: str = "formal", **options) -> SummaryResult:
        """GPT-4で圧縮型要約を生成"""
        start_time = time.time()
        
        # 1. プロンプト構築
        prompt = self._build_prompt(text, length, style)
        
        # 2. API呼び出し
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "あなたは専門的な要約作成者です。"},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self._get_max_tokens(length),
                temperature=0.3
            )
            
            summary_text = response.choices[0].message.content
            processing_time = time.time() - start_time
            
            return self._create_result(
                summary_text,
                0.9,  # API品質として高スコア
                processing_time,
                {
                    "model": self.model,
                    "tokens_used": response.usage.total_tokens,
                    "length_setting": length,
                    "style_setting": style
                }
            )
            
        except Exception as e:
            raise RuntimeError(f"OpenAI API error: {e}")
    
    def _build_prompt(self, text: str, length: str, style: str) -> str:
        """要約プロンプトを構築"""
        length_instructions = {
            "short": "元文書の10%程度の長さで",
            "medium": "元文書の20%程度の長さで", 
            "long": "元文書の30%程度の長さで"
        }
        
        style_instructions = {
            "formal": "敬語を使用し、正式な文体で",
            "casual": "親しみやすい口調で"
        }
        
        return f"""
以下の文書を{length_instructions[length]}{style_instructions[style]}要約してください。

【要約対象文書】
{text}

【要約結果】
"""
```

### 5. CLIインターフェース実装

#### 5.1 共通機能
```python
# system/cli/common.py
import argparse
import sys
import json
from typing import Any, Dict
from pathlib import Path

class CLIBase:
    """CLI共通機能の基底クラス"""
    
    def __init__(self):
        self.parser = self._create_parser()
    
    def run(self, args: List[str] = None) -> int:
        """CLIメイン実行"""
        try:
            parsed_args = self.parser.parse_args(args)
            result = self.execute(parsed_args)
            self._output_result(result, parsed_args)
            return 0
            
        except FileNotFoundError as e:
            print(f"Error: {e}", file=sys.stderr)
            return 2
        except Exception as e:
            print(f"Error: {e}", file=sys.stderr)
            return 1
    
    def _read_input(self, args) -> str:
        """入力テキストを読み込み"""
        if args.file:
            return Path(args.file).read_text(encoding='utf-8')
        else:
            return sys.stdin.read()
    
    def _output_result(self, result: SummaryResult, args) -> None:
        """結果を指定形式で出力"""
        if args.format == "json":
            print(json.dumps(self._to_json(result), ensure_ascii=False, indent=2))
        elif args.format == "markdown":
            print(self._to_markdown(result))
        else:
            print(result.text)
```

#### 5.2 抽出型要約CLI
```python
# system/cli/extract.py
from .common import CLIBase
from ..summarizers.extractive import TFIDFSummarizer, TextRankSummarizer

class ExtractCommand(CLIBase):
    """tdw-extract コマンド実装"""
    
    def _create_parser(self):
        parser = argparse.ArgumentParser(
            description="Extract important sentences from text",
            prog="tdw-extract"
        )
        parser.add_argument("file", nargs="?", help="Input file (default: stdin)")
        parser.add_argument("--sentences", "-n", type=int, default=5,
                          help="Number of sentences to extract")
        parser.add_argument("--algorithm", choices=["tfidf", "textrank"], 
                          default="tfidf", help="Extraction algorithm")
        parser.add_argument("--threshold", type=float, default=0.0,
                          help="Minimum importance threshold")
        parser.add_argument("--format", choices=["text", "json", "markdown"],
                          default="text", help="Output format")
        parser.add_argument("--show-scores", action="store_true",
                          help="Show importance scores")
        parser.add_argument("--verbose", action="store_true",
                          help="Verbose output")
        return parser
    
    def execute(self, args) -> SummaryResult:
        """抽出型要約を実行"""
        text = self._read_input(args)
        
        # 要約器選択
        if args.algorithm == "textrank":
            summarizer = TextRankSummarizer()
        else:
            summarizer = TFIDFSummarizer()
        
        # 要約実行
        return summarizer.summarize(
            text,
            num_sentences=args.sentences,
            threshold=args.threshold,
            show_scores=args.show_scores
        )

def main():
    """エントリーポイント"""
    cmd = ExtractCommand()
    sys.exit(cmd.run())

if __name__ == "__main__":
    main()
```

#### 5.3 圧縮型要約CLI
```python
# system/cli/compress.py
from .common import CLIBase
from ..summarizers.abstractive import OpenAISummarizer

class CompressCommand(CLIBase):
    """tdw-compress コマンド実装"""
    
    def _create_parser(self):
        parser = argparse.ArgumentParser(
            description="Generate abstractive summary of text",
            prog="tdw-compress"
        )
        parser.add_argument("file", nargs="?", help="Input file (default: stdin)")
        parser.add_argument("--length", choices=["short", "medium", "long"],
                          default="medium", help="Summary length")
        parser.add_argument("--style", choices=["formal", "casual"],
                          default="formal", help="Writing style")
        parser.add_argument("--format", choices=["text", "json", "markdown"],
                          default="text", help="Output format")
        parser.add_argument("--api-key", help="OpenAI API key")
        parser.add_argument("--model", default="gpt-4", help="Model to use")
        parser.add_argument("--verbose", action="store_true",
                          help="Verbose output")
        return parser
    
    def execute(self, args) -> SummaryResult:
        """圧縮型要約を実行"""
        text = self._read_input(args)
        
        summarizer = OpenAISummarizer(
            api_key=args.api_key,
            model=args.model
        )
        
        return summarizer.summarize(
            text,
            length=args.length,
            style=args.style
        )

def main():
    """エントリーポイント"""
    cmd = CompressCommand()
    sys.exit(cmd.run())

if __name__ == "__main__":
    main()
```

## パフォーマンス要件

### 6. 最適化戦略

#### 6.1 メモリ効率
- **ストリーミング処理**: 大容量ファイルの段階的読み込み
- **キャッシュ機能**: TF-IDF行列の再利用
- **ガベージコレクション**: 明示的なメモリ解放

#### 6.2 処理速度
- **並列処理**: 文分割・特徴抽出の並列化
- **アルゴリズム最適化**: NumPy/SciPyの活用
- **早期終了**: 閾値による処理短縮

#### 6.3 API効率
- **バッチ処理**: 複数要約の一括処理
- **レート制限**: API呼び出し頻度制御
- **エラー処理**: 指数バックオフによるリトライ

## 品質保証

### 7. テスト戦略

#### 7.1 単体テスト
```python
def test_tfidf_summarizer():
    summarizer = TFIDFSummarizer()
    text = "長いテストテキスト..."
    result = summarizer.summarize(text, num_sentences=3)
    
    assert len(result.text.split('.')) <= 3
    assert 0.0 <= result.confidence <= 1.0
    assert result.processing_time > 0
```

#### 7.2 統合テスト
```bash
# CLI統合テスト
echo "テストテキスト" | tdw-extract --sentences 2 --format json
tdw-compress test_document.md --length short --format markdown
```

#### 7.3 パフォーマンステスト
```python
def test_performance_requirements():
    large_text = "A" * 100000  # 100KB
    start_time = time.time()
    
    summarizer = TFIDFSummarizer()
    result = summarizer.summarize(large_text)
    
    processing_time = time.time() - start_time
    assert processing_time < 5.0  # 5秒以内
```

## 設定管理

### 8. 設定ファイル

#### 8.1 グローバル設定
```yaml
# ~/.tdw/config.yaml
summarization:
  default_algorithm: "tfidf"
  max_file_size: 52428800  # 50MB
  cache_enabled: true
  
api:
  openai:
    model: "gpt-4"
    max_tokens: 4000
    timeout: 30
  
output:
  default_format: "text"
  show_statistics: false
```

#### 8.2 プロジェクト設定
```yaml
# .tdw-config.yaml
summarization:
  extractive:
    algorithm: "textrank"
    sentences: 10
  abstractive:
    length: "medium"
    style: "formal"
```

---

**作成日**: 2025-08-17  
**作成者**: TDW Team  
**レビュー**: アーキテクチャ設計確定後