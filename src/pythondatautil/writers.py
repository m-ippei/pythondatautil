"""ファイル書き込み関数群。"""

from __future__ import annotations

import csv
import json
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from ._paths import resolve_output_path


def write_list(
    content_list: Iterable[Any],
    path: Path | None = None,
    *,
    encoding: str = "utf-8",
) -> None:
    """改行区切りのリストを書き出す。

    改行コードはOSの標準（``os.linesep``）となる。

    Args:
        content_list: 書き出す要素の列。
        path: 出力先パス（pathlib.Path）。省略時は ``tmp<N>.txt``。
        encoding: 文字コード。
    """
    output = resolve_output_path(path, ".txt")
    with output.open(mode="w", encoding=encoding, newline=None) as f:
        for value in content_list:
            f.write(f"{value}\n")


def write_list_lf(
    content_list: Iterable[Any],
    path: Path | None = None,
    *,
    encoding: str = "utf-8",
) -> None:
    """改行区切りのリストをLF改行で書き出す。

    Args:
        content_list: 書き出す要素の列。
        path: 出力先パス（pathlib.Path）。省略時は ``tmp<N>.txt``。
        encoding: 文字コード。
    """
    output = resolve_output_path(path, ".txt")
    with output.open(mode="w", encoding=encoding, newline="\n") as f:
        for value in content_list:
            f.write(f"{value}\n")


def _write_delimited(
    rows: Iterable[Iterable[Any]],
    path: Path | None,
    *,
    suffix: str,
    encoding: str,
    delimiter: str,
    lineterminator: str,
) -> None:
    output = resolve_output_path(path, suffix)
    with output.open(mode="w", encoding=encoding, newline="") as f:
        csv.writer(
            f,
            delimiter=delimiter,
            lineterminator=lineterminator,
        ).writerows(rows)


def write_csv(
    content_list: Iterable[Iterable[Any]],
    path: Path | None = None,
    *,
    encoding: str = "utf-8",
) -> None:
    """CSVをCRLF改行で書き出す（Excel向け）。

    Args:
        content_list: 行ごとのセルからなる2次元データ。
        path: 出力先パス（pathlib.Path）。省略時は ``tmp<N>.csv``。
        encoding: 文字コード。
    """
    _write_delimited(
        content_list,
        path,
        suffix=".csv",
        encoding=encoding,
        delimiter=",",
        lineterminator="\r\n",
    )


def write_csv_lf(
    content_list: Iterable[Iterable[Any]],
    path: Path | None = None,
    *,
    encoding: str = "utf-8",
) -> None:
    """CSVをLF改行で書き出す。

    Args:
        content_list: 行ごとのセルからなる2次元データ。
        path: 出力先パス（pathlib.Path）。省略時は ``tmp<N>.csv``。
        encoding: 文字コード。
    """
    _write_delimited(
        content_list,
        path,
        suffix=".csv",
        encoding=encoding,
        delimiter=",",
        lineterminator="\n",
    )


def write_tsv(
    content_list: Iterable[Iterable[Any]],
    path: Path | None = None,
    *,
    encoding: str = "utf-8",
) -> None:
    """TSVをCRLF改行で書き出す（Excel向け）。

    Args:
        content_list: 行ごとのセルからなる2次元データ。
        path: 出力先パス（pathlib.Path）。省略時は ``tmp<N>.tsv``。
        encoding: 文字コード。
    """
    _write_delimited(
        content_list,
        path,
        suffix=".tsv",
        encoding=encoding,
        delimiter="\t",
        lineterminator="\r\n",
    )


def write_tsv_lf(
    content_list: Iterable[Iterable[Any]],
    path: Path | None = None,
    *,
    encoding: str = "utf-8",
) -> None:
    """TSVをLF改行で書き出す。

    Args:
        content_list: 行ごとのセルからなる2次元データ。
        path: 出力先パス（pathlib.Path）。省略時は ``tmp<N>.tsv``。
        encoding: 文字コード。
    """
    _write_delimited(
        content_list,
        path,
        suffix=".tsv",
        encoding=encoding,
        delimiter="\t",
        lineterminator="\n",
    )


def write_json(
    data: Any,
    path: Path | None = None,
    *,
    encoding: str = "utf-8",
) -> None:
    """データをJSONファイルとして書き出す。

    インデント2、非ASCII文字はエスケープせずに書き出す。

    Args:
        data: JSONに変換可能なデータ。
        path: 出力先パス（pathlib.Path）。省略時は ``tmp<N>.json``。
        encoding: 文字コード。
    """
    output = resolve_output_path(path, ".json")
    text = json.dumps(data, indent=2, ensure_ascii=False)
    with output.open(mode="w", encoding=encoding, newline="\n") as f:
        f.write(text)
