# Changelog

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
