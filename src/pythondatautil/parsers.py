"""テキストとリストを相互変換する関数群。"""

from __future__ import annotations

import csv
import io


def parse_lines_to_list(text: str) -> list[str]:
    """改行区切りの文字列を、空行を除いた1次元リストに変換する。

    各要素の前後の空白は除去する。

    Args:
        text: 改行区切りの文字列。

    Returns:
        行ごとの文字列からなるリスト。
    """
    result: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped != "":
            result.append(stripped)
    return result


def parse_tsv_text_to_rows(text: str) -> list[list[str]]:
    """タブ区切りのテキストを2次元リストに変換する。

    引用符で囲まれたセルやセル内の改行にも対応する。

    Args:
        text: タブ区切りの文字列。

    Returns:
        行ごとのセル文字列からなる2次元リスト。
    """
    return list(csv.reader(io.StringIO(text, newline=""), delimiter="\t"))
