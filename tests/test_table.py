from pathlib import Path

import pytest

from pythondatautil import DataFormatError, TableUtil


# CSV のヘッダーから生のヘッダー一覧・列番号付き一覧・名前→列番号の辞書を取得でき、
# 列名からインデックスを引けることを確認する
def test_table_util_csv(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text("order,fruit,price\n1,grape,500\n", encoding="utf-8", newline="\n")
    tu = TableUtil(path)
    assert tu.raw_header_list == ["order", "fruit", "price"]
    assert tu.header_list == [(0, "order"), (1, "fruit"), (2, "price")]
    assert tu.header_dict == {"order": 0, "fruit": 1, "price": 2}
    assert tu.get_index("fruit") == 1


# タブ区切り（TSV）の表でもヘッダーを正しく解析できることを確認する
def test_table_util_tsv(tmp_path: Path) -> None:
    path = tmp_path / "table.tsv"
    path.write_text("a\tb\n1\t2\n", encoding="utf-8", newline="\n")
    tu = TableUtil(path)
    assert tu.header_list == [(0, "a"), (1, "b")]
    assert tu.get_index("b") == 1


# ダブルクォートで囲まれたカンマを含む列名が 1 つの列として扱われることを確認する
def test_table_util_quoted_header(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text('"first,name",age\n', encoding="utf-8", newline="\n")
    tu = TableUtil(path)
    assert tu.raw_header_list == ["first,name", "age"]
    assert tu.get_index("first,name") == 0


# 列が 1 つだけの表でもヘッダーを正しく扱えることを確認する
def test_table_util_single_column(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text("only\n", encoding="utf-8", newline="\n")
    tu = TableUtil(path)
    assert tu.raw_header_list == ["only"]
    assert tu.get_index("only") == 0


# 文字コードを指定して日本語（CP932）のヘッダーを扱えることを確認する
def test_table_util_cp932(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text("名前,年齢\n", encoding="cp932", newline="\n")
    tu = TableUtil(path, encoding="cp932")
    assert tu.get_index("年齢") == 1


# 同名の列が重複している場合は辞書から除外され、存在しない列名同様 KeyError になることを確認する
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


# 1 行にカンマとタブが混在している不正な表は DataFormatError になることを確認する
def test_table_util_mixed_delimiter(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text("a,b\tc\n", encoding="utf-8", newline="\n")
    with pytest.raises(DataFormatError):
        TableUtil(path)


# show_header が「列番号 + タブ + 列名」の形式で標準出力に表示することを確認する
def test_show_header(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "table.csv"
    path.write_text("order,fruit\n1,grape\n", encoding="utf-8", newline="\n")
    TableUtil(path).show_header()
    assert capsys.readouterr().out == "0\torder\n1\tfruit\n"


# write_header が既定では元ファイルと同じ場所の *_header.txt に書き出すことを確認する
def test_write_header_default(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text("order,fruit\n1,grape\n", encoding="utf-8", newline="\n")
    output = TableUtil(path).write_header()
    assert output == tmp_path / "table_header.txt"
    assert output.read_bytes() == b"0\torder\n1\tfruit\n"


# write_header に出力先を渡すと、拡張子 .txt を付けたファイルに書き出すことを確認する
def test_write_header_custom(tmp_path: Path) -> None:
    path = tmp_path / "table.csv"
    path.write_text("a,b\n", encoding="utf-8", newline="\n")
    output = TableUtil(path).write_header(tmp_path / "custom")
    assert output == tmp_path / "custom.txt"
    assert output.read_bytes() == b"0\ta\n1\tb\n"
