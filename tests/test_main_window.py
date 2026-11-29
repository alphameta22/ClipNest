"""Exercise actual Qt controls without reading the user's clipboard."""

import pytest
from PySide6.QtCore import QMimeData, Qt, QUrl
from PySide6.QtGui import QImage
from PySide6.QtTest import QTest

from clipnest.main_window import INTERNAL_COPY_MIME, MainWindow


def click(button):
    QTest.mouseClick(button, Qt.MouseButton.LeftButton)


def test_startup_does_not_read_existing_clipboard(app, clipboard):
    clipboard.setText("already on the clipboard")
    window = MainWindow(clipboard=clipboard)
    try:
        assert clipboard.reads == 0
        assert window.history.items == ()
        assert not window.copy_button.isEnabled()
        assert not window.delete_button.isEnabled()
        assert not window.clear_button.isEnabled()
    finally:
        window.close()


def test_changes_appear_newest_first_with_full_plain_text(window, clipboard):
    text = "<b>This stays plain text</b>\n中文 🐍\n    indentation"
    clipboard.setText(text)
    assert window.preview.toPlainText() == text
    assert window.preview.isReadOnly()
    clipboard.setText("newest")
    assert window.history_list.count() == 2
    assert window.history_list.item(0).text().startswith("newest")
    # An incoming clip does not replace a preview the user is already reading.
    assert window.preview.toPlainText() == text
    window.history_list.setCurrentRow(0)
    assert window.preview.toPlainText() == "newest"


def test_empty_and_repeated_signals_do_not_add_clips(window, clipboard):
    clipboard.setText(" \n\t")
    assert window.history_list.count() == 0
    clipboard.setText("one")
    clipboard.setText("one")
    assert window.history_list.count() == 1


def test_older_clip_can_be_copied_without_creating_a_duplicate(window, clipboard):
    clipboard.setText("older")
    clipboard.setText("newer")
    window.history_list.setCurrentRow(1)
    click(window.copy_button)
    assert clipboard.mime.text() == "older"
    assert clipboard.mime.hasFormat(INTERNAL_COPY_MIME)
    assert len(window.history.items) == 2
    # Some platforms deliver an additional notification after setMimeData returns.
    clipboard.dataChanged.emit()
    assert len(window.history.items) == 2
    clipboard.setText("older")  # A fresh external copy has no internal marker.
    assert len(window.history.items) == 3


def test_pause_does_not_read_or_catch_up_clipboard(window, clipboard):
    clipboard.setText("before")
    click(window.pause_button)
    reads_before = clipboard.reads
    clipboard.setText("private while paused")
    assert clipboard.reads == reads_before
    assert "Paused" in window.status_label.text()
    assert window.pause_button.text() == "Resume"
    click(window.pause_button)
    assert clipboard.reads == reads_before
    assert len(window.history.items) == 1
    clipboard.setText("after")
    assert [entry.text for entry in window.history.items] == ["after", "before"]


def test_copy_is_available_while_listening_is_paused(window, clipboard):
    clipboard.setText("saved")
    click(window.pause_button)
    clipboard.setText("other")
    click(window.copy_button)
    assert clipboard.mime.text() == "saved"
    assert len(window.history.items) == 1


def test_delete_after_search_targets_the_selected_id(window, clipboard):
    clipboard.setText("delete this")
    clipboard.setText("keep this")
    window.search_input.setText("DELETE")
    assert window.history_list.count() == 1
    assert window.preview.toPlainText() == "delete this"
    click(window.delete_button)
    assert [entry.text for entry in window.history.items] == ["keep this"]
    assert window.preview.toPlainText() == ""
    assert not window.copy_button.isEnabled()
    window.search_input.clear()
    assert window.preview.toPlainText() == "keep this"


def test_clear_is_one_click_and_leaves_system_clipboard_unchanged(window, clipboard):
    clipboard.setText("one")
    clipboard.setText("two")
    click(window.clear_button)
    assert window.history.items == ()
    assert window.history_list.count() == 0
    assert window.preview.toPlainText() == ""
    assert clipboard.mime.text() == "two"
    assert not window.copy_button.isEnabled()
    assert not window.delete_button.isEnabled()


@pytest.mark.parametrize("kind", ["files", "image", "binary"])
def test_non_text_clipboards_are_ignored_even_if_files_have_text(window, clipboard, kind):
    mime = QMimeData()
    if kind == "files":
        mime.setUrls([QUrl.fromLocalFile("C:/example.txt")])
        mime.setText("C:/example.txt")
    elif kind == "image":
        mime.setImageData(QImage(2, 2, QImage.Format.Format_RGB32))
        mime.setText("image alternative text")
    else:
        mime.setData("application/octet-stream", b"data")
    clipboard.setMimeData(mime)
    assert window.history.items == ()


def test_clipboard_read_failure_is_recoverable_and_does_not_log_content(window, clipboard, capsys):
    clipboard.fail_read = True
    clipboard.dataChanged.emit()
    assert window.history.items == ()
    assert "unavailable" in window.feedback_label.text()
    clipboard.fail_read = False
    clipboard.setText("recovered")
    assert window.preview.toPlainText() == "recovered"
    captured = capsys.readouterr()
    assert "recovered" not in captured.out + captured.err


def test_missing_clipboard_data_is_handled(window, clipboard):
    clipboard.dataChanged.emit()
    assert window.history.items == ()
    assert "unavailable" in window.feedback_label.text()


def test_copy_failure_does_not_claim_success(window, clipboard):
    clipboard.setText("sample")
    clipboard.fail_write = True
    click(window.copy_button)
    assert "Couldn't copy" in window.feedback_label.text()
    assert len(window.history.items) == 1


def test_silent_copy_failure_is_detected(window, clipboard, monkeypatch):
    clipboard.setText("selected")
    clipboard.setText("current clipboard")
    window.history_list.setCurrentRow(1)
    monkeypatch.setattr(clipboard, "setMimeData", lambda mime: None)
    click(window.copy_button)
    assert "Couldn't copy" in window.feedback_label.text()


def test_windows_line_endings_survive_copying(window, clipboard):
    text = "first\r\nsecond\r\n"
    clipboard.setText(text)
    assert window.history.items[0].text == text
    click(window.copy_button)
    assert clipboard.mime.text() == text


def test_close_clears_history_and_disconnects_listener(window, clipboard):
    clipboard.setText("session only")
    window.close()
    assert window.history.items == ()
    assert window.preview.toPlainText() == ""
    clipboard.setText("after close")
    assert window.history.items == ()


def test_limit_remains_100_in_the_window(window, clipboard):
    for number in range(105):
        clipboard.setText(f"clip {number}")
    assert window.history_list.count() == 100
    assert window.history.items[-1].text == "clip 5"
    assert window.count_label.text() == "100 / 100"


@pytest.mark.parametrize("size", [(760, 520), (1080, 720), (1440, 900)])
def test_layout_resizes_without_losing_actions(window, app, size):
    window.resize(*size)
    app.processEvents()
    assert window.splitter.sizes()[0] >= 260
    assert window.splitter.sizes()[1] >= 300
    for button in [window.pause_button, window.copy_button, window.delete_button]:
        assert button.isVisible()
        assert button.parentWidget().rect().contains(button.geometry())


def test_long_multiline_text_is_displayed_and_copied_in_full(window, clipboard):
    text = "line with 中文 and emoji 🐍\n" * 5_000
    clipboard.setText(text)
    assert window.preview.toPlainText() == text
    assert len(window.history_list.item(0).text()) < 120
    click(window.copy_button)
    assert clipboard.mime.text() == text
