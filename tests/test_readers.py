from pathlib import Path

from pythondatautil import read_csv_rows, read_json_value, read_tsv_rows


# CSV を 2 次元リストとして読み込めること、引用符内のカンマが区切りにならないことを確認する
def test_read_csv_rows(tmp_path: Path) -> None:
    path = tmp_path / "sample.csv"
    path.write_text('a,b\n"x,y",z\n', encoding="utf-8", newline="\n")
    assert read_csv_rows(path) == [["a", "b"], ["x,y", "z"]]


# 文字コードを指定して日本語（CP932）の CSV を読み込めることを確認する
def test_read_csv_rows_cp932(tmp_path: Path) -> None:
    path = tmp_path / "sample.csv"
    path.write_text("名前,年齢\n太郎,20\n", encoding="cp932", newline="\n")
    assert read_csv_rows(path, encoding="cp932") == [
        ["名前", "年齢"],
        ["太郎", "20"],
    ]


# タブ区切りの TSV を 2 次元リストとして読み込めることを確認する
def test_read_tsv_rows(tmp_path: Path) -> None:
    path = tmp_path / "sample.tsv"
    path.write_text("a\tb\n1\t2\n", encoding="utf-8", newline="\n")
    assert read_tsv_rows(path) == [["a", "b"], ["1", "2"]]


# JSON ファイルを読み込み、辞書やリスト・日本語を含む値が復元されることを確認する
def test_read_json_value(tmp_path: Path) -> None:
    path = tmp_path / "sample.json"
    path.write_text('{"key": "値", "items": [1, 2]}', encoding="utf-8")
    assert read_json_value(path) == {"key": "値", "items": [1, 2]}
