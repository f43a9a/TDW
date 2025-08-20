# ADR-0013: pytest品質検査システムの統合と実用化

## ステータス
採用済み（2025-08-18）

## 文脈

TDWシステムでは品質検査として複数のpytestベースのテストが存在していたが、以下の問題があった：

### 問題点
1. **使い勝手の悪さ**: 環境変数での設定が必要で直感的でない
2. **責任の混在**: 作品品質検査とシステム単体テストが同じ場所に配置
3. **古いデータの蓄積**: 利用されていない test_samples が保守コストを生成
4. **TDW哲学との不整合**: 実用性第一の原則に反する複雑さ

### 従来の問題あるアプローチ
```bash
# 環境変数設定が必要（複雑）
export TARGET_FILE=/path/to/file.yaml
export SCHEMA_FILE=/path/to/schema.yaml
pytest workspace/library/tests/schema_validation.py
```

## 決定

品質検査システムを「実用性第一」「責任分離」の原則で再設計する。

### 1. コマンドライン引数への移行

**理由**: 
- 直感的な操作性
- 1コマンドで完結
- ツールキット志向との整合

**実装**:
```bash
# 新しい使いやすい形式
pytest tests/schema_validation.py::TestSchemaValidation::test_target_file_validation \
  --target-file artifacts/characters/luna_restart.yaml \
  --schema schemas/novels/character_schema.yaml -v
```

### 2. 責任分離の明確化

**workspace/library/tests/**
- **目的**: 実際の作品（artifacts/）の品質検査
- **対象**: ユーザーが作成したコンテンツ
- **利用者**: 作品制作者

**system/tests/unit/**  
- **目的**: TDWシステム自体の品質保証
- **対象**: SchemaValidator、テキスト処理等のクラス
- **利用者**: TDW開発者

### 3. 古いテストデータの削除

**削除対象**:
- `workspace/library/schemas/test_samples/`
- `system/tests/fixtures/`

**理由**:
- 実際の利用がない
- 古いスキーマ基準（v1.0）で現在のスキーマ（v2.0）と不整合
- 保守コストの無駄

### 4. 品質検査カテゴリの整理

**名称統一**:
- `importance_quality.py` → `redundancy_quality.py`
- システム実装（analysis_redundancy.py）との整合性確保

## 影響

### 正の影響
1. **使いやすさ向上**: コマンドライン引数で直感的操作
2. **責任分離**: workspace=作品検査、system=システムテスト
3. **保守性向上**: 不要なファイル削除でシンプル化
4. **TDW哲学実践**: 実用性第一、需要駆動の徹底

### 統一されたコマンド体系
```bash
# スキーマ検証
pytest tests/schema_validation.py::TestSchemaValidation::test_target_file_validation \
  --target-file <ファイル> --schema <スキーマ>

# 文章品質検証（textlint）
pytest tests/textlint_quality.py::TestTextlintQuality::test_target_file_quality \
  --target-file <ファイル>

# 冗長性分析
pytest tests/redundancy_quality.py::TestRedundancy::test_target_file_full_text \
  --target-file <ファイル> --importance-full <閾値> ...

# 困惑度分析
pytest tests/perplexity_quality.py::TestPerplexity::test_target_file_full_text \
  --target-file <ファイル> --perplexity-full <閾値> ...
```

## 代替案

### 代替案1: 環境変数方式の継続
- **却下理由**: 使いにくく、TDWの実用性第一に反する

### 代替案2: test_samplesの更新
- **却下理由**: 実際の利用ケースがなく、保守コスト増大

### 代替案3: 設定ファイルベース
- **却下理由**: 複雑性増大、UNIX哲学に反する

## 実装詳細

### Phase 1: 基盤整備（完了）
1. ✅ 古いテストデータ削除
2. ✅ conftest.py にpytestオプション追加
3. ✅ schema_validation.py で動作確認

### Phase 2: 全体適用（完了）
4. ✅ 残りのテストファイル修正（textlint, redundancy, perplexity）
5. ✅ 責任分離の明確化
6. ✅ READMEにコマンド例追加

### Phase 3: 最適化（完了）
7. ✅ 非推奨機能の削除
8. ✅ importance → redundancy 名称変更
9. ✅ 古いテストデータの完全削除

## 関連する意思決定
- ADR-0002: UNIX philosophy test separation
- ADR-0008: Test architecture unification
- CLAUDE.md: 実用性第一、ツールキット志向

## 備考

この決定により、TDWの品質検査システムは：
- **実用的**: 実際の作品に対する品質保証
- **使いやすい**: 直感的なコマンドライン操作
- **明確**: 責任分離による理解しやすい構造
- **哲学に準拠**: TDWの実用性第一・ツールキット志向を実践

となり、真に価値のある品質検査ツールとして完成した。