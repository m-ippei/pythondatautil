# pythondatautil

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

```python
from pythondatautil import read_auto, write_auto

# ファイルの自動読み込み
"""tmp1.txt
Hi!
"""
data = read_auto("tmp1.txt")
print(data)  # ['Hi!']

# データ型から形式を判断して自動書き込み
out = write_auto([1, 2, 3])
print(out)  # tmp2.txt
"""tmp2.txt
1
2
3
"""
```

### 読み込み関数（`read_*`）

| 関数 | 説明 |
|---|---|
| `read_text(path, encoding="utf-8")` | テキストファイル → `str` |
| `read_csv(path, encoding="utf-8", delimiter=",")` | CSV → `list[list[str]]` |
| `read_tsv(path, encoding="utf-8")` | TSV → `list[list[str]]` |
| `read_json(path, encoding="utf-8")` | JSON → `dict` / `list` など |
| `read_pickle(path)` | Pickle → Pythonオブジェクト |
| `read_auto(path, encoding="utf-8")` | 拡張子・内容から自動判定 |

> `read_pickle` は信頼できないファイルを読み込むと任意コードが実行される危険があります。信頼できるファイルのみを扱ってください。

`read_auto` は `.txt` / `.csv` / `.tsv` / `.json` / `.pickle` に対応します。
`.txt` / `.csv` / `.tsv` は先頭行にタブがある場合 TSV、それ以外は CSV として読み込みます。
全行が1列以下の場合は1次元リストに変換します。

### 書き込み関数（`write_*`）

すべて書き出したファイルの `Path` を返します（`write_auto` で空データをスキップした場合は `None`）。

| 関数 | 説明 |
|---|---|
| `write_text(text, path=None, *, encoding="utf-8", newline=None)` | テキスト書き込み |
| `write_log(content, path=None, *, encoding="utf-8")` | ログ追記＋改行 |
| `write_list(items, path=None, *, encoding="utf-8", newline=None)` | 改行区切りリスト |
| `write_csv(rows, path=None, *, encoding="utf-8", lineterminator="\n")` | CSV書き込み |
| `write_tsv(rows, path=None, *, encoding="utf-8", lineterminator="\n")` | TSV書き込み |
| `write_dict(dic, path=None, *, encoding="utf-8")` | 辞書を整形してテキスト書き込み |
| `write_json(data, path=None, *, encoding="utf-8", indent=2, ensure_ascii=False)` | JSON書き込み |
| `write_pickle(data, path=None)` | Pickle書き込み |
| `write_auto(data, path=None, *, allow_empty=False, encoding="utf-8")` | データ型から自動判定 |

- `path` を省略（または空文字）すると、カレントディレクトリの `tmp<数字>` を確認して次の連番ファイル名に書き出します。
- `path` に拡張子が無い場合は、関数に応じた拡張子を付与します。
- `write_log` で `path=""` を指定した場合は `YYYYMMDD.txt` に追記します。
- 改行を LF 固定にしたい場合は `write_text(..., newline="\n")` / `write_list(..., newline="\n")` を指定します（CSV/TSV はデフォルトで LF）。

`write_auto` の判定：

- `str` → `write_text`
- 1次元の `list` / `tuple` / `set` → `write_list`（`set` はソート）
- 2次元の `list` → `write_tsv`
- `dict` → `write_json`
- 空データは `allow_empty=True` で `None` を返しスキップ、それ以外は `EmptyDataError`

### その他の関数

```python
from pythondatautil import date_yyyymmdd, now_iso, str_to_list

date_yyyymmdd()  # "20261226"
now_iso()  # "2026-12-26T00:00:00.000+09:00"
str_to_list("a,b\n1,2")  # [["a", "b"], ["1", "2"]]
```

### クリップボード（標準ライブラリのみ）

```python
from pythondatautil import read_clipboard, write_clipboard

write_clipboard("Hello")
print(read_clipboard())  # Hello
```

外部ライブラリは不要です。OSごとに以下を利用します。

- Windows: `ctypes`（Win32 API）
- macOS: `/usr/bin/pbcopy` / `/usr/bin/pbpaste`
- Linux: `wl-copy` / `wl-paste`（Wayland）、`xclip` / `xsel`（X11）、フォールバックとして `tkinter`

利用できない環境では `ClipboardUnavailableError` が発生します。
改行コードは読み取り時に `\n` へ正規化されます。

### 例外

- `PythondatautilError`: 基底クラス
- `DataFormatError`: 入力形式の不整合（`ValueError` を継承）
- `EmptyDataError`: 空データの書き出し（`ValueError` を継承）
- `UnsupportedFormatError`: 未対応の形式（`ValueError` を継承）
- `ClipboardUnavailableError`: クリップボード利用不可（`RuntimeError` を継承）

## TableUtil

テーブル形式の CSV/TSV ファイルで、ヘッダー名からインデックスを取得するユーティリティ。

```python
from pythondatautil import TableUtil

tu = TableUtil("table.csv")
tu.show_header()
# 0	order
# 1	fruit
# 2	price

tu.get_index("fruit")  # 1
tu.write_header()  # table_header.txt を書き出す
```

- `TableUtil(filepath, read_encoding="utf-8")`
- `show_header()`: ヘッダーのインデックスを表示
- `write_header(filename=None)`: ヘッダー情報を TSV で書き出す。省略時は元ファイルと同じ場所に `<元ファイル名>_header.txt`
- `get_index(key)`: キー名からインデックスを取得。存在しない・重複キーの場合は `KeyError`

## 旧バージョン（0.0.x）からの移行

`du` シングルトンは廃止しました。関数を直接 import してください。

| 旧 | 新 |
|---|---|
| `du.r_txt` | `read_text` |
| `du.r_csv` / `du.r_tsv` / `du.r_json` / `du.r_pickle` / `du.r_auto` | `read_csv` / `read_tsv` / `read_json` / `read_pickle` / `read_auto` |
| `du.w_txt` | `write_text` |
| `du.w_log` | `write_log` |
| `du.w_list` | `write_list`（`w_list_lf` は `newline="\n"`） |
| `du.w_csv` | `write_csv`（`w_csv_lf` は `lineterminator="\n"`、デフォルト） |
| `du.w_tsv` | `write_tsv`（同上） |
| `du.w_dict` | `write_dict` |
| `du.w_json` | `write_json` |
| `du.w_pickle` | `write_pickle` |
| `du.w_auto` | `write_auto`（`isNullable` → `allow_empty`） |
| `du.str_to_list` | `str_to_list`（`isSideTrim` → `strip`） |
| `du.yyyymmdd` / `du.now` | `date_yyyymmdd()` / `now_iso()` |
| `TableUtil.wirte_header` / `getIndex` | `write_header` / `get_index` |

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
