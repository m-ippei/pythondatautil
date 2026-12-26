from pythondatautil import parse_lines_to_list, parse_tsv_text_to_rows


# 空行を除き、各行をリストとして返すことを確認する
def test_parse_lines_to_list() -> None:
    assert parse_lines_to_list("a\nb\n\nc") == ["a", "b", "c"]


# 各行の前後にある空白・空白のみの行が取り除かれることを確認する
def test_parse_lines_to_list_strips_whitespace() -> None:
    assert parse_lines_to_list(" a \n \n b ") == ["a", "b"]


# Windows 形式の改行（CRLF）でも正しく分割されることを確認する
def test_parse_lines_to_list_crlf() -> None:
    assert parse_lines_to_list("a\r\nb\r\n") == ["a", "b"]


# 空文字列や改行だけの入力では空リストになることを確認する
def test_parse_lines_to_list_empty() -> None:
    assert parse_lines_to_list("") == []
    assert parse_lines_to_list("\n\n") == []


# タブ区切りのテキストが 2 次元リスト（行 → セル）に変換されることを確認する
def test_parse_tsv_text_to_rows() -> None:
    assert parse_tsv_text_to_rows("a\tb\n1\t2") == [["a", "b"], ["1", "2"]]


# CRLF の TSV でもセル内に改行が混入せず行分割されることを確認する
def test_parse_tsv_text_to_rows_crlf() -> None:
    assert parse_tsv_text_to_rows("a\tb\r\n1\t2\r\n") == [["a", "b"], ["1", "2"]]


# ダブルクォートで囲まれたセル内の改行が、行区切りとして扱われないことを確認する
def test_parse_tsv_text_to_rows_quoted_newline() -> None:
    text = '"a\nb"\tc\n1\t2'
    assert parse_tsv_text_to_rows(text) == [["a\nb", "c"], ["1", "2"]]


# 空の TSV テキストでは空リストになることを確認する
def test_parse_tsv_text_to_rows_empty() -> None:
    assert parse_tsv_text_to_rows("") == []
