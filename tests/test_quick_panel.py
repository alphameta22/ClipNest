"""Exercise key and mouse interactions with synthetic, in-memory clipboard data."""

import pytest
from PySide6.QtCore import QPoint, QRect, Qt
from PySide6.QtGui import QInputMethodEvent
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication

from clipnest.main_window import INTERNAL_COPY_MIME
from clipnest.quick_panel import panel_geometry


def open_panel(window):
    QTest.mouseClick(window.panel_button, Qt.MouseButton.LeftButton)
    QApplication.processEvents()
    panel = window.quick_panel
    assert panel.isVisible()
    return panel


def test_keyboard_search_and_copy_original_preserves_main_view(window, clipboard):
    original = "  first line\r\n" + "more text " * 50 + "FindME 中文\r\n"
    clipboard.setText(original)
    clipboard.setText("newer findme")
    clipboard.setText("unrelated")
    window.search_input.setText("unrelated")
    panel = open_panel(window)
    assert panel.search.hasFocus()
    assert panel.results.count() == 3
    QTest.keyClicks(panel.search, "findme")
    assert panel.results.count() == 2 and panel.results.currentRow() == 0
    assert "FindME 中文" in panel.results.item(1).text()
    QTest.keyClick(panel.search, Qt.Key.Key_Down)
    assert panel.results.currentRow() == 1 and panel.search.hasFocus()
    QTest.keyClick(panel.search, Qt.Key.Key_Return)
    assert not panel.isVisible()
    assert clipboard.mime.text() == original
    assert clipboard.mime.hasFormat(INTERNAL_COPY_MIME)
    assert len(window.history.items) == 3
    assert window.search_input.text() == "unrelated"
    assert window.preview.toPlainText() == "unrelated"
    assert panel.results.count() == 0 and panel.search.text() == ""


def test_incoming_copy_preserves_selection_and_escape_cancels(window, clipboard):
    clipboard.setText("older")
    clipboard.setText("newer")
    panel = open_panel(window)
    QTest.keyClick(panel.search, Qt.Key.Key_Down)
    selected = panel.results.selected_id()
    clipboard.setText("newest")
    assert panel.results.currentRow() == 2
    assert panel.results.selected_id() == selected
    QTest.keyClick(panel.search, Qt.Key.Key_Up)
    assert panel.results.currentRow() == 1
    QTest.keyClick(panel.search, Qt.Key.Key_Escape)
    assert not panel.isVisible() and clipboard.mime.text() == "newest"
    assert open_panel(window).results.currentRow() == 0


def test_empty_results_cannot_overwrite_clipboard(window, clipboard):
    panel = open_panel(window)
    assert panel.empty.isVisible()
    QTest.keyClick(panel.search, Qt.Key.Key_Return)
    assert panel.isVisible() and clipboard.mime is None
    clipboard.setText("saved")
    panel.search.setText("no match")
    assert "No matching" in panel.empty.text()
    QTest.keyClick(panel.search, Qt.Key.Key_Return)
    assert panel.isVisible() and clipboard.mime.text() == "saved"
    panel.search.clear()
    window.clear_button.click()
    assert panel.results.count() == 0 and panel.empty.isVisible()


@pytest.mark.parametrize("silent", [True, False])
def test_failed_write_keeps_selection_for_retry(window, clipboard, monkeypatch, silent):
    clipboard.setText("old")
    clipboard.setText("current")
    panel = open_panel(window)
    panel.search.setText("old")
    with monkeypatch.context() as patch:
        if silent:
            patch.setattr(clipboard, "setMimeData", lambda mime: None)
        else:
            patch.setattr(clipboard, "fail_write", True)
        QTest.keyClick(panel.search, Qt.Key.Key_Return)
        assert panel.isVisible() and "Couldn't copy" in panel.caption.text()
        assert panel.search.text() == "old"
        assert clipboard.mime.text() == "current"
    QTest.keyClick(panel.search, Qt.Key.Key_Enter)
    assert clipboard.mime.text() == "old"
    assert not panel.isVisible()


def test_click_while_paused_copies_without_resuming(window, clipboard, app):
    clipboard.setText("recorded")
    panel = open_panel(window)
    window.set_paused(True)
    assert "Paused" in panel.status.text()
    reads = clipboard.reads
    clipboard.setText("ignored")
    app.processEvents()
    assert clipboard.reads == reads
    item = panel.results.item(0)
    QTest.mouseClick(panel.results.viewport(), Qt.MouseButton.LeftButton,
                     pos=panel.results.visualItemRect(item).center())
    assert not panel.isVisible()
    assert clipboard.mime.text() == "recorded"
    assert window.history.paused and len(window.history.items) == 1


def test_input_method_composition_does_not_commit_a_clip(window, clipboard):
    clipboard.setText("first")
    clipboard.setText("second")
    panel = open_panel(window)
    QApplication.sendEvent(panel.search, QInputMethodEvent("zhong", []))
    QTest.keyClick(panel.search, Qt.Key.Key_Down)
    QTest.keyClick(panel.search, Qt.Key.Key_Return)
    assert panel.isVisible() and panel.results.currentRow() == 0
    assert clipboard.mime.text() == "second"


def test_switching_away_discards_query_and_exit_discards_results(window, clipboard, app):
    clipboard.setText("synthetic")
    panel = open_panel(window)
    panel.search.setText("synth")
    window.activateWindow()
    app.processEvents()
    assert not panel.isVisible() and not panel.search.text()
    window._toggle_panel()
    assert panel.isVisible()
    window._toggle_panel()
    assert not panel.isVisible()
    window._toggle_panel()
    window.cleanup()
    assert not panel.isVisible() and panel.results.count() == 0
    assert not window.history.items
    window.show_quick_panel()
    assert not panel.isVisible()


@pytest.mark.parametrize("switched_away", [True, False])
def test_focus_returns_only_when_panel_is_still_foreground(window, switched_away):
    class Foreground:
        active = 42

        def GetForegroundWindow(self):
            return self.active

        def SetForegroundWindow(self, handle):
            self.active = handle

    api = Foreground()
    window.quick_panel._api = api
    panel = open_panel(window)
    assert api.active == int(panel.winId())
    if switched_away:
        api.active = 456
    panel.dismiss()
    assert api.active == (456 if switched_away else 42)


@pytest.mark.parametrize("work_area", [
    QRect(0, 0, 1920, 1032), QRect(-1536, -240, 1536, 848), QRect(100, 32, 400, 390),
])
def test_panel_fits_the_correct_screen_including_taskbar_edges(work_area):
    for pos in [work_area.topLeft(), work_area.topRight(), work_area.bottomLeft(),
                work_area.bottomRight(), work_area.center(), work_area.bottomRight() + QPoint(0, 32)]:
        assert work_area.contains(panel_geometry(pos, work_area))
