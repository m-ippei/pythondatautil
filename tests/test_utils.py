import re
from datetime import datetime

from pythondatautil import date_yyyymmdd, now_iso


def test_date_yyyymmdd() -> None:
    value = date_yyyymmdd()
    assert re.fullmatch(r"\d{8}", value)
    datetime.strptime(value, "%Y%m%d")


def test_now_iso() -> None:
    value = now_iso()
    assert re.search(r"\.\d{3}", value)
    parsed = datetime.fromisoformat(value)
    assert parsed.tzinfo is not None
