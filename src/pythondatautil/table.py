"""テーブル（CSV/TSV）のヘッダー情報を扱うユーティリティ。"""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

from ._paths import require_path
from .exceptions import DataFormatError


class TableUtil:
    """CSV/TSVファイルのヘッダー行からキーとインデックスの対応を管理する。

    Args:
        filepath: 対象ファイルのパス（pathlib.Path）。
        encoding: 文字コード。
    """

    def __init__(self, filepath: Path, encoding: str = "utf-8") -> None:
        self.filepath = require_path(filepath, "filepath")
        self.encoding = encoding

        with self.filepath.open(mode="r", encoding=encoding, newline="") as f:
            first_line = f.readline()

        has_comma = "," in first_line
        has_tab = "\t" in first_line
        if has_comma and has_tab:
            raise DataFormatError("「,」とタブ文字が混在しているものは変換できません。")

        delimiter = "\t" if has_tab else ","
        self.raw_header_list: list[str] = next(
            csv.reader([first_line.rstrip("\r\n")], delimiter=delimiter),
            [],
        )

        counter = Counter(self.raw_header_list)
        self.header_list: list[tuple[int, str]] = []
        self.header_dict: dict[str, int] = {}

        for index, name in enumerate(self.raw_header_list):
            self.header_list.append((index, name))
            if counter[name] > 1:
                # 重複したキーは辞書から取り除く
                self.header_dict.pop(name, None)
            else:
                self.header_dict[name] = index

    def show_header(self) -> None:
        """ヘッダーのインデックスとキー名を標準出力に表示する。"""
        for row in self.header_list:
            print("\t".join(str(v) for v in row))

    def write_header(self, filename: Path | None = None) -> Path:
        """ヘッダーのインデックス情報をTSVファイルとして書き出す。

        Args:
            filename: 出力先パス（pathlib.Path）。省略時は読み込んだファイルと
                同じ場所に ``<元ファイル名>_header.txt`` を作成する。
                拡張子が無い場合は ``.txt`` を付与する。

        Returns:
            書き出したファイルのパス。
        """
        if filename is None:
            output = self.filepath.with_name(f"{self.filepath.stem}_header.txt")
        else:
            output = require_path(filename, "filename")
            if output.suffix == "":
                output = output.with_suffix(".txt")

        with output.open(mode="w", encoding="utf-8", newline="") as f:
            csv.writer(f, delimiter="\t", lineterminator="\n").writerows(self.header_list)
        return output

    def get_index(self, key: str) -> int:
        """ヘッダーのキー名からインデックス番号を取得する。

        Args:
            key: ヘッダーのキー名。

        Returns:
            インデックス番号。

        Raises:
            KeyError: キーが存在しない、またはヘッダー内で重複している場合。
        """
        if key in self.header_dict:
            return self.header_dict[key]
        raise KeyError(f"指定のキー:「{key}」は存在しないか、ヘッダー内で重複しています。")
