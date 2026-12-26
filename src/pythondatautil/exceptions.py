"""pythondatautil の例外クラス。"""

from __future__ import annotations


class PythondatautilError(Exception):
    """pythondatautil が送出する例外の基底クラス。"""


class DataFormatError(PythondatautilError, ValueError):
    """入力データの形式が想定と異なる場合の例外。"""


class ClipboardUnavailableError(PythondatautilError, RuntimeError):
    """クリップボードを利用できない場合の例外。"""
