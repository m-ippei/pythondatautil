# pythondatautil

[ドキュメント](https://m-ippei.github.io/pythondatautil/)

Pythonのファイル処理を簡単にするためのライブラリ

## インストール

```console
python -m pip install pythondatautil
```

アップデート / アンインストール

```console
python -m pip install pythondatautil -U
python -m pip uninstall pythondatautil
```

- 対応 Python: 3.11 以上
- デフォルトの文字コード: UTF-8

## 使い方

### ファイル読み込み（`read_*`）

ファイルパスは **`pathlib.Path` のみ**受け付けます。`str` を渡すと `TypeError` になります。

```python
from pathlib import Path
from pythondatautil import read_csv_rows, read_json_value, read_tsv_rows

rows = read_csv_rows(Path("data.csv"))  # list[list[str]]
rows = read_tsv_rows(Path("data.tsv"))  # list[list[str]]
value = read_json_value(Path("data.json"))  # dict / list / スカラー
```

| 関数 | 説明 |
|---|---|
| `read_csv_rows(path, encoding="utf-8")` | CSV → `list[list[str]]` |
| `read_tsv_rows(path, encoding="utf-8")` | TSV → `list[list[str]]` |
| `read_json_value(path, encoding="utf-8")` | JSON → Pythonオブジェクト |

> 単純なテキスト読み込みは `Path.read_text(encoding="utf-8")` をそのまま利用してください。

### ファイル書き込み（`write_*`）

書き込み先 `path` は `pathlib.Path` を指定します。省略（`None`）すると、カレントディレクトリの `tmp<数字>` を確認して次の連番ファイルに書き出します。

```python
from pathlib import Path
from pythondatautil import write_csv, write_csv_lf, write_list, write_json

write_list(["a", "b"], Path("list.txt"))
write_csv([["a", "b"], [1, 2]], Path("data.csv"))  # CRLF（Excel向け）
write_csv_lf([["a", "b"], [1, 2]], Path("data.csv"))  # LF
write_json({"key": "値"}, Path("data.json"))

write_list(["a", "b"])  # tmp1.txt に書き出し
```

| 関数 | 説明 |
|---|---|
| `write_list(items, path=None, *, encoding="utf-8")` | 改行区切りリスト（OS改行） |
| `write_list_lf(items, path=None, *, encoding="utf-8")` | 改行区切りリスト（LF固定） |
| `write_csv(rows, path=None, *, encoding="utf-8")` | CSV（CRLF固定） |
| `write_csv_lf(rows, path=None, *, encoding="utf-8")` | CSV（LF固定） |
| `write_tsv(rows, path=None, *, encoding="utf-8")` | TSV（CRLF固定） |
| `write_tsv_lf(rows, path=None, *, encoding="utf-8")` | TSV（LF固定） |
| `write_json(data, path=None, *, encoding="utf-8")` | JSON（indent=2, ensure_ascii=False） |

- 拡張子が無い場合は関数に応じた拡張子を付与します。
- Excel用に CP932 で書き出す場合は `encoding="cp932"` を指定します。
- 書き込み関数の戻り値は `None` です。
- 文字列・タブ区切りテキストは `Path.write_text` や標準ライブラリでも扱えます。

### テキストとリストの変換

```python
from pythondatautil import parse_lines_to_list, parse_tsv_text_to_rows

parse_lines_to_list("a\nb\n\nc")  # ["a", "b", "c"]
parse_tsv_text_to_rows("a\tb\n1\t2")  # [["a", "b"], ["1", "2"]]
parse_tsv_text_to_rows('"a\nb"\tc')  # [["a\nb", "c"]]（セル内改行対応）
```

| 関数 | 説明 |
|---|---|
| `parse_lines_to_list(text)` | 改行区切り文字列 → 空行を除いた `list[str]` |
| `parse_tsv_text_to_rows(text)` | タブ区切りテキスト → `list[list[str]]` |

### クリップボード（標準ライブラリのみ）

```python
from pathlib import Path
from pythondatautil import (
    read_clipboard_lines,
    read_clipboard_rows,
    read_clipboard_text,
    write_clipboard_lines,
    write_clipboard_rows,
    write_clipboard_text,
    write_list_lf,
)

# クリップボードから読んでファイルに保存
lines = read_clipboard_lines()
write_list_lf(lines, Path("clipboard.txt"))

# Excelの表をクリップボードから2次元リストに取得
rows = read_clipboard_rows()

# リストを1列として、2次元リストを表としてExcelに貼り付け可能な形で保持
write_clipboard_lines(["a", "b", "c"])
write_clipboard_rows([["a", "b"], ["1", "2"]])

# テキストそのもの
text = read_clipboard_text()
write_clipboard_text("Hello")
```

| 関数 | 説明 |
|---|---|
| `read_clipboard_text()` | クリップボード → `str`（改行は `\n` に正規化） |
| `write_clipboard_text(text)` | 文字列 → クリップボード |
| `read_clipboard_lines()` | クリップボード → 1次元リスト（空行除去・前後空白除去） |
| `write_clipboard_lines(lines)` | 1次元リスト → クリップボード（Excelで1列として貼り付け可能） |
| `read_clipboard_rows()` | クリップボード → 2次元リスト（タブ区切り） |
| `write_clipboard_rows(rows)` | 2次元リスト → クリップボード（Excelで表として貼り付け可能） |

外部ライブラリは不要です。OSごとに以下を利用します。

- Windows: `tkinter`
- macOS: `/usr/bin/pbcopy` / `/usr/bin/pbpaste`
- Linux: `wl-copy` / `wl-paste`（Wayland）、`xclip` / `xsel`（X11）、フォールバックとして `tkinter`

利用できない環境では `ClipboardUnavailableError` が発生します。

### 例外

- `PythondatautilError`: 基底クラス
- `DataFormatError`: 入力形式の不整合（`ValueError` を継承）
- `ClipboardUnavailableError`: クリップボード利用不可（`RuntimeError` を継承）

## TableUtil

テーブル形式の CSV/TSV ファイルで、ヘッダー名からインデックスを取得するユーティリティ。

```python
from pathlib import Path
from pythondatautil import TableUtil

tu = TableUtil(Path("table.csv"))
tu.show_header()
# 0	order
# 1	fruit
# 2	price

tu.get_index("fruit")  # 1
tu.write_header()  # table_header.txt を書き出す
```

- `TableUtil(filepath: Path, encoding="utf-8")`
- `show_header()`: ヘッダーのインデックスを表示
- `write_header(filename: Path | None = None)`: ヘッダー情報を TSV で書き出す。省略時は元ファイルと同じ場所に `<元ファイル名>_header.txt`
- `get_index(key)`: キー名からインデックスを取得。存在しない・重複キーの場合は `KeyError`

## 旧バージョン（1.x）からの移行

| 旧（1.x） | 新（2.0） |
|---|---|
| `read_text` | `Path.read_text` を使用 |
| `write_text` | `Path.write_text` を使用 |
| `read_csv` / `read_tsv` | `read_csv_rows` / `read_tsv_rows` |
| `read_json` | `read_json_value` |
| `read_pickle` / `write_pickle` | 削除（標準ライブラリを使用） |
| `read_auto` / `write_auto` | 削除（明示的な関数を使用） |
| `write_dict` / `write_log` | 削除 |
| `date_yyyymmdd` / `now_iso` | 削除（`datetime` を使用） |
| `str_to_list` | `parse_lines_to_list` + `parse_tsv_text_to_rows` |
| `read_clipboard` / `write_clipboard` | `read_clipboard_text` / `write_clipboard_text` |
| `write_list` / `write_csv` / `write_tsv` の改行引数 | `_lf` 関数とデフォルト改行に分離 |
| `str` のパス指定 | `pathlib.Path` 必須（書き込みは `None` でtmp自動作成可） |

## 開発

```console
python -m pip install -e ".[dev]"

ruff check .
ruff format --check .
pyright
pytest --cov=pythondatautil --cov-report=term-missing
```

ビルド

```console
python -m build
```

## シェルコマンド一覧（GitHubからインストールする場合）

```console
python -m pip install git+https://github.com/m-ippei/pythondatautil.git
python -m pip install git+https://github.com/m-ippei/pythondatautil.git -U
python -m pip uninstall pythondatautil
```
