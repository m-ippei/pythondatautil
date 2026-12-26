"""Pythonのファイル処理を簡略化するライブラリ。"""

from __future__ import annotations

from .clipboard import (
    read_clipboard_lines,
    read_clipboard_rows,
    read_clipboard_text,
    write_clipboard_lines,
    write_clipboard_rows,
    write_clipboard_text,
)
from .exceptions import (
    ClipboardUnavailableError,
    DataFormatError,
    PythondatautilError,
)
from .parsers import parse_lines_to_list, parse_tsv_text_to_rows
from .readers import read_csv_rows, read_json_value, read_tsv_rows
from .table import TableUtil
from .writers import (
    write_csv,
    write_csv_lf,
    write_json,
    write_list,
    write_list_lf,
    write_tsv,
    write_tsv_lf,
)

__version__ = "2.0.0"

__all__ = [
    "ClipboardUnavailableError",
    "DataFormatError",
    "PythondatautilError",
    "TableUtil",
    "__version__",
    "parse_lines_to_list",
    "parse_tsv_text_to_rows",
    "read_clipboard_lines",
    "read_clipboard_rows",
    "read_clipboard_text",
    "read_csv_rows",
    "read_json_value",
    "read_tsv_rows",
    "write_clipboard_lines",
    "write_clipboard_rows",
    "write_clipboard_text",
    "write_csv",
    "write_csv_lf",
    "write_json",
    "write_list",
    "write_list_lf",
    "write_tsv",
    "write_tsv_lf",
]
