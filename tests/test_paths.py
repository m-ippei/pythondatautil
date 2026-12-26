from pathlib import Path

import pytest

from pythondatautil import (
    TableUtil,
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


# 読み込み系関数が文字列パスではなく pathlib.Path のみを受け付けることを確認する
def test_readers_require_path(tmp_path: Path) -> None:
    path = tmp_path / "sample.csv"
    path.write_text("a,b\n", encoding="utf-8", newline="\n")
    for func in (read_csv_rows, read_tsv_rows, read_json_value):
        with pytest.raises(TypeError, match=r"pathlib\.Path"):
            func(str(path))  # type: ignore[arg-type]


# 書き込み系関数が文字列パスを TypeError で拒否することを確認する
def test_writers_require_path(tmp_path: Path) -> None:
    path = tmp_path / "out.txt"
    for func in (
        write_list,
        write_list_lf,
        write_csv,
        write_csv_lf,
        write_tsv,
        write_tsv_lf,
        write_json,
    ):
        with pytest.raises(TypeError, match=r"pathlib\.Path"):
            func(["x"], str(path))  # type: ignore[arg-type]


# TableUtil のコンストラクタが文字列パスを拒否することを確認する
def test_table_util_requires_path(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text("a,b\n", encoding="utf-8", newline="\n")
    with pytest.raises(TypeError, match=r"pathlib\.Path"):
        TableUtil(str(path))  # type: ignore[arg-type]


# TableUtil.write_header の出力先にも pathlib.Path が必要であることを確認する
def test_table_write_header_requires_path(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text("a,b\n", encoding="utf-8", newline="\n")
    with pytest.raises(TypeError, match=r"pathlib\.Path"):
        TableUtil(path).write_header(str(tmp_path / "out"))  # type: ignore[arg-type]
