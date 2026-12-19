"""Exercise real menus and windows with an isolated tray, never the OS clipboard."""

import pytest
from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QSystemTrayIcon

from clipnest import main_window, system_tray


class FakeTrayIcon(QObject):
    activated = Signal(object)
    ActivationReason = QSystemTrayIcon.ActivationReason
    MessageIcon = QSystemTrayIcon.MessageIcon
    available = True

    def __init__(self, parent=None):
        super().__init__(parent)
        self.visible = False
        self.messages = []

    @classmethod
    def isSystemTrayAvailable(cls):
        return cls.available

    def show(self):
        self.visible = True

    def hide(self):
        self.visible = False

    def isVisible(self):
        return self.visible

    def setIcon(self, icon):
        self.icon = icon

    def setToolTip(self, text):
        self.tooltip = text

    def setContextMenu(self, menu):
        self.menu = menu

    def showMessage(self, *args):
        self.messages.append(args)


@pytest.fixture
def fake_tray(monkeypatch):
    monkeypatch.setattr(FakeTrayIcon, "available", True)
    monkeypatch.setattr(system_tray, "QSystemTrayIcon", FakeTrayIcon)
    monkeypatch.setattr(main_window, "QSystemTrayIcon", FakeTrayIcon)


@pytest.fixture
def tray(app, window, fake_tray):
    controller = system_tray.SystemTray(app, window)
    yield controller
    controller.shutdown()
    window.cleanup()
    controller.deleteLater()
    app.processEvents()


def test_startup_keeps_window_visible_and_explains_background_state(window, tray):
    assert window.isVisible()
    assert tray.icon.isVisible()
    assert not tray.icon.icon.isNull()
    assert "Listening" in tray.icon.tooltip
    assert "Close hides to tray" in window.footer.text()
    assert tray.pause_action.isEnabled()
    assert not tray.resume_action.isEnabled()
    assert tray.exit_action.isEnabled()


def test_close_hides_but_keeps_recording_and_show_restores(window, clipboard, tray):
    clipboard.setText("before hiding")
    assert not window.close()  # The close event was ignored, not accepted.
    assert not window.isVisible()
    assert not window._closed
    clipboard.setText("while hidden")
    assert [entry.text for entry in window.history.items] == ["while hidden", "before hiding"]
    tray.show_action.trigger()
    assert window.isVisible()
    assert window.history_list.count() == 2


def test_pause_and_resume_from_tray_do_not_read_missed_copies(window, clipboard, tray):
    window.close()
    tray.pause_action.trigger()
    reads = clipboard.reads
    clipboard.setText("private while paused")
    assert clipboard.reads == reads
    assert window.history.items == ()
    assert "Paused" in window.status_label.text()
    assert "Paused" in tray.icon.tooltip
    assert not tray.pause_action.isEnabled()
    assert tray.resume_action.isEnabled()
    tray.resume_action.trigger()
    assert clipboard.reads == reads
    clipboard.setText("new copy")
    assert [entry.text for entry in window.history.items] == ["new copy"]


def test_window_pause_button_updates_tray(window, tray):
    window.pause_button.click()
    assert tray.status_action.text() == "Paused"
    assert tray.resume_action.isEnabled()
    window.pause_button.click()
    assert tray.status_action.text() == "Listening"
    assert tray.pause_action.isEnabled()


def test_quick_panel_works_while_main_window_is_in_tray(window, clipboard, tray):
    window.close()
    clipboard.setText("in tray")
    tray.quick_action.trigger()
    assert window.quick_panel.isVisible()
    assert not window.isVisible()
    assert window.quick_panel.results.count() == 1
    tray.pause_action.trigger()
    assert "Paused" in window.quick_panel.status.text()
    tray.show_action.trigger()
    assert window.isVisible() and not window.quick_panel.isVisible()


@pytest.mark.parametrize("minimized", [False, True])
def test_double_click_restores_hidden_or_minimized_window(window, tray, minimized):
    if minimized:
        window.showMinimized()
    else:
        window.close()
    tray.icon.activated.emit(QSystemTrayIcon.ActivationReason.DoubleClick)
    assert window.isVisible()
    assert not window.isMinimized()


def test_exit_cleans_up_and_requests_actual_application_quit(app, window, clipboard, tray, monkeypatch):
    quit_calls = []
    monkeypatch.setattr(app, "quit", lambda: quit_calls.append(True))
    clipboard.setText("session data")
    window._notify("feedback")
    window.close()
    tray.exit_action.trigger()
    assert quit_calls == [True]
    assert window._closed
    assert window.history.items == ()
    assert window.preview.toPlainText() == ""
    assert not window.feedback_timer.isActive()
    assert not tray.icon.isVisible()
    reads = clipboard.reads
    clipboard.setText("after exit")
    assert clipboard.reads == reads
    window.cleanup()  # aboutToQuit/finally may also request cleanup.
    tray.shutdown()


def test_hide_notice_is_once_and_never_contains_clipboard_text(window, clipboard, tray):
    clipboard.setText("sensitive sample")
    window.close()
    window.restore()
    window.close()
    assert len(tray.icon.messages) == 1
    assert "sensitive sample" not in str(tray.icon.messages)
    assert "sensitive sample" not in tray.icon.tooltip


def test_unavailable_tray_keeps_normal_close_behavior(app, window, fake_tray, monkeypatch):
    monkeypatch.setattr(FakeTrayIcon, "available", False)
    tray = system_tray.SystemTray(app, window)
    assert not tray.available
    assert tray.icon is None
    assert window.close()
    assert window._closed
    tray.shutdown()
    tray.deleteLater()


def test_lost_tray_does_not_leave_an_unreachable_background_window(window, tray, monkeypatch):
    monkeypatch.setattr(FakeTrayIcon, "available", False)
    closed = []
    window.closed.connect(lambda: closed.append(True))
    assert window.close()
    assert window._closed
    assert closed == [True]
