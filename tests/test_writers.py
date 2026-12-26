import os
from pathlib import Path

import pytest

from pythondatautil import (
    read_csv_rows,
    read_json_value,
    read_tsv_rows,
    write_csv,
    write_csv_lf,
    write_json,
    write_list,
    write_list_lf,
    write_tsv,
    write_tsv_lf,
)


# write_list が OS 既定の改行コードで各行を書き出し、None を返すことを確認する
def test_write_list_default_newline(tmp_path: Path) -> None:
    path = tmp_path / "list.txt"
    result = write_list([1, "two", 3], path)
    assert result is None
    expected = f"1{os.linesep}two{os.linesep}3{os.linesep}".encode()
    assert path.read_bytes() == expected


# write_list_lf が常に LF 改行で書き出し、None を返すことを確認する
def test_write_list_lf(tmp_path: Path) -> None:
    path = tmp_path / "list.txt"
    result = write_list_lf([1, "two", 3], path)
    assert result is None
    assert path.read_bytes() == b"1\ntwo\n3\n"


# 拡張子なしのパスを渡した場合に .txt が自動で補われることを確認する
def test_write_list_appends_default_extension(tmp_path: Path) -> None:
    path = tmp_path / "note"
    write_list(["a"], path)
    assert (tmp_path / "note.txt").read_text(encoding="utf-8") == "a\n"


# 親ディレクトリが存在しない場合は FileNotFoundError になることを確認する
def test_write_list_missing_parent(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        write_list(["x"], tmp_path / "missing" / "out.txt")


# 出力先にディレクトリを指定した場合は IsADirectoryError になることを確認する
def test_write_list_directory(tmp_path: Path) -> None:
    with pytest.raises(IsADirectoryError):
        write_list(["x"], tmp_path)


# パス省略時の自動連番が既存ファイルの番号から続き（最大値 + 1）になることを確認する
def test_tmp_numbering(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "tmp1.txt").write_text("a", encoding="utf-8")
    (tmp_path / "tmp3.txt").write_text("b", encoding="utf-8")
    (tmp_path / "tmp10.txt").write_text("c", encoding="utf-8")
    (tmp_path / "mytmp99.txt").write_text("d", encoding="utf-8")

    write_list(["new"])
    result = Path("tmp11.txt")
    assert result.exists()
    assert result.read_text(encoding="utf-8") == "new\n"


# パス省略で連続して書き込むと tmp1.txt, tmp2.txt ... と連番で作成されることを確認する
def test_tmp_creates_sequential_files(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    write_list_lf(["x"])
    write_list_lf(["y"])
    assert Path("tmp1.txt").read_bytes() == b"x\n"
    assert Path("tmp2.txt").read_bytes() == b"y\n"


# write_csv が既定で CRLF 改行の .csv を書き出し、読み戻しても同じ内容になることを確認する
def test_write_csv_default_crlf(tmp_path: Path) -> None:
    path = tmp_path / "sample"
    result = write_csv([["a", "b"], [1, 2]], path)
    assert result is None
    output = tmp_path / "sample.csv"
    assert output.read_bytes() == b"a,b\r\n1,2\r\n"
    assert read_csv_rows(output) == [["a", "b"], ["1", "2"]]


# write_csv_lf が LF 改行で CSV を書き出すことを確認する
def test_write_csv_lf(tmp_path: Path) -> None:
    path = tmp_path / "sample.csv"
    write_csv_lf([["a", "b"], [1, 2]], path)
    assert path.read_bytes() == b"a,b\n1,2\n"


# 文字コードを指定すると CP932 でエンコードされ、同じ文字コードで読み戻せることを確認する
def test_write_csv_cp932(tmp_path: Path) -> None:
    path = tmp_path / "sample.csv"
    write_csv([["名前", "値"], ["あ", 1]], path, encoding="cp932")
    assert path.read_bytes().startswith(b"\x96\xbc\x91\x4f")
    assert read_csv_rows(path, encoding="cp932") == [["名前", "値"], ["あ", "1"]]


# write_tsv が既定で CRLF 改行の .tsv を書き出し、読み戻しても同じ内容になることを確認する
def test_write_tsv_default_crlf(tmp_path: Path) -> None:
    path = tmp_path / "sample"
    result = write_tsv([["a", "b"], ["1", "2"]], path)
    assert result is None
    output = tmp_path / "sample.tsv"
    assert output.read_bytes() == b"a\tb\r\n1\t2\r\n"
    assert read_tsv_rows(output) == [["a", "b"], ["1", "2"]]


# write_tsv_lf が LF 改行で TSV を書き出すことを確認する
def test_write_tsv_lf(tmp_path: Path) -> None:
    path = tmp_path / "sample.tsv"
    write_tsv_lf([["a", "b"], ["1", "2"]], path)
    assert path.read_bytes() == b"a\tb\n1\t2\n"


# JSON が日本語を保持したまま .json ファイルに書き出され、読み戻して元の値と一致することを確認する
def test_write_json_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "sample"
    result = write_json({"name": "値", "items": [1, 2]}, path)
    assert result is None
    output = tmp_path / "sample.json"
    assert "値" in output.read_text(encoding="utf-8")
    assert read_json_value(output) == {"name": "値", "items": [1, 2]}
