"""標準ライブラリのみで動作するクリップボード機能。"""

from __future__ import annotations

import csv
import ctypes
import io
import os
import shutil
import subprocess
import sys
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Any

from .exceptions import ClipboardUnavailableError
from .parsers import parse_lines_to_list, parse_tsv_text_to_rows


def _normalize_newlines(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _rows_to_tsv(rows: Iterable[Iterable[Any]]) -> str:
    buffer = io.StringIO()
    csv.writer(buffer, delimiter="\t", lineterminator="\n").writerows(rows)
    return buffer.getvalue().removesuffix("\n")


def _run_clipboard_command(
    args: list[str],
    input_text: str | None = None,
) -> str:
    try:
        completed = subprocess.run(
            args,
            input=input_text,
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
    except FileNotFoundError as exc:
        raise ClipboardUnavailableError(
            f"クリップボードコマンドが見つかりません: {args[0]}"
        ) from exc
    except subprocess.CalledProcessError as exc:
        stderr = (exc.stderr or "").strip()
        raise ClipboardUnavailableError(
            f"クリップボードコマンドが失敗しました: {args[0]} {stderr}".strip()
        ) from exc
    return completed.stdout


def _read_windows() -> str:
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    cf_unicodetext = 13

    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.OpenClipboard.restype = wintypes.BOOL
    user32.GetClipboardData.argtypes = [wintypes.UINT]
    user32.GetClipboardData.restype = wintypes.HANDLE
    user32.CloseClipboard.argtypes = []
    user32.CloseClipboard.restype = wintypes.BOOL
    kernel32.GlobalLock.argtypes = [wintypes.HANDLE]
    kernel32.GlobalLock.restype = ctypes.c_void_p
    kernel32.GlobalUnlock.argtypes = [wintypes.HANDLE]
    kernel32.GlobalUnlock.restype = wintypes.BOOL

    if not user32.OpenClipboard(None):
        raise ClipboardUnavailableError(
            f"クリップボードを開けませんでした (error={ctypes.get_last_error()})"
        )
    try:
        handle = user32.GetClipboardData(cf_unicodetext)
        if not handle:
            return ""
        pointer = kernel32.GlobalLock(handle)
        if not pointer:
            raise ClipboardUnavailableError(
                f"クリップボードのメモリをロックできませんでした (error={ctypes.get_last_error()})"
            )
        try:
            return ctypes.wstring_at(pointer)
        finally:
            kernel32.GlobalUnlock(handle)
    finally:
        user32.CloseClipboard()


def _write_windows(text: str) -> None:
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    cf_unicodetext = 13
    gmem_moveable = 0x0002

    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.OpenClipboard.restype = wintypes.BOOL
    user32.EmptyClipboard.argtypes = []
    user32.EmptyClipboard.restype = wintypes.BOOL
    user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    user32.SetClipboardData.restype = wintypes.HANDLE
    user32.CloseClipboard.argtypes = []
    user32.CloseClipboard.restype = wintypes.BOOL
    kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    kernel32.GlobalAlloc.restype = wintypes.HANDLE
    kernel32.GlobalLock.argtypes = [wintypes.HANDLE]
    kernel32.GlobalLock.restype = ctypes.c_void_p
    kernel32.GlobalUnlock.argtypes = [wintypes.HANDLE]
    kernel32.GlobalUnlock.restype = wintypes.BOOL
    kernel32.GlobalFree.argtypes = [wintypes.HANDLE]
    kernel32.GlobalFree.restype = wintypes.HANDLE

    windows_text = _normalize_newlines(text).replace("\n", "\r\n")
    buffer = ctypes.create_unicode_buffer(windows_text)
    size = ctypes.sizeof(buffer)

    if not user32.OpenClipboard(None):
        raise ClipboardUnavailableError(
            f"クリップボードを開けませんでした (error={ctypes.get_last_error()})"
        )
    try:
        user32.EmptyClipboard()
        handle = kernel32.GlobalAlloc(gmem_moveable, size)
        if not handle:
            raise ClipboardUnavailableError(
                f"クリップボード用メモリを確保できませんでした (error={ctypes.get_last_error()})"
            )
        pointer = kernel32.GlobalLock(handle)
        if not pointer:
            kernel32.GlobalFree(handle)
            raise ClipboardUnavailableError(
                f"クリップボード用メモリをロックできませんでした (error={ctypes.get_last_error()})"
            )
        try:
            ctypes.memmove(pointer, ctypes.addressof(buffer), size)
        finally:
            kernel32.GlobalUnlock(handle)

        if not user32.SetClipboardData(cf_unicodetext, handle):
            kernel32.GlobalFree(handle)
            raise ClipboardUnavailableError(
                f"クリップボードに書き込めませんでした (error={ctypes.get_last_error()})"
            )
    finally:
        user32.CloseClipboard()


def _read_macos() -> str:
    return _run_clipboard_command(["/usr/bin/pbpaste"])


def _write_macos(text: str) -> None:
    _run_clipboard_command(["/usr/bin/pbcopy"], input_text=text)


def _read_tkinter() -> str:
    try:
        import tkinter as tk
    except ImportError as exc:
        raise ClipboardUnavailableError(
            "tkinter が利用できないためクリップボードにアクセスできません。"
        ) from exc

    try:
        root = tk.Tk()
    except tk.TclError as exc:
        raise ClipboardUnavailableError(
            "ディスプレイに接続できないためクリップボードにアクセスできません。"
        ) from exc

    try:
        root.withdraw()
        try:
            return str(root.clipboard_get())
        except tk.TclError as exc:
            raise ClipboardUnavailableError(
                "クリップボードからテキストを取得できませんでした。"
            ) from exc
    finally:
        root.destroy()


def _write_tkinter(text: str) -> None:
    try:
        import tkinter as tk
    except ImportError as exc:
        raise ClipboardUnavailableError(
            "tkinter が利用できないためクリップボードにアクセスできません。"
        ) from exc

    try:
        root = tk.Tk()
    except tk.TclError as exc:
        raise ClipboardUnavailableError(
            "ディスプレイに接続できないためクリップボードにアクセスできません。"
        ) from exc

    try:
        root.withdraw()
        try:
            root.clipboard_clear()
            root.clipboard_append(text)
            root.update()
        except tk.TclError as exc:
            raise ClipboardUnavailableError(
                "クリップボードにテキストを書き込めませんでした。"
            ) from exc
    finally:
        root.destroy()


def _read_linux() -> str:
    if os.environ.get("WAYLAND_DISPLAY") and shutil.which("wl-paste"):
        return _run_clipboard_command(["wl-paste", "--no-newline"])
    if shutil.which("xclip"):
        return _run_clipboard_command(["xclip", "-selection", "clipboard", "-out"])
    if shutil.which("xsel"):
        return _run_clipboard_command(["xsel", "--clipboard", "--output"])
    return _read_tkinter()


def _write_linux(text: str) -> None:
    if os.environ.get("WAYLAND_DISPLAY") and shutil.which("wl-copy"):
        _run_clipboard_command(["wl-copy"], input_text=text)
        return
    if shutil.which("xclip"):
        _run_clipboard_command(
            ["xclip", "-selection", "clipboard", "-in"],
            input_text=text,
        )
        return
    if shutil.which("xsel"):
        _run_clipboard_command(
            ["xsel", "--clipboard", "--input"],
            input_text=text,
        )
        return
    _write_tkinter(text)


@dataclass(frozen=True)
class _Backend:
    name: str
    read: Callable[[], str]
    write: Callable[[str], None]


def _resolve_backend() -> _Backend:
    if sys.platform == "win32":
        return _Backend("windows", _read_windows, _write_windows)
    if sys.platform == "darwin":
        return _Backend("macos", _read_macos, _write_macos)
    return _Backend("linux", _read_linux, _write_linux)


def read_clipboard_text() -> str:
    """クリップボードのテキストを読み取る。

    改行コードは ``"\\n"`` に正規化して返す。

    Returns:
        クリップボードのテキスト。空の場合は空文字。

    Raises:
        ClipboardUnavailableError: クリップボードを利用できない場合。
    """
    backend = _resolve_backend()
    try:
        text = backend.read()
    except ClipboardUnavailableError:
        raise
    except OSError as exc:
        raise ClipboardUnavailableError(
            f"クリップボードの読み取りに失敗しました ({backend.name}): {exc}"
        ) from exc
    return _normalize_newlines(text)


def write_clipboard_text(text: str) -> None:
    """テキストをクリップボードに書き込む。

    Args:
        text: 書き込む文字列。

    Raises:
        TypeError: ``text`` が文字列でない場合。
        ClipboardUnavailableError: クリップボードを利用できない場合。
    """
    if not isinstance(text, str):
        raise TypeError(f"text は str である必要があります: {type(text)}")

    backend = _resolve_backend()
    try:
        backend.write(_normalize_newlines(text))
    except ClipboardUnavailableError:
        raise
    except OSError as exc:
        raise ClipboardUnavailableError(
            f"クリップボードへの書き込みに失敗しました ({backend.name}): {exc}"
        ) from exc


def read_clipboard_lines() -> list[str]:
    """クリップボードのテキストを1次元リストとして読み取る。

    各行の前後の空白は除去し、空行は除く。

    Returns:
        行ごとの文字列からなるリスト。
    """
    return parse_lines_to_list(read_clipboard_text())


def read_clipboard_rows() -> list[list[str]]:
    """クリップボードのタブ区切りテキストを2次元リストとして読み取る。

    Excelからコピーした表をそのまま2次元リストとして取得できる。

    Returns:
        行ごとのセル文字列からなる2次元リスト。
    """
    return parse_tsv_text_to_rows(read_clipboard_text())


def write_clipboard_lines(lines: Iterable[Any]) -> None:
    """リストを1列のテキストとしてクリップボードに書き込む。

    Excelに貼り付けると1列として展開される。

    Args:
        lines: 書き込む要素の列。
    """
    write_clipboard_text(_rows_to_tsv([value] for value in lines))


def write_clipboard_rows(rows: Iterable[Iterable[Any]]) -> None:
    """2次元リストをタブ区切りテキストとしてクリップボードに書き込む。

    Excelに貼り付けると表として展開される。

    Args:
        rows: 行ごとのセルからなる2次元データ。
    """
    write_clipboard_text(_rows_to_tsv(rows))
