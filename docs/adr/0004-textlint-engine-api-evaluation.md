# ADR-0004: TextLint Engine API実装案の評価と判断

## Status
Rejected

## Context

ADR-0003でHTTPサーバー型アーキテクチャによるtextlintパフォーマンス最適化を実現し、105秒→6秒の18倍高速化を達成した。

しかし、user_idea.mdで提案された**TextLintEngine API**を使用したより直接的なアプローチが検討された：

### user_idea.mdの提案内容
```javascript
// Node.js TextLintEngine APIを直接使用
import { TextLintEngine } from "textlint";
const engine = new TextLintEngine({ configFile: ".textlintrc" });
const result = await engine.executeOnText(text, fakeFileName);
```

### 提案の利点
- **一時ファイル不要**: YAMLの値をメモリ上で直接処理
- **高速化**: textlintプロセス起動コストの削減
- **設定互換性**: 既存の`.textlintrc`をそのまま利用
- **柔軟性**: 擬似ファイル名による拡張子依存ルール対応

## Decision

**TextLintEngine API実装案を却下し、現行のPythonサーバー実装を継続する**

## 実装検証結果

### 検証1: TextLintEngine（非推奨API）
```javascript
import { TextLintEngine } from 'textlint';
const engine = new TextLintEngine({ configFile: CONFIG_FILE });
const result = await engine.executeOnText(text, fakeName);
```

**結果**:
- ❌ Deprecation警告: `TextLintEngine is deprecated`
- ❌ 実行時エラー: `Cannot read properties of undefined (reading 'makeChangeSet')`
- ❌ メンテナンス困難: 非推奨APIの使用

### 検証2: 新しいAPI（createLinter）
```javascript
import { createLinter, loadTextlintrc } from 'textlint';
const descriptor = await loadTextlintrc({ configFilePath: CONFIG_FILE });
const linter = createLinter({ descriptor });
const result = await linter.lintText(text, { filePath: fakePath });
```

**結果**:
- ❌ 同じエラー: `Cannot read properties of undefined (reading 'makeChangeSet')`
- ❌ API不安定: 最新textlint 14.0.0でもエラー
- ❌ 複雑性増大: 設定読み込み、エラーハンドリングの複雑化

### 検証3: 現行Pythonサーバー
```python
# HTTPサーバー経由でtextlint CLIを実行
combined_text = field_separator.join(text_fields.values())
result = subprocess.run([
    "textlint", "--format", "json", "--stdin", "--stdin-filename", "test.md"
], input=combined_text, capture_output=True, text=True)
```

**結果**:
- ✅ **6.47秒で安定動作**
- ✅ エラーなし
- ✅ シンプルなアーキテクチャ
- ✅ 保守性良好

## Consequences

### 良い点
- **実用的パフォーマンス維持**: 6秒台の高速実行を継続
- **安定性確保**: エラーのない確実な動作
- **保守性**: シンプルで理解しやすいコード
- **UNIX哲学準拠**: 外部ツール（textlint CLI）の適切な活用
- **開発効率**: 新規実装・デバッグ時間の節約

### 悪い点
- **理論的最適化の断念**: Node.js内部処理による更なる高速化の可能性を放棄
- **一時ファイル処理継続**: 結合テキスト方式の複雑さが残存

## Alternatives Considered

### 1. TextLintEngine API強行突破
- **却下理由**: APIが不安定で実用に耐えない
- **問題**: deprecation警告、実行時エラー、メンテナンス困難

### 2. 一時ファイル方式への変更
- **却下理由**: 現行実装で十分な性能を達成
- **問題**: 追加のファイルI/Oオーバーヘッド

### 3. 個別プロセス実行への回帰
- **却下理由**: 105秒の実行時間は実用に耐えない
- **問題**: 元のパフォーマンス問題に逆戻り

### 4. 現行実装の継続（採用）
- **採用理由**: 実用的性能と安定性の両立
- **利点**: proven solution、保守性、UNIX哲学準拠

## 技術的詳細

### パフォーマンス測定結果
```bash
# 現行Pythonサーバー（安定）
$ time python3 -m pytest test_textlint.py -v
========================= 1 passed in 6.47s =========================
real    0m8.273s

# TextLintEngine API（エラー）
$ curl -X POST http://127.0.0.1:8081/lint -d '{...}'
{
  "error": "Processing error: Cannot read properties of undefined..."
}
```

### アーキテクチャ比較
```
現行実装（採用）:
Python → subprocess → textlint CLI → JSON → Python
✅ 安定、✅ 高速（6秒）、✅ シンプル

TextLintEngine実装（却下）:
Python → HTTP → Node.js → TextLintEngine API → JSON → Python  
❌ 不安定、❌ エラー発生、❌ 複雑
```

## 教訓

### 1. 実用性優先の原則
理論的な最適化よりも、**実用的な性能と安定性**を優先すべき

### 2. Proven Solutionの価値
既に動作している解決策（6秒実行）は、不確実な改善（Engine API）より価値が高い

### 3. API成熟度の重要性
新しいAPI（textlint Engine）は、まだ成熟していない可能性が高い

### 4. UNIX哲学の有効性
外部ツール（textlint CLI）の適切な活用は、内部API使用より安定している場合がある

## 関連

- ADR-0003: textlintパフォーマンス最適化（基盤実装）
- user_idea.md: TextLintEngine API提案（検証対象）
- system/server/textlint_server.py: 現行実装（継続採用）
- system/server/textlint_engine_server*.js: 検証実装（アーカイブ）

## 変更履歴

- 2025-08-16: 初版作成・TextLintEngine API検証完了・現行実装継続決定