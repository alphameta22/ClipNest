"""Opt-in Windows message delivery with a synthetic clipboard and no OS keystrokes."""

from ctypes import wintypes
import os
import sys
import time

import pytest
from PySide6.QtCore import QSettings, Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QLineEdit

from clipnest.global_shortcut import WM_HOTKEY


pytestmark = pytest.mark.skipif(
    sys.platform != "win32" or os.environ.get("CLIPNEST_TEST_NATIVE_SHORTCUT") != "1",
    reason="Opt-in Windows hotkey integration test",
)


def test_registered_hotkey_reaches_hidden_window_and_is_released(app, window, clipboard, tmp_path):
    assert app.platformName() == "windows"
    settings = tmp_path / "settings.ini"
    config = QSettings(str(settings), QSettings.Format.IniFormat)
    config.setValue("shortcut", "Ctrl+Alt+Shift+9")
    config.sync()
    window.enable_shortcut(settings)
    binding = window.shortcut
    assert not binding.error, binding.error
    api = binding.api
    api.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    target = QLineEdit()
    target.setWindowTitle("ClipNest test destination")
    try:
        # Windows must reject the same combination on a second registration.
        assert not api.RegisterHotKey(None, 101, 7, ord("9"))
        window.hide()
        target.show()
        target.activateWindow()
        api.SetForegroundWindow(int(target.winId()))
        assert QTest.qWaitForWindowActive(target, 3000)
        # A synthetic WM_HOTKEY does not grant Windows foreground permission.
        # Only assert the actual foreground round trip if the OS allowed it.
        target_in_front = api.GetForegroundWindow() == int(target.winId())
        clipboard.setText("synthetic first")
        clipboard.setText("synthetic second")
        # Exercise real Qt/Win32 dispatch without injecting desktop keyboard events.
        assert api.PostMessageW(binding.hwnd, WM_HOTKEY, binding._registered_id, (ord("9") << 16) | 7)
        panel = window.quick_panel
        # The native handle is created lazily when the queued callback shows the panel.
        deadline = time.monotonic() + 3
        while not panel.isVisible() and time.monotonic() < deadline:
            QTest.qWait(20)
        assert panel.isVisible()
        assert QTest.qWaitForWindowActive(panel, 3000)
        assert panel.search.hasFocus() and not window.isVisible()
        if target_in_front:
            assert api.GetForegroundWindow() == int(panel.winId())
        QTest.keyClick(panel.search, Qt.Key.Key_Down)
        QTest.keyClick(panel.search, Qt.Key.Key_Return)
        assert clipboard.mime.text() == "synthetic first"
        assert not panel.isVisible()
        if target_in_front:
            assert QTest.qWaitForWindowActive(target, 3000)
            assert api.GetForegroundWindow() == int(target.winId())
        window.close()
        assert api.RegisterHotKey(None, 101, 7, ord("9"))
    finally:
        api.UnregisterHotKey(None, 101)
        target.close()
        window.cleanup()
