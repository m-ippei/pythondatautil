from pathlib import Path

import pytest

from pythondatautil import DataFormatError, TableUtil


def test_table_util_csv(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text("order,fruit,price\n1,grape,500\n", encoding="utf-8", newline="\n")
    tu = TableUtil(path)
    assert tu.raw_header_list == ["order", "fruit", "price"]
    assert tu.header_list == [(0, "order"), (1, "fruit"), (2, "price")]
    assert tu.header_dict == {"order": 0, "fruit": 1, "price": 2}
    assert tu.get_index("fruit") == 1


def test_table_util_tsv(tmp_path: Path) -> None:
    path = tmp_path / "table.tsv"
    path.write_text("a\tb\n1\t2\n", encoding="utf-8", newline="\n")
    tu = TableUtil(path)
    assert tu.header_list == [(0, "a"), (1, "b")]
    assert tu.get_index("b") == 1


def test_table_util_quoted_header(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text('"first,name",age\n', encoding="utf-8", newline="\n")
    tu = TableUtil(path)
    assert tu.raw_header_list == ["first,name", "age"]
    assert tu.get_index("first,name") == 0


def test_table_util_single_column(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text("only\n", encoding="utf-8", newline="\n")
    tu = TableUtil(path)
    assert tu.raw_header_list == ["only"]
    assert tu.get_index("only") == 0


def test_table_util_cp932(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text("名前,年齢\n", encoding="cp932", newline="\n")
    tu = TableUtil(path, read_encoding="cp932")
    assert tu.get_index("年齢") == 1


def test_table_util_duplicate_key(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text("a,b,a\n", encoding="utf-8", newline="\n")
    tu = TableUtil(path)
    assert tu.header_dict == {"b": 1}
    assert tu.get_index("b") == 1
    with pytest.raises(KeyError):
        tu.get_index("a")
    with pytest.raises(KeyError):
        tu.get_index("missing")


def test_table_util_mixed_delimiter(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text("a,b\tc\n", encoding="utf-8", newline="\n")
    with pytest.raises(DataFormatError):
        TableUtil(path)


def test_show_header(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "table.csv"
    path.write_text("order,fruit\n1,grape\n", encoding="utf-8", newline="\n")
    TableUtil(path).show_header()
    assert capsys.readouterr().out == "0\torder\n1\tfruit\n"


def test_write_header_default(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text("order,fruit\n1,grape\n", encoding="utf-8", newline="\n")
    output = TableUtil(path).write_header()
    assert output == tmp_path / "table_header.txt"
    assert output.read_bytes() == b"0\torder\n1\tfruit\n"


def test_write_header_custom(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text("a,b\n", encoding="utf-8", newline="\n")
    output = TableUtil(path).write_header(tmp_path / "custom")
    assert output == tmp_path / "custom.txt"
    assert output.read_bytes() == b"0\ta\n1\tb\n"
