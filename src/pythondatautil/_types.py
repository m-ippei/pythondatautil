"""共通で利用する型エイリアス。"""

from __future__ import annotations

import os
from typing import Any, TypeAlias

StrPath: TypeAlias = str | os.PathLike[str]
ReadContent: TypeAlias = Any
