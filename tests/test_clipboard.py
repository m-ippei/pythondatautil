from collections.abc import Callable
from typing import Any

import pytest

from pythondatautil import (
    ClipboardUnavailableError,
    read_clipboard_lines,
    read_clipboard_rows,
    read_clipboard_text,
    write_clipboard_lines,
    write_clipboard_rows,
    write_clipboard_text,
)
from pythondatautil import clipboard as clipboard_module


# テスト用に、任意の読み書き処理で構成した偽のクリップボードバックエンドを作る
def _fake_backend(
    read: Callable[[], str],
    write: Callable[[str], None],
) -> clipboard_module._Backend:
    return clipboard_module._Backend("fake", read, write)


# メモリ上の辞書をクリップボードの代わりとして差し込み、その保存先を返す
def _install_storage(
    monkeypatch: pytest.MonkeyPatch,
) -> dict[str, str]:
    storage = {"value": ""}

    def read() -> str:
        return storage["value"]

    def write(text: str) -> None:
        storage["value"] = text

    backend = _fake_backend(read, write)
    monkeypatch.setattr(clipboard_module, "_resolve_backend", lambda: backend)
    return storage


# クリップボードから読み込んだテキストの CRLF・CR が LF に正規化されることを確認する
def test_read_clipboard_text_normalizes_newlines(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    backend = _fake_backend(lambda: "a\r\nb\rc\n", lambda _: None)
    monkeypatch.setattr(clipboard_module, "_resolve_backend", lambda: backend)
    assert read_clipboard_text() == "a\nb\nc\n"


# クリップボードへ書き込むテキストの改行が LF に正規化されることを確認する
def test_write_clipboard_text_normalizes_newlines(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: list[str] = []
    backend = _fake_backend(lambda: "", captured.append)
    monkeypatch.setattr(clipboard_module, "_resolve_backend", lambda: backend)
    write_clipboard_text("a\r\nb\rc")
    assert captured == ["a\nb\nc"]


# 文字列以外を書き込もうとすると TypeError になり、クリップボードは変更されないことを確認する
def test_write_clipboard_text_requires_str(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    storage = _install_storage(monkeypatch)
    with pytest.raises(TypeError):
        write_clipboard_text(123)  # type: ignore[arg-type]
    assert storage["value"] == ""


# 行リストを書き込んで読み戻すと、元の行リストと同じ内容になることを確認する
def test_clipboard_lines_roundtrip(monkeypatch: pytest.MonkeyPatch) -> None:
    storage = _install_storage(monkeypatch)
    write_clipboard_lines(["a", "b"])
    assert storage["value"] == "a\nb"
    assert read_clipboard_lines() == ["a", "b"]


# 数値など文字列以外の要素も文字列に変換して書き込まれることを確認する
def test_write_clipboard_lines_converts_values(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    storage = _install_storage(monkeypatch)
    write_clipboard_lines([1, 2])
    assert storage["value"] == "1\n2"


# 空の行リストを書き込むと空文字になり、読み戻すと空リストになることを確認する
def test_write_clipboard_lines_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    storage = _install_storage(monkeypatch)
    write_clipboard_lines([])
    assert storage["value"] == ""
    assert read_clipboard_lines() == []


# 2 次元リストをタブ区切りのテキストとして書き込み、同じ形で読み戻せることを確認する
def test_clipboard_rows_roundtrip(monkeypatch: pytest.MonkeyPatch) -> None:
    storage = _install_storage(monkeypatch)
    write_clipboard_rows([["a", "b"], ["1", "2"]])
    assert storage["value"] == "a\tb\n1\t2"
    assert read_clipboard_rows() == [["a", "b"], ["1", "2"]]


# タブ・改行・ダブルクォートを含むセルも引用符で囲まれ、正しく往復できることを確認する
def test_clipboard_rows_quotes_special_cells(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    storage = _install_storage(monkeypatch)
    rows = [["a\tb", "c\nd"], ['quote"x', "plain"]]
    write_clipboard_rows(rows)
    assert read_clipboard_rows() == rows
    assert storage["value"] != ""


# CRLF 改行のテキストから行リストを読み込むと、改行が残らず行ごとに分割されることを確認する
def test_read_clipboard_lines_crlf(monkeypatch: pytest.MonkeyPatch) -> None:
    backend = _fake_backend(lambda: "a\r\nb\r\n", lambda _: None)
    monkeypatch.setattr(clipboard_module, "_resolve_backend", lambda: backend)
    assert read_clipboard_lines() == ["a", "b"]


# CRLF 改行の TSV テキストから 2 次元リストを読み込めることを確認する
def test_read_clipboard_rows_crlf(monkeypatch: pytest.MonkeyPatch) -> None:
    backend = _fake_backend(lambda: "a\tb\r\n1\t2\r\n", lambda _: None)
    monkeypatch.setattr(clipboard_module, "_resolve_backend", lambda: backend)
    assert read_clipboard_rows() == [["a", "b"], ["1", "2"]]


# 読み込み時の OSError が ClipboardUnavailableError に変換されることを確認する
def test_read_clipboard_oserror_wrapped(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail() -> str:
        raise OSError("boom")

    backend = _fake_backend(fail, lambda _: None)
    monkeypatch.setattr(clipboard_module, "_resolve_backend", lambda: backend)
    with pytest.raises(ClipboardUnavailableError):
        read_clipboard_text()


# 書き込み時の OSError が ClipboardUnavailableError に変換されることを確認する
def test_write_clipboard_oserror_wrapped(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(_: str) -> None:
        raise OSError("boom")

    backend = _fake_backend(lambda: "", fail)
    monkeypatch.setattr(clipboard_module, "_resolve_backend", lambda: backend)
    with pytest.raises(ClipboardUnavailableError):
        write_clipboard_text("x")


# バックエンドが送出した ClipboardUnavailableError はメッセージを保ったまま伝わることを確認する
def test_clipboard_unavailable_propagated(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def unavailable() -> str:
        raise ClipboardUnavailableError("no clipboard")

    backend = _fake_backend(unavailable, lambda _: None)
    monkeypatch.setattr(clipboard_module, "_resolve_backend", lambda: backend)
    with pytest.raises(ClipboardUnavailableError, match="no clipboard"):
        read_clipboard_text()


# Windows バックエンドが tkinter を使い、書き込み時に改行を CRLF へ変換することを確認する
def test_windows_backend_uses_tkinter(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: list[str] = []
    monkeypatch.setattr(clipboard_module, "_read_tkinter", lambda: "tk-text")
    monkeypatch.setattr(clipboard_module, "_write_tkinter", captured.append)

    assert clipboard_module._read_windows() == "tk-text"
    clipboard_module._write_windows("a\nb")
    assert captured == ["a\r\nb"]


# 実行中の OS に応じて win32→windows, darwin→macos, linux→linux のバックエンドが選ばれることを確認する
@pytest.mark.parametrize(
    ("platform", "expected_name"),
    [("win32", "windows"), ("darwin", "macos"), ("linux", "linux")],
)
def test_resolve_backend(
    monkeypatch: pytest.MonkeyPatch, platform: str, expected_name: str
) -> None:
    monkeypatch.setattr(clipboard_module.sys, "platform", platform)
    backend = clipboard_module._resolve_backend()
    assert backend.name == expected_name


# Wayland 環境では wl-paste / wl-copy が優先して使われることを確認する
def test_linux_wayland_selection(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[tuple[list[str], str | None]] = []

    def fake_run(args: list[str], input_text: str | None = None) -> str:
        calls.append((args, input_text))
        return "clip"

    def fake_which(name: str) -> str | None:
        return name if name in {"wl-paste", "wl-copy"} else None

    monkeypatch.setenv("WAYLAND_DISPLAY", "wayland-0")
    monkeypatch.setattr(clipboard_module.shutil, "which", fake_which)
    monkeypatch.setattr(clipboard_module, "_run_clipboard_command", fake_run)

    assert clipboard_module._read_linux() == "clip"
    clipboard_module._write_linux("hello")
    assert calls == [
        (["wl-paste", "--no-newline"], None),
        (["wl-copy"], "hello"),
    ]


# Wayland でない環境で wl-paste がなく xclip がある場合、xclip が使われることを確認する
def test_linux_xclip_selection(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[tuple[list[str], str | None]] = []

    def fake_run(args: list[str], input_text: str | None = None) -> str:
        calls.append((args, input_text))
        return "clip"

    monkeypatch.delenv("WAYLAND_DISPLAY", raising=False)
    monkeypatch.setattr(
        clipboard_module.shutil,
        "which",
        lambda name: name if name == "xclip" else None,
    )
    monkeypatch.setattr(clipboard_module, "_run_clipboard_command", fake_run)

    assert clipboard_module._read_linux() == "clip"
    clipboard_module._write_linux("hello")
    assert calls == [
        (["xclip", "-selection", "clipboard", "-out"], None),
        (["xclip", "-selection", "clipboard", "-in"], "hello"),
    ]


# xclip がなく xsel だけがある環境では xsel が使われることを確認する
def test_linux_xsel_selection(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[tuple[list[str], str | None]] = []

    def fake_run(args: list[str], input_text: str | None = None) -> str:
        calls.append((args, input_text))
        return "clip"

    monkeypatch.delenv("WAYLAND_DISPLAY", raising=False)
    monkeypatch.setattr(
        clipboard_module.shutil,
        "which",
        lambda name: name if name == "xsel" else None,
    )
    monkeypatch.setattr(clipboard_module, "_run_clipboard_command", fake_run)

    assert clipboard_module._read_linux() == "clip"
    clipboard_module._write_linux("hello")
    assert calls == [
        (["xsel", "--clipboard", "--output"], None),
        (["xsel", "--clipboard", "--input"], "hello"),
    ]


# 外部コマンドが 1 つも見つからない場合は tkinter にフォールバックすることを確認する
def test_linux_tkinter_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("WAYLAND_DISPLAY", raising=False)
    monkeypatch.setattr(clipboard_module.shutil, "which", lambda _: None)
    monkeypatch.setattr(clipboard_module, "_read_tkinter", lambda: "tk")
    monkeypatch.setattr(clipboard_module, "_write_tkinter", lambda _: None)
    assert clipboard_module._read_linux() == "tk"
    clipboard_module._write_linux("x")


# macOS バックエンドが pbpaste / pbcopy を正しい引数で呼び出すことを確認する
def test_macos_commands(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[list[str], str | None]] = []

    def fake_run(args: list[str], input_text: str | None = None) -> str:
        calls.append((args, input_text))
        return "mac"

    monkeypatch.setattr(clipboard_module, "_run_clipboard_command", fake_run)
    assert clipboard_module._read_macos() == "mac"
    clipboard_module._write_macos("hello")
    assert calls == [
        (["/usr/bin/pbpaste"], None),
        (["/usr/bin/pbcopy"], "hello"),
    ]


# 実行するコマンドが存在しない場合に ClipboardUnavailableError になることを確認する
def test_run_clipboard_command_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(*_: Any, **__: Any) -> Any:
        raise FileNotFoundError

    monkeypatch.setattr(clipboard_module.subprocess, "run", fail)
    with pytest.raises(ClipboardUnavailableError):
        clipboard_module._run_clipboard_command(["missing-tool"])


# コマンドが非ゼロ終了した場合、標準エラーの内容を含む ClipboardUnavailableError になることを確認する
def test_run_clipboard_command_failed(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(*_: Any, **__: Any) -> Any:
        raise clipboard_module.subprocess.CalledProcessError(1, ["tool"], stderr="bad")

    monkeypatch.setattr(clipboard_module.subprocess, "run", fail)
    with pytest.raises(ClipboardUnavailableError, match="bad"):
        clipboard_module._run_clipboard_command(["tool"])
