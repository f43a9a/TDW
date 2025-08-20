"""
テキスト圧縮ツールの計算手法設定

新しい圧縮手法を追加する場合は、COMPRESSION_METHODSに設定を追加してください。
"""

import atexit
import subprocess
import sys
import threading
import time
from pathlib import Path

# 必要なモジュールのインポート（遅延インポートで循環参照を回避）
def _get_compression_methods():
    """圧縮手法の設定を動的に取得"""
    import sys
    from pathlib import Path
    
    # パスを追加
    sys.path.append(str(Path(__file__).parent.parent.parent))
    
    from system.library.pytest.transformers.client import (
        calculate_sentence_perplexity,
        is_server_running as _is_transformers_server_running,
        DEFAULT_TRANSFORMERS_SERVER_URL
    )
    from system.library.pytest.sentence_transformers.client import (
        calculate_sentence_importance,
        is_server_running as _is_sentence_transformers_server_running,
        DEFAULT_IMPORTANCE_SERVER_URL
    )
    
    # デフォルト引数付きのラッパー関数
    def is_transformers_server_running():
        return _is_transformers_server_running(DEFAULT_TRANSFORMERS_SERVER_URL)
    
    def is_sentence_transformers_server_running():
        return _is_sentence_transformers_server_running(DEFAULT_IMPORTANCE_SERVER_URL)
    
    return {
        "perplexity": {
            "server_check": is_transformers_server_running,
            "calculate_func": calculate_sentence_perplexity,
            "score_key": "quality",
            "server_name": "transformers_server.py",
            "description": "パープレキシティベースの品質分析（0-1、高い方が良い）"
        },
        "redundancy": {
            "server_check": is_sentence_transformers_server_running,
            "calculate_func": calculate_sentence_importance,
            "score_key": "redundancy",
            "server_name": "sentence_transformers_server.py",
            "description": "非冗長性ベースの重要度分析（0-1、高い方が良い）"
        }
        # 将来の拡張例:
        # "consistency": {
        #     "server_check": is_consistency_server_running,
        #     "calculate_func": calculate_sentence_consistency,
        #     "score_key": "consistency",
        #     "server_name": "consistency_server.py",
        #     "description": "一貫性ベースの品質分析（0-1、高い方が良い）"
        # }
    }

# メイン設定辞書（遅延評価）
COMPRESSION_METHODS = None

def get_compression_methods():
    """圧縮手法設定を取得（初回アクセス時に初期化）"""
    global COMPRESSION_METHODS
    if COMPRESSION_METHODS is None:
        COMPRESSION_METHODS = _get_compression_methods()
    return COMPRESSION_METHODS

def get_available_methods():
    """利用可能な手法名のリストを取得"""
    return list(get_compression_methods().keys())

def get_method_config(method_name):
    """指定された手法の設定を取得"""
    methods = get_compression_methods()
    if method_name not in methods:
        available = list(methods.keys())
        raise ValueError(f"Unknown method: {method_name}. Available methods: {available}")
    return methods[method_name]


# サーバープロセス管理（textlintパターンを採用）
_server_processes = {}
_server_lock = threading.Lock()

def _start_server(server_name):
    """サーバーを起動する（textlintパターンベース）
    
    Args:
        server_name: サーバーファイル名（例: "transformers_server.py"）
        
    Returns:
        subprocess.Popen: 起動したサーバープロセス
        
    Raises:
        RuntimeError: サーバー起動に失敗した場合
    """
    # サーバーファイルのパス
    server_path = Path(__file__).parent.parent / "server" / server_name
    
    if not server_path.exists():
        raise RuntimeError(f"Server file not found: {server_path}")
    
    print(f"Starting server: {server_name}", file=sys.stderr)
    
    # バックグラウンドでサーバーを起動
    try:
        process = subprocess.Popen(
            [sys.executable, str(server_path)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        
        # 少し待ってからプロセスの状態を確認
        time.sleep(2)
        
        if process.poll() is not None:
            # プロセスが既に終了している場合
            stdout, stderr = process.communicate()
            raise RuntimeError(f"Server failed to start: {stderr.decode()}")
        
        print(f"Server started successfully: PID {process.pid}", file=sys.stderr)
        return process
        
    except Exception as e:
        raise RuntimeError(f"Failed to start server {server_name}: {e}")

def _shutdown_servers():
    """全サーバーを停止"""
    global _server_processes
    for server_name, process in _server_processes.items():
        if process and process.poll() is None:
            print(f"Shutting down server: {server_name}", file=sys.stderr)
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
    _server_processes.clear()

# プロセス終了時にサーバーを停止
atexit.register(_shutdown_servers)


def ensure_server_running(method_name):
    """サーバーが起動していることを確認し、必要に応じて起動する（textlintパターンベース）
    
    Args:
        method_name: 計算手法名
        
    Returns:
        bool: サーバーが利用可能かどうか
        
    Raises:
        RuntimeError: サーバー起動に失敗した場合
    """
    global _server_processes
    
    config = get_method_config(method_name)
    server_name = config["server_name"]
    
    with _server_lock:
        # 既存の外部サーバーをまず確認
        if config["server_check"]():
            return True
        
        # 管理中サーバーの確認
        if server_name in _server_processes:
            process = _server_processes[server_name]
            if process and process.poll() is None:
                # プロセスは動いているがHTTP接続を再確認
                time.sleep(1)
                if config["server_check"]():
                    return True
                else:
                    # プロセスは動いているがHTTP接続不可
                    process.terminate()
                    del _server_processes[server_name]
        
        # 新サーバー起動
        print(f"Server not running for method '{method_name}'. Starting server...", file=sys.stderr)
        
        try:
            process = _start_server(server_name)
            _server_processes[server_name] = process
            
            # HTTP接続確認（最大60秒待機、MLモデル読み込みに時間がかかるため）
            max_wait_time = 60
            for attempt in range(max_wait_time * 2):  # 0.5秒 × 120 = 60秒
                time.sleep(0.5)
                if config["server_check"]():
                    print(f"Server for '{method_name}' is now ready! (attempt {attempt + 1})", file=sys.stderr)
                    return True
                
                # プロセスが死んでいないかチェック
                if process.poll() is not None:
                    stdout, stderr = process.communicate()
                    del _server_processes[server_name]
                    raise RuntimeError(f"Server process died: {stderr.decode()}")
                
                # 進捗表示（10秒毎）
                if (attempt + 1) % 20 == 0:
                    elapsed = (attempt + 1) * 0.5
                    print(f"Still waiting for server to be ready... ({elapsed:.0f}s elapsed)", file=sys.stderr)
            
            # 60秒経ってもHTTP接続できない場合は失敗
            process.terminate()
            del _server_processes[server_name]
            raise RuntimeError(f"Server for '{method_name}' failed to become ready after {max_wait_time} seconds")
            
        except OSError as e:
            if "Address already in use" in str(e):
                # ポート競合の場合、外部サーバーが起動済みかを再確認
                time.sleep(1)
                if config["server_check"]():
                    print(f"Server for '{method_name}' detected running externally after port conflict", file=sys.stderr)
                    return True
                else:
                    raise RuntimeError(f"Port is in use but no server responds for '{method_name}': {e}") from e
            else:
                raise RuntimeError(f"Failed to start server for '{method_name}': {e}") from e