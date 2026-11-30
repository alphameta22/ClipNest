"""Opt-in Windows integration test; normal pytest runs never touch the OS clipboard."""

import os
import subprocess
import sys
import time
from uuid import uuid4

import pytest
from PySide6.QtCore import QMimeData
from PySide6.QtTest import QTest

from clipnest.main_window import MainWindow
from clipnest.system_tray import SystemTray


pytestmark = pytest.mark.skipif(
    sys.platform != "win32"
    or os.environ.get("CLIPNEST_TEST_SYSTEM_CLIPBOARD") != "1",
    reason="Opt-in test temporarily uses the Windows system clipboard",
)


def external_copy(text):
    """A separate Qt process represents another application's copy action."""
    code = """
import sys
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication
app = QApplication([])
app.clipboard().setText(sys.argv[1])
QTimer.singleShot(250, app.quit)
app.exec()
"""
    environment = dict(os.environ, QT_QPA_PLATFORM="windows")
    process = subprocess.Popen(
        [sys.executable, "-c", code, text],
        env=environment,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    deadline = time.monotonic() + 10
    try:
        while process.poll() is None and time.monotonic() < deadline:
            QTest.qWait(20)
        assert process.poll() == 0, "External clipboard writer did not finish successfully"
        QTest.qWait(100)
    finally:
        if process.poll() is None:
            process.kill()
        process.communicate(timeout=5)


def test_real_windows_clipboard_round_trip(app):
    assert app.platformName() == "windows", "Set QT_QPA_PLATFORM=windows for this test"
    clipboard = app.clipboard()
    # Keep the backup in RAM only; never print it or write it into test artifacts.
    backup = QMimeData()
    original = clipboard.mimeData()
    if original is not None:
        for mime_format in original.formats():
            backup.setData(mime_format, original.data(mime_format))

    token = uuid4().hex
    texts = [f"ClipNest test {token}: {number}\n中文 / multiline" for number in range(4)]
    window = MainWindow()
    tray = SystemTray(app, window)
    window.show()
    try:
        assert tray.available, "This integration test requires the Windows system tray"
        assert window.history.items == ()
        external_copy(texts[0])
        assert [entry.text for entry in window.history.items] == [texts[0]]
        external_copy(texts[0])
        assert len(window.history.items) == 1
        window.close()
        assert not window.isVisible()
        external_copy(texts[1])
        assert len(window.history.items) == 2
        window.history_list.setCurrentRow(1)
        window.copy_button.click()
        QTest.qWait(100)
        assert clipboard.text() == texts[0]
        assert len(window.history.items) == 2
        assert window.feedback_label.text() == "Copied to clipboard."

        tray.pause_action.trigger()
        external_copy(texts[2])
        assert len(window.history.items) == 2
        tray.resume_action.trigger()
        QTest.qWait(100)
        assert len(window.history.items) == 2
        external_copy(texts[3])
        assert len(window.history.items) == 3
        tray.show_action.trigger()
        assert window.isVisible()
        window.clear_button.click()
        assert window.history.items == ()
        assert clipboard.text() == texts[3]
    finally:
        window.cleanup()
        tray.shutdown()
        window.close()
        # If the user copied something new during the test, leave their new copy alone.
        if clipboard.text() in texts:
            clipboard.setMimeData(backup)
            QTest.qWait(100)
        window.deleteLater()
        tray.deleteLater()
        app.processEvents()
