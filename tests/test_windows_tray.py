"""Opt-in native tray/event-loop test; uses only synthetic in-memory clipboard data."""

import os
from pathlib import Path
import subprocess
import sys

import pytest


pytestmark = pytest.mark.skipif(
    sys.platform != "win32" or os.environ.get("CLIPNEST_TEST_NATIVE_TRAY") != "1",
    reason="Opt-in native Windows tray test",
)


def test_native_tray_exit_really_ends_the_process():
    script = """
import traceback
from PySide6.QtCore import QMimeData, QObject, QTimer, Signal
from PySide6.QtWidgets import QSystemTrayIcon
from clipnest.main import create_application
from clipnest.main_window import MainWindow
from clipnest.system_tray import SystemTray
class Clipboard(QObject):
    dataChanged = Signal()
    def setText(self, text):
        self.mime = QMimeData()
        self.mime.setText(text)
        self.dataChanged.emit()
    def mimeData(self):
        return self.mime
app = create_application([])
clipboard = Clipboard()
window = MainWindow(clipboard)
tray = SystemTray(app, window)
assert tray.available
app.setQuitOnLastWindowClosed(False)
app.aboutToQuit.connect(window.cleanup)
app.aboutToQuit.connect(tray.shutdown)
window.show()
def exercise():
    try:
        assert window.isVisible()
        clipboard.setText('synthetic before hide')
        window.close()
        assert not window.isVisible()
        clipboard.setText('synthetic while hidden')
        assert len(window.history.items) == 2
        tray.pause_action.trigger()
        clipboard.setText('synthetic paused')
        tray.resume_action.trigger()
        assert len(window.history.items) == 2
        tray.icon.activated.emit(QSystemTrayIcon.ActivationReason.DoubleClick)
        assert window.isVisible()
        tray.exit_action.trigger()
    except Exception:
        traceback.print_exc()
        app.exit(1)
QTimer.singleShot(200, exercise)
QTimer.singleShot(5000, lambda: app.exit(2))
result = app.exec()
assert window._closed and not window.history.items
assert not tray.icon.isVisible()
raise SystemExit(result)
"""
    result = subprocess.run(
        [sys.executable, "-c", script],
        cwd=Path(__file__).resolve().parents[1],
        env=dict(os.environ, QT_QPA_PLATFORM="windows"),
        capture_output=True,
        text=True,
        timeout=15,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    assert result.returncode == 0, result.stderr
