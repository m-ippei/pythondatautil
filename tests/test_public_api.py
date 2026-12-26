import pythondatautil
from pythondatautil import (
    ClipboardUnavailableError,
    DataFormatError,
    PythondatautilError,
)

# 公開 API として __all__ に含まれるべき名前の一覧
EXPECTED_PUBLIC_NAMES = [
    "ClipboardUnavailableError",
    "DataFormatError",
    "PythondatautilError",
    "TableUtil",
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


# パッケージのバージョンが期待どおりであることを確認する
def test_version() -> None:
    assert pythondatautil.__version__ == "2.0.0"


# すべての公開名前が実際に import でき、__all__ がソート済みであることを確認する
def test_public_names() -> None:
    for name in EXPECTED_PUBLIC_NAMES:
        assert name in pythondatautil.__all__
        assert hasattr(pythondatautil, name)
    assert pythondatautil.__all__ == sorted(pythondatautil.__all__)


# 例外クラスの継承関係（共通基底クラスと標準例外との関係）を確認する
def test_exception_hierarchy() -> None:
    assert issubclass(DataFormatError, PythondatautilError)
    assert issubclass(DataFormatError, ValueError)
    assert issubclass(ClipboardUnavailableError, PythondatautilError)
    assert issubclass(ClipboardUnavailableError, RuntimeError)
