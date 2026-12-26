"""その他のユーティリティ関数。"""

from __future__ import annotations

from datetime import datetime


def date_yyyymmdd() -> str:
    """YYYYMMDD形式の現在の日付文字列を返す。"""
    return datetime.now().strftime("%Y%m%d")


def now_iso() -> str:
    """OSのタイムゾーン付きでミリ秒までの現在時刻をISO 8601形式で返す。"""
    return datetime.now().astimezone().isoformat(timespec="milliseconds")
