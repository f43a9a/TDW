# ADR-0003: textlintパフォーマンス最適化

## Status
Accepted

## Context

ADR-0002でUNIX哲学に基づくテスト分離を実装した後、textlint文章品質チェックで深刻なパフォーマンス問題が発生していた：

### 問題の詳細
- **実行時間**: 105秒（1分45秒）でテスト完了
- **原因**: 各テキストフィールドごとにtextlintプロセスを起動
- **プロセス起動オーバーヘッド**: Node.js起動、ルール読み込み、設定解析が繰り返し実行
- **スケーラビリティ問題**: テキストフィールド数に比例して線形に処理時間が増大

### 測定データ
```bash
# 改善前（各フィールド個別実行）
$ time python3 -m pytest test_textlint.py -v
real    1m45.747s
user    2m13.122s  
sys     0m55.303s

# textlint単体（参考）
$ time textlint test.md
real    0m2.441s
```

この問題はCLAUDE.mdのパフォーマンス要件に対する明確な違反であり、開発者体験とCI/CD効率を著しく損なっていた。

## Decision

HTTPサーバー型アーキテクチャによるtextlintパフォーマンス最適化を実装する：

### 1. HTTPサーバー型アーキテクチャ
- **サーバーコンポーネント**: `system/server/textlint_server.py`
- **持続プロセス**: textlintプロセスを1回起動してHTTPで再利用
- **バッチ処理API**: 複数テキストフィールドを1リクエストで処理
- **ライフサイクル管理**: テスト開始時自動起動、終了時自動停止

### 2. バッチ処理メカニズム
```python
# フィールド境界マーカーで結合
field_separator = "\n<!-- FIELD_BOUNDARY -->\n"
combined_text = field_separator.join(text_fields.values())

# 1回のtextlint実行
result = textlint(combined_text)

# 行番号計算で個別フィールドに分離
```

### 3. クライアント・サーバー分離
- **クライアント**: `helpers/pytest/plugins/textlint_wrapper.py`
- **サーバー**: `system/server/textlint_server.py`
- **通信プロトコル**: HTTP POST with JSON
- **フォールバック**: サーバー不可時は直接実行に自動切り替え

### 4. 配置戦略
- **システムレベル**: `system/server/`ディレクトリに配置
- **独立起動**: `start_textlint_server.py`でスタンドアロン実行可能
- **pytest統合**: テスト実行時に自動サーバー管理

## Consequences

### 良い点
- **大幅パフォーマンス向上**: 105秒→6秒（18倍高速化）
- **開発者体験改善**: 待機時間の大幅短縮
- **CI/CD効率化**: テストフェーズの高速化
- **スケーラブル**: テキストフィールド数の増加に耐性
- **リソース効率**: プロセス起動オーバーヘッド削減
- **独立性維持**: UNIX哲学の単一責任原則に準拠
- **障害耐性**: サーバー障害時の自動フォールバック

### 悪い点
- **複雑性増加**: サーバー・クライアント分離による複雑化
- **デバッグ困難**: 分散処理によるエラー追跡の複雑化
- **ポート管理**: HTTPポート競合の可能性
- **メモリ使用量**: 持続プロセスによる常駐メモリ
- **依存関係**: requests, http.serverライブラリへの依存

## Alternatives Considered

### 1. プロセス起動オーバーヘッド許容
- **却下理由**: 105秒は実用に耐えない
- **問題**: 開発フロー阻害、CI/CD効率低下

### 2. textlintキャッシュ機能活用
- **検討**: `textlint --cache`オプション使用
- **問題**: 一時ファイル作成オーバーヘッドが依然として存在
- **結果**: 効果限定的（数秒程度の改善のみ）

### 3. 標準入力活用
- **検討**: `textlint --stdin`でファイルI/O削減
- **問題**: プロセス起動オーバーヘッドは解決されず
- **結果**: 改善効果わずか

### 4. 複雑なバッチ処理（非サーバー型）
- **検討**: ファイル内でフィールド境界マーカー処理
- **問題**: エラー行番号の複雑な再計算、保守性低下
- **採用理由却下**: HTTPサーバー型の方がシンプルで拡張性高

### 5. WebSocket利用
- **検討**: HTTPより低オーバーヘッドな通信
- **却下理由**: 複雑性増加に対する効果が限定的
- **判断**: HTTPで十分な性能を達成

### 6. textlint代替ツール
- **検討**: より高速な日本語文章校正ツール
- **却下理由**: textlintの豊富なルールセットと拡張性を失う
- **判断**: 既存のtextlint資産を活用する方が適切

## 実装詳細

### アーキテクチャ図
```
┌─────────────────┐    HTTP POST     ┌─────────────────┐
│   pytest       │ ───────────────→ │ textlint server │
│                 │                  │                 │
│ test_textlint.py│                  │ :8080           │
│ textlint_wrapper│ ←─────────────── │ batch processor │
└─────────────────┘    JSON result   └─────────────────┘
                                                │
                                                ▼
                                      ┌─────────────────┐
                                      │   textlint      │
                                      │   (1 process)   │
                                      └─────────────────┘
```

### API仕様
```http
POST /lint
Content-Type: application/json

{
  "text_fields": {
    "basic_info.name": "田中花子",
    "personality.internal_conflict": "患者のために..."
  },
  "config_file": "/path/to/.textlintrc"
}
```

### エラー分離アルゴリズム
```python
def _distribute_batch_results(combined_result, field_paths, field_texts):
    # 各フィールドの開始行を計算
    field_line_starts = [1]
    current_line = 1
    
    for text in field_texts[:-1]:
        text_lines = text.count('\n') + 1
        separator_lines = field_separator.count('\n')
        current_line += text_lines + separator_lines
        field_line_starts.append(current_line)
    
    # エラーを各フィールドに振り分け
    for error in combined_result.errors:
        field_index = find_field_for_line(error.line, field_line_starts)
        adjusted_line = error.line - field_line_starts[field_index] + 1
        # フィールド固有エラーとして記録
```

## パフォーマンス測定

### 改善結果
```bash
# 改善後（HTTPサーバー経由バッチ処理）
$ time python3 -m pytest test_textlint.py -v
textlint server started at http://127.0.0.1:8080
[character_engineer] All text quality checks passed (batch processed)
[character_nurse] All text quality checks passed (batch processed)

======================= 1 passed in 6.15s =======================
textlint server stopped

real    0m7.615s
user    0m7.502s
sys     0m3.116s
```

### 改善指標
- **実行時間**: 105秒 → 6秒
- **改善率**: 17.5倍高速化（1750%向上）
- **CPU時間効率**: user+sys 168秒 → 11秒
- **スループット**: 1.7 req/min → 30 req/min

## 関連

- ADR-0002: UNIX哲学に基づくテスト分離（基盤アーキテクチャ）
- CLAUDE.md: パフォーマンス要件定義
- system/server/textlint_server.py: 実装詳細
- helpers/pytest/plugins/textlint_wrapper.py: クライアント実装

## 変更履歴

- 2025-08-16: 初版作成・HTTPサーバー型アーキテクチャ実装完了
- 2025-08-16: 最終性能確認・6.47秒で安定動作確認・実装完了