#!/usr/bin/env python3
"""
テキスト解析サーバー
sentence-transformersを使用した汎用テキスト解析API
- 非冗長性分析 (/calculate)
- 類似度分析 (/similarity)
"""

import json
import logging
import time
import sys
import os
from flask import Flask, request, jsonify
from sentence_transformers import SentenceTransformer
import spacy
from typing import Dict, Any

# analysis_redundancy.pyとanalysis_similarity.pyをインポート
sys.path.append(os.path.join(os.path.dirname(__file__), '../library/clients/sentence_transformers'))
from analysis_redundancy import calculate_importance_analysis
from analysis_similarity import calculate_similarity_analysis

# 設定駆動は複雑すぎるので元のシンプルなパターンに戻す

# ログ設定
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# グローバル変数でモデルを保持（起動時間短縮）
sentence_model = None
spacy_model = None

def load_models():
    """sentence-transformers + spaCy + GiNZAモデルをロード"""
    global sentence_model, spacy_model
    
    logger.info("Loading models...")
    start_time = time.time()
    
    try:
        # 文分割モデル（spaCy + GiNZA）
        logger.info("Loading spaCy + GiNZA for sentence segmentation...")
        spacy_model = spacy.load("ja_core_news_sm")
        
        # sentence-transformersモデル（テキスト解析汎用）
        logger.info("Loading sentence-transformers...")
        sentence_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        
        load_time = time.time() - start_time
        logger.info(f"All models loaded successfully in {load_time:.2f} seconds")
        
    except Exception as e:
        logger.error(f"Failed to load models: {e}")
        raise

def calculate_redundancy(text: str) -> Dict[str, Any]:
    """テキストの非冗長性を計算（計算はanalysis_redundancyに委譲）"""
    if not sentence_model or not spacy_model:
        raise RuntimeError("Models not loaded")
    
    # 全ての計算をanalysis_redundancyに委譲
    return calculate_importance_analysis(text, sentence_model, spacy_model)

def calculate_similarity(text1: str, text2: str) -> Dict[str, Any]:
    """2つのテキストの類似度を計算（計算はanalysis_similarityに委譲）"""
    if not sentence_model or not spacy_model:
        raise RuntimeError("Models not loaded")
    
    # 全ての計算をanalysis_similarityに委譲
    return calculate_similarity_analysis(text1, text2, sentence_model, spacy_model)

@app.route('/health', methods=['GET'])
def health_check():
    """ヘルスチェックエンドポイント"""
    return jsonify({
        "status": "healthy",
        "sentence_model_loaded": sentence_model is not None,
        "spacy_model_loaded": spacy_model is not None,
        "all_models_ready": all([sentence_model, spacy_model])
    })

@app.route('/calculate', methods=['POST'])
def calculate():
    """非冗長性分析エンドポイント"""
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({"error": "Missing 'text' field"}), 400
        
        text = data['text']
        if not text.strip():
            return jsonify({"error": "Empty text"}), 400
        
        start_time = time.time()
        result = calculate_redundancy(text)
        processing_time = time.time() - start_time
        
        result["processing_time"] = processing_time
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error calculating redundancy: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/similarity', methods=['POST'])
def similarity():
    """類似度分析エンドポイント"""
    try:
        data = request.get_json()
        if not data or 'text1' not in data or 'text2' not in data:
            return jsonify({"error": "Missing 'text1' or 'text2' field"}), 400
        
        text1 = data['text1']
        text2 = data['text2']
        
        if not text1.strip() or not text2.strip():
            return jsonify({"error": "Both texts must be non-empty"}), 400
        
        start_time = time.time()
        result = calculate_similarity(text1, text2)
        processing_time = time.time() - start_time
        
        result["processing_time"] = processing_time
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error calculating similarity: {e}")
        return jsonify({"error": str(e)}), 500

def main():
    """サーバー起動"""
    logger.info("Starting non-redundancy analysis server...")
    
    # モデルロード
    load_models()
    
    # サーバー起動（ポート8084で起動して衝突を避ける）
    app.run(
        host='localhost',
        port=8084,
        debug=False,
        threaded=True
    )

if __name__ == "__main__":
    main()