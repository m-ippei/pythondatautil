"""ファイル読み込み関数群。"""

from __future__ import annotations

import csv
import json
import pickle
from pathlib import Path
from typing import Any

from ._types import StrPath
from .exceptions import UnsupportedFormatError


def read_text(path: StrPath, encoding: str = "utf-8") -> str:
    """テキストファイルを読み込んで文字列として返す。

    Args:
        path: 読み込むファイルのパス。
        encoding: 文字コード。

    Returns:
        ファイルの内容。
    """
    return Path(path).read_text(encoding=encoding)


def read_csv(
    path: StrPath,
    encoding: str = "utf-8",
    delimiter: str = ",",
) -> list[list[str]]:
    """CSVファイルを読み込んで2次元リストとして返す。

    Args:
        path: 読み込むファイルのパス。
        encoding: 文字コード。
        delimiter: 区切り文字。

    Returns:
        行ごとのセル文字列からなる2次元リスト。
    """
    with Path(path).open(mode="r", encoding=encoding, newline="") as f:
        return list(csv.reader(f, delimiter=delimiter))


def read_tsv(path: StrPath, encoding: str = "utf-8") -> list[list[str]]:
    """TSVファイルを読み込んで2次元リストとして返す。

    Args:
        path: 読み込むファイルのパス。
        encoding: 文字コード。

    Returns:
        行ごとのセル文字列からなる2次元リスト。
    """
    return read_csv(path, encoding=encoding, delimiter="\t")


def read_json(path: StrPath, encoding: str = "utf-8") -> Any:
    """JSONファイルを読み込んでPythonオブジェクトとして返す。

    Args:
        path: 読み込むファイルのパス。
        encoding: 文字コード。

    Returns:
        デコードされたデータ（dict / list / 基本型など）。
    """
    with Path(path).open(mode="r", encoding=encoding) as f:
        return json.load(f)


def read_pickle(path: StrPath) -> Any:
    """Pickleファイルを読み込んでPythonオブジェクトとして返す。

    信頼できないファイルを読み込むと任意コードが実行される可能性がある。
    読み込み対象が信頼できるファイルであることを確認すること。

    Args:
        path: 読み込むファイルのパス。

    Returns:
        復元されたPythonオブジェクト。
    """
    with Path(path).open(mode="rb") as f:
        return pickle.load(f)


def _has_tab_in_first_line(path: Path, encoding: str) -> bool:
    with path.open(mode="r", encoding=encoding, newline="") as f:
        first_line = f.readline()
    return "\t" in first_line


def read_auto(path: StrPath, encoding: str = "utf-8") -> Any:
    """拡張子と内容から形式を自動判定して読み込む。

    対応拡張子は ``.txt`` ``.csv`` ``.tsv`` ``.json`` ``.pickle``。
    ``.txt`` ``.csv`` ``.tsv`` は先頭行にタブが含まれる場合はTSV、
    それ以外はCSVとして読み込む。全行が1列以下であれば1次元リストに変換する。

    Args:
        path: 読み込むファイルのパス。
        encoding: 文字コード。

    Returns:
        読み込んだデータ。

    Raises:
        UnsupportedFormatError: 対応していない拡張子の場合。
    """
    p = Path(path)
    ext = p.suffix.lower()

    if ext in (".txt", ".csv", ".tsv"):
        delimiter = "\t" if _has_tab_in_first_line(p, encoding) else ","
        rows = read_csv(p, encoding=encoding, delimiter=delimiter)
        if rows and all(len(row) <= 1 for row in rows):
            return [row[0] if row else "" for row in rows]
        return rows

    if ext == ".json":
        return read_json(p, encoding=encoding)

    if ext == ".pickle":
        return read_pickle(p)

    raise UnsupportedFormatError(f"自動で読込処理ができない値: {p.name}")
