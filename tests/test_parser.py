from pythondatautil import parse_lines_to_list, parse_tsv_text_to_rows


def test_parse_lines_to_list() -> None:
    assert parse_lines_to_list("a\nb\n\nc") == ["a", "b", "c"]


def test_parse_lines_to_list_strips_whitespace() -> None:
    assert parse_lines_to_list(" a \n \n b ") == ["a", "b"]


def test_parse_lines_to_list_crlf() -> None:
    assert parse_lines_to_list("a\r\nb\r\n") == ["a", "b"]


def test_parse_lines_to_list_empty() -> None:
    assert parse_lines_to_list("") == []
    assert parse_lines_to_list("\n\n") == []


def test_parse_tsv_text_to_rows() -> None:
    assert parse_tsv_text_to_rows("a\tb\n1\t2") == [["a", "b"], ["1", "2"]]


def test_parse_tsv_text_to_rows_crlf() -> None:
    assert parse_tsv_text_to_rows("a\tb\r\n1\t2\r\n") == [["a", "b"], ["1", "2"]]


def test_parse_tsv_text_to_rows_quoted_newline() -> None:
    text = '"a\nb"\tc\n1\t2'
    assert parse_tsv_text_to_rows(text) == [["a\nb", "c"], ["1", "2"]]


def test_parse_tsv_text_to_rows_empty() -> None:
    assert parse_tsv_text_to_rows("") == []
