"""Use an offscreen Qt window and a fake clipboard for ordinary tests."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import QMimeData, QObject, Signal

from clipnest.main import create_application
from clipnest.main_window import MainWindow


class FakeClipboard(QObject):
    """The few QClipboard methods used by the window, without OS access."""

    dataChanged = Signal()

    def __init__(self):
        super().__init__()
        self.mime = None
        self.reads = 0
        self.fail_read = False
        self.fail_write = False

    def mimeData(self):
        self.reads += 1
        if self.fail_read:
            raise RuntimeError("Clipboard busy")
        return self.mime

    def setMimeData(self, mime):
        if self.fail_write:
            raise RuntimeError("Clipboard busy")
        self.mime = mime
        self.dataChanged.emit()

    def setText(self, text):
        mime = QMimeData()
        mime.setText(text)
        self.setMimeData(mime)


@pytest.fixture(scope="session")
def app():
    application = create_application([])
    application.setQuitOnLastWindowClosed(False)
    yield application


@pytest.fixture
def clipboard(app):
    return FakeClipboard()


@pytest.fixture
def window(app, clipboard):
    widget = MainWindow(clipboard=clipboard)
    widget.show()
    app.processEvents()
    yield widget
    if not widget._closed:
        widget.close()
    widget.deleteLater()
    app.processEvents()
