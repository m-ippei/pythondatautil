from collections.abc import Callable
from typing import Any

import pytest

from pythondatautil import ClipboardUnavailableError, read_clipboard, write_clipboard
from pythondatautil import clipboard as clipboard_module


def _fake_backend(
    read: Callable[[], str],
    write: Callable[[str], None],
) -> clipboard_module._Backend:
    return clipboard_module._Backend("fake", read, write)


def test_read_clipboard_normalizes_newlines(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    backend = _fake_backend(lambda: "a\r\nb\rc\n", lambda _: None)
    monkeypatch.setattr(clipboard_module, "_resolve_backend", lambda: backend)
    assert read_clipboard() == "a\nb\nc\n"


def test_write_clipboard_normalizes_newlines(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    captured: list[str] = []
    backend = _fake_backend(lambda: "", captured.append)
    monkeypatch.setattr(clipboard_module, "_resolve_backend", lambda: backend)
    write_clipboard("a\r\nb\rc")
    assert captured == ["a\nb\nc"]


def test_write_clipboard_requires_str(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    backend = _fake_backend(lambda: "", lambda _: None)
    monkeypatch.setattr(clipboard_module, "_resolve_backend", lambda: backend)
    with pytest.raises(TypeError):
        write_clipboard(123)  # type: ignore[arg-type]


def test_read_clipboard_oserror_wrapped(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail() -> str:
        raise OSError("boom")

    backend = _fake_backend(fail, lambda _: None)
    monkeypatch.setattr(clipboard_module, "_resolve_backend", lambda: backend)
    with pytest.raises(ClipboardUnavailableError):
        read_clipboard()


def test_write_clipboard_oserror_wrapped(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fail(_: str) -> None:
        raise OSError("boom")

    backend = _fake_backend(lambda: "", fail)
    monkeypatch.setattr(clipboard_module, "_resolve_backend", lambda: backend)
    with pytest.raises(ClipboardUnavailableError):
        write_clipboard("x")


def test_clipboard_unavailable_propagated(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def unavailable() -> str:
        raise ClipboardUnavailableError("no clipboard")

    backend = _fake_backend(unavailable, lambda _: None)
    monkeypatch.setattr(clipboard_module, "_resolve_backend", lambda: backend)
    with pytest.raises(ClipboardUnavailableError, match="no clipboard"):
        read_clipboard()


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


def test_linux_tkinter_fallback(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.delenv("WAYLAND_DISPLAY", raising=False)
    monkeypatch.setattr(clipboard_module.shutil, "which", lambda _: None)
    monkeypatch.setattr(clipboard_module, "_read_tkinter", lambda: "tk")
    monkeypatch.setattr(clipboard_module, "_write_tkinter", lambda _: None)
    assert clipboard_module._read_linux() == "tk"
    clipboard_module._write_linux("x")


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


def test_run_clipboard_command_missing(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(*_: Any, **__: Any) -> Any:
        raise FileNotFoundError

    monkeypatch.setattr(clipboard_module.subprocess, "run", fail)
    with pytest.raises(ClipboardUnavailableError):
        clipboard_module._run_clipboard_command(["missing-tool"])


def test_run_clipboard_command_failed(monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(*_: Any, **__: Any) -> Any:
        raise clipboard_module.subprocess.CalledProcessError(1, ["tool"], stderr="bad")

    monkeypatch.setattr(clipboard_module.subprocess, "run", fail)
    with pytest.raises(ClipboardUnavailableError, match="bad"):
        clipboard_module._run_clipboard_command(["tool"])
