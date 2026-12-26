# Changelog

## Unreleased

- Windowsのクリップボード処理を `ctypes` から `tkinter` に変更
- MkDocs（Material + mkdocstrings）とGitHub Pages用の手動デプロイワークフローを追加
- READMEにドキュメントサイトへのリンクを追加

## 2.0.0

破壊的なAPI刷新。

### 変更

- ファイル読み込み関数を `Path` 必須に変更（`str` 指定時は `TypeError` で案内）
- 関数名を入出力が分かる名前に変更
  - `read_csv` → `read_csv_rows`
  - `read_tsv` → `read_tsv_rows`
  - `read_json` → `read_json_value`
  - `read_clipboard` → `read_clipboard_text`
  - `write_clipboard` → `write_clipboard_text`
- `str_to_list` を `parse_lines_to_list` と `parse_tsv_text_to_rows` に分割
- `write_lf` 系を復活し、改行指定オプションを廃止
  - `write_list_lf` / `write_csv_lf` / `write_tsv_lf`
  - `write_csv` / `write_tsv` のデフォルトはCRLF、`write_list` はOS改行
- 書き込み関数の戻り値を `None` に統一（パス省略時はtmp連番に書き出し）
- オプションを削減（`newline` / `lineterminator` / `delimiter` / `indent` / `ensure_ascii` 等を廃止）
- クリップボードのリスト・表対応を追加
  - `read_clipboard_lines` / `read_clipboard_rows`
  - `write_clipboard_lines` / `write_clipboard_rows`

### 削除

- `read_text` / `write_text`
- `read_pickle` / `write_pickle`
- `read_auto` / `write_auto`
- `write_dict` / `write_log`
- `date_yyyymmdd` / `now_iso`
- `EmptyDataError` / `UnsupportedFormatError`

## 1.0.0

破壊的な全面刷新。

### 変更

- シングルトン `du` / `DataUtil` を廃止し、モジュール直下の関数APIに変更
- 関数名を `r_*` → `read_*`、`w_*` → `write_*` に変更
  - `r_txt` → `read_text`（`write_txt` → `write_text`）
  - `r_auto` → `read_auto`、`w_auto` → `write_auto`
  - `w_list_lf` / `w_csv_lf` / `w_tsv_lf` を廃止し、`newline` / `lineterminator` 引数に統合
  - `str_to_list` の引数 `isSideTrim` → `strip`
  - `yyyymmdd` / `now` プロパティ → `date_yyyymmdd()` / `now_iso()` 関数
  - `TableUtil.wirte_header` → `write_header`、`getIndex` → `get_index`
- 例外クラスを追加（`PythondatautilError` とそのサブクラス）
- `pickle` のセキュリティ上の注意をドキュメントに追記
- 書き込み関数は書き出した `Path` を返すように変更
- `write_auto` の `isNullable` → `allow_empty` に改名し、`set` / `tuple` を正式対応
- クリップボード機能を追加（`read_clipboard` / `write_clipboard`、標準ライブラリのみ）
- Python 3.11 以上を必須に変更
- `pytest` / `ruff` / `pyright` を導入し、テストを追加
- 生成済みドキュメントHTMLを削除
