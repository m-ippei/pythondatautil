"""ファイル書き込み・文字列変換関数群。"""

from __future__ import annotations

import csv
import json
import pickle
from collections.abc import Iterable
from pathlib import Path
from pprint import pformat
from typing import Any

from ._paths import resolve_output_path
from ._types import StrPath
from .exceptions import DataFormatError, EmptyDataError, UnsupportedFormatError
from .utils import date_yyyymmdd


def write_text(
    text: str,
    path: StrPath | None = None,
    *,
    encoding: str = "utf-8",
    newline: str | None = None,
) -> Path:
    """テキストファイルを書き出す。

    Args:
        text: 書き出す文字列。
        path: 出力先パス。省略時は ``tmp<N>.txt``。
        encoding: 文字コード。
        newline: 改行コードの変換方式。``"\\n"`` でLF固定、``None`` でOS依存。

    Returns:
        書き出したファイルのパス。
    """
    output = resolve_output_path(path, ".txt")
    with output.open(mode="w", encoding=encoding, newline=newline) as f:
        f.write(text)
    return output


def write_log(
    content: Any,
    path: StrPath | None = None,
    *,
    encoding: str = "utf-8",
) -> Path:
    """ログ形式（追記＋改行）でテキストを書き出す。

    Args:
        content: 書き出す内容。list / tuple の場合はカンマ区切りで文字列化する。
        path: 出力先パス。省略時は ``tmp<N>.txt``。
            空文字 ``""`` の場合は ``YYYYMMDD.txt`` に追記する。
        encoding: 文字コード。

    Returns:
        書き出したファイルのパス。
    """
    text = ",".join(str(v) for v in content) if isinstance(content, (list, tuple)) else str(content)

    if path == "":
        path = date_yyyymmdd()

    output = resolve_output_path(path, ".txt")
    with output.open(mode="a", encoding=encoding, newline="\n") as f:
        f.write(f"{text}\n")
    return output


def write_list(
    content_list: Iterable[Any],
    path: StrPath | None = None,
    *,
    encoding: str = "utf-8",
    newline: str | None = None,
) -> Path:
    """改行区切りのリストを書き出す。

    Args:
        content_list: 書き出す要素の列。
        path: 出力先パス。省略時は ``tmp<N>.txt``。
        encoding: 文字コード。
        newline: 改行コードの変換方式。``"\\n"`` でLF固定、``None`` でOS依存。

    Returns:
        書き出したファイルのパス。
    """
    output = resolve_output_path(path, ".txt")
    with output.open(mode="w", encoding=encoding, newline=newline) as f:
        for value in content_list:
            f.write(f"{value}\n")
    return output


def _write_delimited(
    rows: Iterable[Iterable[Any]],
    path: StrPath | None,
    *,
    suffix: str,
    encoding: str,
    delimiter: str,
    lineterminator: str,
) -> Path:
    output = resolve_output_path(path, suffix)
    with output.open(mode="w", encoding=encoding, newline="") as f:
        csv.writer(
            f,
            delimiter=delimiter,
            lineterminator=lineterminator,
        ).writerows(rows)
    return output


def write_csv(
    content_list: Iterable[Iterable[Any]],
    path: StrPath | None = None,
    *,
    encoding: str = "utf-8",
    lineterminator: str = "\n",
) -> Path:
    """CSVを書き出す。

    Args:
        content_list: 行ごとのセルからなる2次元データ。
        path: 出力先パス。省略時は ``tmp<N>.csv``。
        encoding: 文字コード。
        lineterminator: 行末に使用する改行文字。

    Returns:
        書き出したファイルのパス。
    """
    return _write_delimited(
        content_list,
        path,
        suffix=".csv",
        encoding=encoding,
        delimiter=",",
        lineterminator=lineterminator,
    )


def write_tsv(
    content_list: Iterable[Iterable[Any]],
    path: StrPath | None = None,
    *,
    encoding: str = "utf-8",
    lineterminator: str = "\n",
) -> Path:
    """TSVを書き出す。

    Args:
        content_list: 行ごとのセルからなる2次元データ。
        path: 出力先パス。省略時は ``tmp<N>.tsv``。
        encoding: 文字コード。
        lineterminator: 行末に使用する改行文字。

    Returns:
        書き出したファイルのパス。
    """
    return _write_delimited(
        content_list,
        path,
        suffix=".tsv",
        encoding=encoding,
        delimiter="\t",
        lineterminator=lineterminator,
    )


def write_dict(
    dic: dict[Any, Any],
    path: StrPath | None = None,
    *,
    encoding: str = "utf-8",
) -> Path:
    """辞書型を整形してテキストファイルとして書き出す。

    Args:
        dic: 書き出す辞書。
        path: 出力先パス。省略時は ``tmp<N>.txt``。
        encoding: 文字コード。

    Returns:
        書き出したファイルのパス。
    """
    output = resolve_output_path(path, ".txt")
    with output.open(mode="w", encoding=encoding, newline="\n") as f:
        f.write(f"{pformat(dic)}\n")
    return output


def write_json(
    data: Any,
    path: StrPath | None = None,
    *,
    encoding: str = "utf-8",
    indent: int | None = 2,
    ensure_ascii: bool = False,
) -> Path:
    """辞書型またはリスト型などをJSONファイルとして書き出す。

    Args:
        data: JSONに変換可能なデータ。
        path: 出力先パス。省略時は ``tmp<N>.json``。
        encoding: 文字コード。
        indent: インデント幅。``None`` で1行のJSONとする。
        ensure_ascii: 非ASCII文字をエスケープするかどうか。

    Returns:
        書き出したファイルのパス。
    """
    output = resolve_output_path(path, ".json")
    text = json.dumps(data, indent=indent, ensure_ascii=ensure_ascii)
    with output.open(mode="w", encoding=encoding, newline="\n") as f:
        f.write(text)
    return output


def write_pickle(
    data: Any,
    path: StrPath | None = None,
) -> Path:
    """辞書型またはリスト型などをPickleファイルとして書き出す。

    生成したファイルは信頼できる相手にのみ渡すこと。

    Args:
        data: Pickle化するPythonオブジェクト。
        path: 出力先パス。省略時は ``tmp<N>.pickle``。

    Returns:
        書き出したファイルのパス。
    """
    output = resolve_output_path(path, ".pickle")
    with output.open(mode="wb") as f:
        pickle.dump(data, f)
    return output


def _is_empty(data: Any) -> bool:
    if isinstance(data, str):
        return data == ""
    if isinstance(data, (dict, list, tuple, set)):
        return len(data) == 0
    return False


def write_auto(
    any_data: Any,
    path: StrPath | None = None,
    *,
    allow_empty: bool = False,
    encoding: str = "utf-8",
) -> Path | None:
    """データ型から形式を自動判定して書き出す。

    * ``str`` → テキスト（``write_text``）
    * 1次元の ``list`` / ``tuple`` / ``set`` → 改行区切りリスト（``write_list``）
      （``set`` はソートして書き出す）
    * 2次元の ``list`` → TSV（``write_tsv``）
    * ``dict`` → JSON（``write_json``）

    Args:
        any_data: 書き出すデータ。
        path: 出力先パス。省略時は種別に応じた ``tmp<N>`` ファイル。
        allow_empty: ``True`` のとき空データを書き出さずに ``None`` を返す。
        encoding: 文字コード。

    Returns:
        書き出したファイルのパス。空データをスキップした場合は ``None``。

    Raises:
        EmptyDataError: 空データを書き出そうとした場合。
        DataFormatError: list 内に2次元データとそれ以外が混在する場合。
        UnsupportedFormatError: 対応していない型の場合。
    """
    if _is_empty(any_data):
        if allow_empty:
            return None
        raise EmptyDataError(f"中身が空のため書き出し出来ません。 {type(any_data)} {any_data}")

    if isinstance(any_data, set):
        any_data = sorted(any_data)
    elif isinstance(any_data, tuple):
        any_data = list(any_data)

    if isinstance(any_data, list):
        if any_data and isinstance(any_data[0], (list, tuple)):
            if not all(isinstance(row, (list, tuple)) for row in any_data):
                raise DataFormatError(
                    "list型の中に2次元データとそれ以外を混在させることはできません。"
                )
            return write_tsv(any_data, path, encoding=encoding)
        return write_list(any_data, path, encoding=encoding)

    if isinstance(any_data, dict):
        return write_json(any_data, path, encoding=encoding)

    if isinstance(any_data, str):
        return write_text(any_data, path, encoding=encoding)

    raise UnsupportedFormatError(f"書き出しが出来ませんでした。型:{type(any_data)}")


def str_to_list(raw_str: str, *, strip: bool = True) -> list[Any]:
    """改行区切りの文字列をリストに変換して返す。

    空行は除去する。改行で分割した各行にカンマまたはタブが含まれる場合は
    それぞれの文字で分割して2次元リストとする。カンマとタブの混在は不可。

    Args:
        raw_str: 変換対象の文字列。
        strip: 各行の前後の空白を除去するかどうか。

    Returns:
        1次元または2次元のリスト。

    Raises:
        DataFormatError: カンマとタブが混在する場合、または2次元データの列数が揃わない場合。
    """
    lines = raw_str.split("\n")
    data = [v.strip() if strip else v for v in lines]
    data = [v for v in data if v != ""]

    has_comma = "," in raw_str
    has_tab = "\t" in raw_str

    if has_comma and has_tab:
        raise DataFormatError("「,」とタブ文字が混在しているものは変換できません。")

    result: list[Any]
    if has_comma:
        result = [v.split(",") for v in data]
    elif has_tab:
        result = [v.split("\t") for v in data]
    else:
        result = list(data)

    if result and all(isinstance(row, list) for row in result):
        first_len = len(result[0])
        for index, row in enumerate(result[1:], start=2):
            if len(row) != first_len:
                raise DataFormatError(
                    f"一致しないデータ数 1行目:{first_len}個,{index}行目:{len(row)}個"
                )

    return result
