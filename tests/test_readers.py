from pathlib import Path

import pytest

from pythondatautil import (
    UnsupportedFormatError,
    read_auto,
    read_csv,
    read_json,
    read_pickle,
    read_text,
    read_tsv,
)


def test_read_text_utf8(tmp_path: Path) -> None:
    path = tmp_path / "sample.txt"
    path.write_text("こんにちは\n", encoding="utf-8")
    assert read_text(path) == "こんにちは\n"


def test_read_csv(tmp_path: Path) -> None:
    path = tmp_path / "sample.csv"
    path.write_text('a,b\n"x,y",z\n', encoding="utf-8", newline="\n")
    assert read_csv(path) == [["a", "b"], ["x,y", "z"]]


def test_read_csv_delimiter_and_encoding(tmp_path: Path) -> None:
    path = tmp_path / "sample.csv"
    path.write_text("名前;年齢\n太郎;20\n", encoding="cp932", newline="\n")
    assert read_csv(path, encoding="cp932", delimiter=";") == [
        ["名前", "年齢"],
        ["太郎", "20"],
    ]


def test_read_tsv(tmp_path: Path) -> None:
    path = tmp_path / "sample.tsv"
    path.write_text("a\tb\n1\t2\n", encoding="utf-8", newline="\n")
    assert read_tsv(path) == [["a", "b"], ["1", "2"]]


def test_read_json(tmp_path: Path) -> None:
    path = tmp_path / "sample.json"
    path.write_text('{"key": "値", "items": [1, 2]}', encoding="utf-8")
    assert read_json(path) == {"key": "値", "items": [1, 2]}


def test_read_pickle_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "sample.pickle"
    with path.open("wb") as f:
        import pickle

        pickle.dump({"a": [1, 2]}, f)
    assert read_pickle(path) == {"a": [1, 2]}


def test_read_auto_flat_text(tmp_path: Path) -> None:
    path = tmp_path / "sample.txt"
    path.write_text("one\ntwo\n", encoding="utf-8", newline="\n")
    assert read_auto(path) == ["one", "two"]


def test_read_auto_tsv_detected_from_content(tmp_path: Path) -> None:
    path = tmp_path / "sample.csv"
    path.write_text("a\tb\n1\t2\n", encoding="utf-8", newline="\n")
    assert read_auto(path) == [["a", "b"], ["1", "2"]]


def test_read_auto_csv(tmp_path: Path) -> None:
    path = tmp_path / "sample.csv"
    path.write_text("a,b\n1,2\n", encoding="utf-8", newline="\n")
    assert read_auto(path) == [["a", "b"], ["1", "2"]]


def test_read_auto_json(tmp_path: Path) -> None:
    path = tmp_path / "sample.json"
    path.write_text("[1, 2]", encoding="utf-8")
    assert read_auto(path) == [1, 2]


def test_read_auto_pickle(tmp_path: Path) -> None:
    path = tmp_path / "sample.pickle"
    with path.open("wb") as f:
        import pickle

        pickle.dump([1, 2], f)
    assert read_auto(path) == [1, 2]


def test_read_auto_empty_file(tmp_path: Path) -> None:
    path = tmp_path / "empty.txt"
    path.write_text("", encoding="utf-8")
    assert read_auto(path) == []


def test_read_auto_unsupported_extension(tmp_path: Path) -> None:
    path = tmp_path / "sample.yaml"
    path.write_text("a: 1", encoding="utf-8")
    with pytest.raises(UnsupportedFormatError) as exc_info:
        read_auto(path)
    assert isinstance(exc_info.value, ValueError)
