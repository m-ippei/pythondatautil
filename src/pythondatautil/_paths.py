"""出力先パスを解決するための内部ヘルパー。"""

from __future__ import annotations

import re
from pathlib import Path

from ._types import StrPath

_TMP_NAME_PATTERN = re.compile(r"^tmp(\d+)(?:\..*)?$")


def next_tmp_path(suffix: str = ".txt", directory: StrPath | None = None) -> Path:
    """カレントディレクトリの tmp<数字> を確認し、次の連番パスを返す。

    Args:
        suffix: 付与する拡張子（例: ``".txt"``）。
        directory: 検索対象ディレクトリ。省略時はカレントディレクトリ。

    Returns:
        まだ存在しない ``tmp<N><suffix>`` のパス。
    """
    base = Path(".") if directory is None else Path(directory)
    max_number = 0
    for entry in base.iterdir():
        match = _TMP_NAME_PATTERN.match(entry.name)
        if match is not None:
            max_number = max(max_number, int(match.group(1)))

    number = max_number + 1
    while True:
        candidate = base / f"tmp{number}{suffix}"
        if not candidate.exists():
            return candidate
        number += 1


def resolve_output_path(path: StrPath | None, suffix: str) -> Path:
    """書き込み先のパスを解決する。

    パスが未指定または空文字の場合は ``tmp<N><suffix>`` を生成する。
    拡張子が無い場合は ``suffix`` を付与する。

    Args:
        path: 出力先パス。省略可。
        suffix: 拡張子が無い場合に付与する拡張子。

    Returns:
        解決済みの出力先パス。

    Raises:
        IsADirectoryError: ディレクトリを指定した場合。
        FileNotFoundError: 指定した親ディレクトリが存在しない場合。
    """
    if path is None or path == "":
        return next_tmp_path(suffix)

    resolved = Path(path)

    if resolved.is_dir():
        raise IsADirectoryError(f"ディレクトリには書き込めません: {resolved}")

    if resolved.suffix == "":
        resolved = resolved.with_suffix(suffix)

    if resolved.parent != Path(".") and not resolved.parent.is_dir():
        raise FileNotFoundError(f"親ディレクトリが存在しません: {resolved.parent}")

    return resolved
