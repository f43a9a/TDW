#!/usr/bin/env python3
"""
パープレキシティ計測サーバー
最小実装版 - rinna/japanese-gpt2-mediumを使用
"""

import json
import logging
import os
import sys
from flask import Flask, request, jsonify
from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
import time
from typing import Dict, Any

# ログ設定
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# グローバル変数でモデルを保持（起動時間短縮）
model = None
tokenizer = None

def load_model():
    """モデルとトークナイザーをロード"""
    global model, tokenizer
    
    logger.info("Loading rinna/japanese-gpt2-medium...")
    start_time = time.time()
    
    try:
        model_name = "rinna/japanese-gpt2-medium"
        tokenizer = AutoTokenizer.from_pretrained(model_name)
        model = AutoModelForCausalLM.from_pretrained(model_name)
        model.eval()
        
        # パディングトークンの設定
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
            
        load_time = time.time() - start_time
        logger.info(f"Model loaded successfully in {load_time:.2f} seconds")
        
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        raise

# analysis_perplexity.pyをインポート
sys.path.append(os.path.join(os.path.dirname(__file__), '../library/pytest/transformers'))
sys.path.append(os.path.join(os.path.dirname(__file__), '../library/clients/transformers'))
sys.path.append(os.path.join(os.path.dirname(__file__), '../library/utils'))
from analysis_perplexity import calculate_perplexity_analysis

def calculate_perplexity(text: str) -> float:
    """テキストのパープレキシティを計算（計算はanalysis_perplexityに委譲）"""
    if not model or not tokenizer:
        raise RuntimeError("Model not loaded")
    
    # 全ての計算をanalysis_perplexityに委譲
    result = calculate_perplexity_analysis(text, model, tokenizer)
    return result["average_perplexity"]

@app.route('/health', methods=['GET'])
def health_check():
    """ヘルスチェックエンドポイント"""
    return jsonify({
        "status": "healthy",
        "model_loaded": model is not None
    })

@app.route('/calculate', methods=['POST'])
def calculate():
    """パープレキシティ計算エンドポイント"""
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({"error": "Missing 'text' field"}), 400
        
        text = data['text']
        if not text.strip():
            return jsonify({"error": "Empty text"}), 400
        
        start_time = time.time()
        perplexity = calculate_perplexity(text)
        processing_time = time.time() - start_time
        
        return jsonify({
            "perplexity": perplexity,
            "processing_time": processing_time,
            "text_length": len(text)
        })
        
    except Exception as e:
        logger.error(f"Error calculating perplexity: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/calculate_sentences', methods=['POST'])
def calculate_sentences():
    """文単位パープレキシティ分析エンドポイント"""
    try:
        data = request.get_json()
        if not data or 'text' not in data:
            return jsonify({"error": "Missing 'text' field"}), 400
        
        text = data['text']
        if not text.strip():
            return jsonify({"error": "Empty text"}), 400
        
        start_time = time.time()
        result = calculate_perplexity_analysis(text, model, tokenizer)
        processing_time = time.time() - start_time
        
        result["processing_time"] = processing_time
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error calculating sentence perplexity: {e}")
        return jsonify({"error": str(e)}), 500

def main():
    """サーバー起動"""
    logger.info("Starting perplexity server...")
    
    # モデルロード
    load_model()
    
    # サーバー起動
    app.run(
        host='localhost',
        port=8081,
        debug=False,
        threaded=True
    )

if __name__ == "__main__":
    main()