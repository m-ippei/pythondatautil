import pytest

from pythondatautil import DataFormatError, str_to_list


def test_str_to_list_lines() -> None:
    assert str_to_list("a\nb\n\nc") == ["a", "b", "c"]


def test_str_to_list_strip() -> None:
    assert str_to_list(" a \n b ", strip=True) == ["a", "b"]
    assert str_to_list(" a \n b ", strip=False) == [" a ", " b "]


def test_str_to_list_comma() -> None:
    assert str_to_list("a,b\n1,2") == [["a", "b"], ["1", "2"]]


def test_str_to_list_tab() -> None:
    assert str_to_list("a\tb\n1\t2") == [["a", "b"], ["1", "2"]]


def test_str_to_list_empty() -> None:
    assert str_to_list("") == []
    assert str_to_list("\n\n") == []


def test_str_to_list_mixed_delimiters() -> None:
    with pytest.raises(DataFormatError) as exc_info:
        str_to_list("a,b\nc\td")
    assert isinstance(exc_info.value, ValueError)


def test_str_to_list_jagged() -> None:
    with pytest.raises(DataFormatError):
        str_to_list("a,b\nc")
