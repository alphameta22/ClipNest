"""Test binding changes and Qt dispatch without reserving a system shortcut."""

import ctypes
from ctypes import wintypes

import pytest

from clipnest import global_shortcut
from clipnest.global_shortcut import DEFAULT_SHORTCUT, OFF, WM_HOTKEY, GlobalShortcut
from clipnest.shortcut_dialog import ShortcutDialog


class FakeWindows:
    def __init__(self):
        self.registered = {}
        self.busy = set()

    def RegisterHotKey(self, hwnd, binding, modifiers, key):
        if key in self.busy:
            return False
        self.registered[binding] = (modifiers, key)
        return True

    def UnregisterHotKey(self, hwnd, binding):
        del self.registered[binding]
        return True


@pytest.fixture
def windows(monkeypatch):
    api = FakeWindows()
    monkeypatch.setattr(global_shortcut, "windows_api", lambda: api)
    return api


def test_change_conflict_disable_restart_and_cleanup(app, windows, tmp_path):
    path = tmp_path / "settings.ini"
    shortcut = GlobalShortcut(42, lambda: None, path)
    try:
        assert shortcut.active == DEFAULT_SHORTCUT
        assert not path.exists()  # Default startup does not create a settings file.
        assert list(windows.registered.values()) == [(0x4003, ord("V"))]
        assert shortcut.change("Ctrl+Shift+7") == ""
        assert list(windows.registered.values()) == [(0x4006, ord("7"))]
        windows.busy.add(ord("X"))
        assert "unavailable" in shortcut.change("Alt+Shift+X")
        assert shortcut.change("Ctrl+C")
        assert list(windows.registered.values()) == [(0x4006, ord("7"))]
    finally:
        shortcut.close()
        shortcut.close()
    assert not windows.registered
    restored = GlobalShortcut(42, lambda: None, path)
    try:
        assert restored.active == "Ctrl+Shift+7"
        assert restored.change(OFF) == ""
        assert not windows.registered
    finally:
        restored.close()
    disabled = GlobalShortcut(42, lambda: None, path)
    assert disabled.active == OFF
    assert not windows.registered
    disabled.close()


def test_unavailable_at_start_can_be_retried(app, windows, tmp_path):
    windows.busy.add(ord("V"))
    binding = GlobalShortcut(42, lambda: None, tmp_path / "settings.ini")
    try:
        assert binding.active == OFF and binding.preferred == DEFAULT_SHORTCUT
        assert "unavailable" in binding.error
        windows.busy.clear()
        assert binding.change(DEFAULT_SHORTCUT) == ""
        assert binding.active == DEFAULT_SHORTCUT and not binding.error
    finally:
        binding.close()


def test_only_own_window_hotkey_reaches_callback(app, windows, tmp_path):
    triggered = []
    binding = GlobalShortcut(42, lambda: triggered.append(True), tmp_path / "settings.ini")
    try:
        msg = wintypes.MSG()
        msg.message = WM_HOTKEY
        msg.wParam = 12345
        address = ctypes.addressof(msg)
        msg.hWnd = 42
        binding.handle_message(b"windows_generic_MSG", address)
        msg.wParam = next(iter(windows.registered))
        binding.handle_message(b"windows_dispatcher_MSG", address)
        msg.hWnd = 123
        binding.handle_message(b"windows_generic_MSG", address)
        app.processEvents()
        assert not triggered
        msg.hWnd = 42
        binding.handle_message(b"windows_generic_MSG", address)
        app.processEvents()
        assert triggered == [True]
    finally:
        binding.close()


def test_settings_error_keeps_the_previous_binding(app, windows, tmp_path):
    invalid = tmp_path / "a-file"
    invalid.touch()
    binding = GlobalShortcut(42, lambda: None, invalid / "settings.ini")
    try:
        assert "Could not save" in binding.change("Ctrl+Shift+H")
        assert binding.active == DEFAULT_SHORTCUT
        assert list(windows.registered.values()) == [(0x4003, ord("V"))]
    finally:
        binding.close()


def test_dialog_conflict_retry_and_disable(window, windows, clipboard, tmp_path):
    path = tmp_path / "preferences.ini"
    clipboard.setText("synthetic-only-text")
    windows.busy.add(ord("V"))
    window.enable_shortcut(path)
    assert "unavailable" in window.shortcut_button.text()
    dialog = ShortcutDialog(window.shortcut, window)
    dialog.show()
    dialog.save_button.click()
    assert dialog.isVisible() and "unavailable" in dialog.message.text()
    dialog.key.setCurrentText("K")
    dialog.save_button.click()
    assert dialog.result() == dialog.DialogCode.Accepted
    assert window.shortcut.active == "Ctrl+Alt+K"
    assert "synthetic-only-text" not in path.read_text(encoding="utf-8")
    dialog = ShortcutDialog(window.shortcut, window)
    dialog.enabled.setChecked(False)
    dialog.save_button.click()
    assert window.shortcut.active == OFF and not windows.registered
    window.panel_button.click()
    assert window.quick_panel.isVisible()


def test_quitting_window_unregisters_the_key(window, windows, tmp_path):
    window.enable_shortcut(tmp_path / "settings.ini")
    assert len(windows.registered) == 1
    window.close()
    assert not windows.registered
