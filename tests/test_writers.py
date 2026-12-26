import pickle
from pathlib import Path

import pytest

from pythondatautil import (
    DataFormatError,
    EmptyDataError,
    UnsupportedFormatError,
    read_csv,
    read_json,
    read_pickle,
    write_auto,
    write_csv,
    write_dict,
    write_json,
    write_list,
    write_log,
    write_pickle,
    write_text,
    write_tsv,
)


def test_write_text_returns_path(tmp_path: Path) -> None:
    path = tmp_path / "out.txt"
    result = write_text("hello", path)
    assert result == path
    assert path.read_text(encoding="utf-8") == "hello"


def test_write_text_appends_default_extension(tmp_path: Path) -> None:
    result = write_text("hello", tmp_path / "note")
    assert result == tmp_path / "note.txt"
    assert result.read_text(encoding="utf-8") == "hello"


def test_write_text_lf_newline(tmp_path: Path) -> None:
    path = tmp_path / "out.txt"
    write_text("a\nb\n", path, newline="\n")
    assert path.read_bytes() == b"a\nb\n"


def test_write_text_missing_parent(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        write_text("x", tmp_path / "missing" / "out.txt")


def test_write_text_directory(tmp_path: Path) -> None:
    with pytest.raises(IsADirectoryError):
        write_text("x", tmp_path)


def test_tmp_numbering(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "tmp1.txt").write_text("a", encoding="utf-8")
    (tmp_path / "tmp3.txt").write_text("b", encoding="utf-8")
    (tmp_path / "tmp10.txt").write_text("c", encoding="utf-8")
    (tmp_path / "mytmp99.txt").write_text("d", encoding="utf-8")

    result = write_text("new")
    assert result == Path("tmp11.txt")
    assert result.read_text(encoding="utf-8") == "new"


def test_tmp_skips_existing_candidate(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    result = write_text("x")
    second = write_text("y")
    assert result.name == "tmp1.txt"
    assert second.name == "tmp2.txt"


def test_write_text_empty_path_uses_tmp(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    result = write_text("x", "")
    assert result.name == "tmp1.txt"


def test_write_log_appends(tmp_path: Path) -> None:
    path = tmp_path / "log.txt"
    write_log("first", path)
    write_log(["a", "b"], path)
    assert path.read_bytes() == b"first\na,b\n"


def test_write_log_empty_path_uses_date(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("pythondatautil.writers.date_yyyymmdd", lambda: "20260102")
    result = write_log("hello", "")
    assert result == Path("20260102.txt")
    assert result.read_bytes() == b"hello\n"


def test_write_list(tmp_path: Path) -> None:
    path = tmp_path / "list.txt"
    result = write_list([1, "two", 3], path, newline="\n")
    assert result == path
    assert path.read_bytes() == b"1\ntwo\n3\n"


def test_write_csv_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "sample"
    result = write_csv([["a", "b"], [1, 2]], path)
    assert result == tmp_path / "sample.csv"
    assert result.read_bytes() == b"a,b\n1,2\n"
    assert read_csv(result) == [["a", "b"], ["1", "2"]]


def test_write_csv_crlf_and_cp932(tmp_path: Path) -> None:
    path = tmp_path / "sample.csv"
    write_csv([["名前", "値"], ["あ", 1]], path, encoding="cp932", lineterminator="\r\n")
    assert path.read_bytes().startswith(b"\x96\xbc\x91\x4f")
    assert b"\r\n" in path.read_bytes()
    assert read_csv(path, encoding="cp932") == [["名前", "値"], ["あ", "1"]]


def test_write_tsv_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "sample"
    result = write_tsv([["a", "b"], ["1", "2"]], path)
    assert result == tmp_path / "sample.tsv"
    assert result.read_bytes() == b"a\tb\n1\t2\n"


def test_write_dict(tmp_path: Path) -> None:
    path = tmp_path / "dict.txt"
    result = write_dict({"a": 1, "b": [1, 2]}, path)
    assert result == path
    text = path.read_text(encoding="utf-8")
    assert "'a': 1" in text
    assert "[1, 2]" in text


def test_write_json_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "sample"
    result = write_json({"name": "値", "items": [1, 2]}, path)
    assert result == tmp_path / "sample.json"
    assert "値" in result.read_text(encoding="utf-8")
    assert read_json(result) == {"name": "値", "items": [1, 2]}


def test_write_pickle_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "sample"
    result = write_pickle({"a": [1, 2]}, path)
    assert result == tmp_path / "sample.pickle"
    assert read_pickle(result) == {"a": [1, 2]}
    with result.open("rb") as f:
        assert pickle.load(f) == {"a": [1, 2]}


def test_write_auto_str(tmp_path: Path) -> None:
    result = write_auto("hello", tmp_path / "out")
    assert result == tmp_path / "out.txt"
    assert result is not None
    assert result.read_text(encoding="utf-8") == "hello"


def test_write_auto_dict(tmp_path: Path) -> None:
    result = write_auto({"a": 1}, tmp_path / "out")
    assert result == tmp_path / "out.json"
    assert result is not None
    assert read_json(result) == {"a": 1}


def test_write_auto_list(tmp_path: Path) -> None:
    result = write_auto(["a", "b"], tmp_path / "out")
    assert result == tmp_path / "out.txt"
    assert result is not None
    assert result.read_text(encoding="utf-8") == "a\nb\n"


def test_write_auto_2d_list(tmp_path: Path) -> None:
    result = write_auto([["a", "b"], ["1", "2"]], tmp_path / "out")
    assert result == tmp_path / "out.tsv"
    assert result is not None
    assert result.read_bytes() == b"a\tb\n1\t2\n"


def test_write_auto_set_sorted(tmp_path: Path) -> None:
    result = write_auto({"b", "a", "c"}, tmp_path / "out")
    assert result == tmp_path / "out.txt"
    assert result is not None
    assert result.read_text(encoding="utf-8") == "a\nb\nc\n"


def test_write_auto_tuple(tmp_path: Path) -> None:
    result = write_auto((1, 2), tmp_path / "out")
    assert result == tmp_path / "out.txt"
    assert result is not None
    assert result.read_text(encoding="utf-8") == "1\n2\n"


@pytest.mark.parametrize("value", [[], {}, set(), "", ()])
def test_write_auto_empty_raises(tmp_path: Path, value: object) -> None:
    with pytest.raises(EmptyDataError):
        write_auto(value, tmp_path / "out")


@pytest.mark.parametrize("value", [[], {}, set(), "", ()])
def test_write_auto_empty_allowed(tmp_path: Path, value: object) -> None:
    result = write_auto(value, tmp_path / "out", allow_empty=True)
    assert result is None
    assert list(tmp_path.iterdir()) == []


def test_write_auto_unsupported_type(tmp_path: Path) -> None:
    with pytest.raises(UnsupportedFormatError):
        write_auto(123, tmp_path / "out")


def test_write_auto_mixed_2d(tmp_path: Path) -> None:
    with pytest.raises(DataFormatError):
        write_auto([[1, 2], 3], tmp_path / "out")
