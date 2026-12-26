"""Pythonのファイル処理を簡略化するライブラリ。"""

from __future__ import annotations

from .clipboard import read_clipboard, write_clipboard
from .exceptions import (
    ClipboardUnavailableError,
    DataFormatError,
    EmptyDataError,
    PythondatautilError,
    UnsupportedFormatError,
)
from .readers import (
    read_auto,
    read_csv,
    read_json,
    read_pickle,
    read_text,
    read_tsv,
)
from .table import TableUtil
from .utils import date_yyyymmdd, now_iso
from .writers import (
    str_to_list,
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

__version__ = "1.0.0"

__all__ = [
    "ClipboardUnavailableError",
    "DataFormatError",
    "EmptyDataError",
    "PythondatautilError",
    "TableUtil",
    "UnsupportedFormatError",
    "__version__",
    "date_yyyymmdd",
    "now_iso",
    "read_auto",
    "read_clipboard",
    "read_csv",
    "read_json",
    "read_pickle",
    "read_text",
    "read_tsv",
    "str_to_list",
    "write_auto",
    "write_clipboard",
    "write_csv",
    "write_dict",
    "write_json",
    "write_list",
    "write_log",
    "write_pickle",
    "write_text",
    "write_tsv",
]
