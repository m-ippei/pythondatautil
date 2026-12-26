"""ファイル読み込み関数群。"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from ._paths import require_path


def read_csv_rows(path: Path, encoding: str = "utf-8") -> list[list[str]]:
    """CSVファイルを読み込んで2次元リストとして返す。

    Args:
        path: 読み込むファイルのパス（pathlib.Path）。
        encoding: 文字コード。

    Returns:
        行ごとのセル文字列からなる2次元リスト。
    """
    file_path = require_path(path)
    with file_path.open(mode="r", encoding=encoding, newline="") as f:
        return list(csv.reader(f))


def read_tsv_rows(path: Path, encoding: str = "utf-8") -> list[list[str]]:
    """TSVファイルを読み込んで2次元リストとして返す。

    Args:
        path: 読み込むファイルのパス（pathlib.Path）。
        encoding: 文字コード。

    Returns:
        行ごとのセル文字列からなる2次元リスト。
    """
    file_path = require_path(path)
    with file_path.open(mode="r", encoding=encoding, newline="") as f:
        return list(csv.reader(f, delimiter="\t"))


def read_json_value(path: Path, encoding: str = "utf-8") -> Any:
    """JSONファイルを読み込んでPythonオブジェクトとして返す。

    Args:
        path: 読み込むファイルのパス（pathlib.Path）。
        encoding: 文字コード。

    Returns:
        デコードされた値（dict / list / スカラー）。
    """
    file_path = require_path(path)
    with file_path.open(mode="r", encoding=encoding) as f:
        return json.load(f)
