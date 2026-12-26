import pythondatautil
from pythondatautil import (
    ClipboardUnavailableError,
    DataFormatError,
    EmptyDataError,
    PythondatautilError,
    UnsupportedFormatError,
)

EXPECTED_PUBLIC_NAMES = [
    "ClipboardUnavailableError",
    "DataFormatError",
    "EmptyDataError",
    "PythondatautilError",
    "TableUtil",
    "UnsupportedFormatError",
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


def test_version() -> None:
    assert pythondatautil.__version__ == "1.0.0"


def test_public_names() -> None:
    for name in EXPECTED_PUBLIC_NAMES:
        assert name in pythondatautil.__all__
        assert hasattr(pythondatautil, name)
    assert pythondatautil.__all__ == sorted(pythondatautil.__all__)


def test_exception_hierarchy() -> None:
    assert issubclass(DataFormatError, PythondatautilError)
    assert issubclass(DataFormatError, ValueError)
    assert issubclass(EmptyDataError, PythondatautilError)
    assert issubclass(UnsupportedFormatError, PythondatautilError)
    assert issubclass(UnsupportedFormatError, ValueError)
    assert issubclass(ClipboardUnavailableError, PythondatautilError)
    assert issubclass(ClipboardUnavailableError, RuntimeError)
