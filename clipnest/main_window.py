"""The window connects Qt clipboard events to the plain Python history."""

from pathlib import Path

from PySide6.QtCore import QMimeData, Qt, QTimer, Signal
from PySide6.QtGui import QClipboard, QCloseEvent
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
    QSplitter,
    QStackedWidget,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from clipnest.clip_list import ClipList
from clipnest.clipboard_history import ClipboardEntry, ClipboardHistory
from clipnest.global_shortcut import DEFAULT_SHORTCUT, OFF, GlobalShortcut
from clipnest.quick_panel import QuickPanel
from clipnest.shortcut_dialog import ShortcutDialog

# A small marker distinguishes our own copies, including delayed Qt signals.
INTERNAL_COPY_MIME = "application/x-clipnest-internal-copy"


class MainWindow(QMainWindow):
    listening_changed = Signal(bool)  # True means paused.
    hidden_to_tray = Signal()
    closed = Signal()

    def __init__(self, clipboard: QClipboard | None = None) -> None:
        super().__init__()
        self.history = ClipboardHistory()
        self.clipboard = clipboard if clipboard is not None else QApplication.clipboard()
        self._closed = False
        self.shortcut: GlobalShortcut | None = None
        self.tray_icon: QSystemTrayIcon | None = None
        self.setWindowTitle("ClipNest — Your Clipboard, Organized.")
        self.resize(1080, 720)
        self.setMinimumSize(760, 520)
        self.setStyleSheet(
            Path(__file__).with_name("style.qss").read_text(encoding="utf-8")
        )

        self._build_ui()
        self.quick_panel = QuickPanel(self.history, self.copy_entry, self.styleSheet())
        self._connect_signals()
        self._refresh_history()
        self._update_listening_state()

    def _build_ui(self) -> None:
        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(28, 24, 28, 20)
        root.setSpacing(22)
        self.setCentralWidget(central)

        header = QHBoxLayout()
        brand = QLabel("CN")
        brand.setObjectName("brand")
        brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand.setFixedSize(48, 48)
        header.addWidget(brand)
        titles = QVBoxLayout()
        titles.setSpacing(2)
        title = QLabel("ClipNest")
        title.setObjectName("title")
        titles.addWidget(title)
        subtitle = QLabel("Your Clipboard, Organized.")
        subtitle.setObjectName("muted")
        titles.addWidget(subtitle)
        header.addLayout(titles)
        header.addStretch()
        self.status_label = QLabel()
        self.status_label.setObjectName("status")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setAccessibleName("Listening status")
        header.addWidget(self.status_label)
        header.addSpacing(10)
        self.pause_button = QPushButton("Pause")
        self.pause_button.setMinimumWidth(104)
        header.addWidget(self.pause_button)
        self.panel_button = QPushButton("Quick panel")
        self.panel_button.setObjectName("primaryButton")
        header.addWidget(self.panel_button)
        root.addLayout(header)

        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setChildrenCollapsible(False)
        self.splitter.setHandleWidth(16)
        root.addWidget(self.splitter, 1)

        left = QFrame()
        left.setObjectName("panel")
        left.setMinimumWidth(260)
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(18, 18, 18, 18)
        left_layout.setSpacing(14)
        history_heading = QHBoxLayout()
        history_label = QLabel("History")
        history_label.setObjectName("sectionTitle")
        history_heading.addWidget(history_label)
        self.count_label = QLabel("0 / 100")
        self.count_label.setObjectName("count")
        history_heading.addWidget(self.count_label)
        history_heading.addStretch()
        self.clear_button = QPushButton("Clear all")
        self.clear_button.setObjectName("quietButton")
        history_heading.addWidget(self.clear_button)
        left_layout.addLayout(history_heading)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search your history…")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.setAccessibleName("Search history")
        left_layout.addWidget(self.search_input)

        self.history_stack = QStackedWidget()
        self.history_list = ClipList()
        self.history_list.setAccessibleName("Clipboard history")
        self.history_stack.addWidget(self.history_list)
        self.empty_label = QLabel()
        self.empty_label.setObjectName("emptyState")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setWordWrap(True)
        self.history_stack.addWidget(self.empty_label)
        left_layout.addWidget(self.history_stack, 1)
        self.splitter.addWidget(left)

        right = QFrame()
        right.setObjectName("panel")
        right.setMinimumWidth(300)
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(22, 18, 22, 18)
        right_layout.setSpacing(14)
        preview_heading = QHBoxLayout()
        preview_label = QLabel("Preview")
        preview_label.setObjectName("sectionTitle")
        preview_heading.addWidget(preview_label)
        preview_heading.addStretch()
        text_badge = QLabel("PLAIN TEXT")
        text_badge.setObjectName("textBadge")
        preview_heading.addWidget(text_badge)
        right_layout.addLayout(preview_heading)
        self.detail_label = QLabel("Select a clip to see the full text")
        self.detail_label.setObjectName("muted")
        self.detail_label.setWordWrap(True)
        right_layout.addWidget(self.detail_label)
        divider = QFrame()
        divider.setObjectName("divider")
        divider.setFixedHeight(1)
        right_layout.addWidget(divider)
        self.preview = QPlainTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setUndoRedoEnabled(False)
        self.preview.setPlaceholderText("Your next useful snippet belongs here.\n\nCopy text, then select it from your history.")
        self.preview.setAccessibleName("Full clipboard text")
        right_layout.addWidget(self.preview, 1)
        self.text_stats = QLabel("Full text stays exactly as copied.")
        self.text_stats.setObjectName("muted")
        right_layout.addWidget(self.text_stats)
        actions = QHBoxLayout()
        self.copy_button = QPushButton("Copy text")
        self.copy_button.setObjectName("primaryButton")
        self.copy_button.setMinimumWidth(132)
        self.delete_button = QPushButton("Delete")
        self.delete_button.setObjectName("deleteButton")
        actions.addWidget(self.copy_button)
        actions.addWidget(self.delete_button)
        actions.addStretch()
        right_layout.addLayout(actions)
        self.splitter.addWidget(right)
        self.splitter.setSizes([360, 620])

        footer_row = QHBoxLayout()
        self.footer = QLabel("Local only  ·  History clears on exit")
        self.footer.setObjectName("muted")
        self.footer.setWordWrap(True)
        footer_row.addWidget(self.footer, 1)
        self.feedback_label = QLabel()
        self.feedback_label.setObjectName("feedback")
        self.feedback_label.setWordWrap(True)
        footer_row.addWidget(self.feedback_label)
        self.shortcut_button = QPushButton(f"Shortcut  ·  {DEFAULT_SHORTCUT}")
        self.shortcut_button.setObjectName("shortcutButton")
        self.shortcut_button.setToolTip("Change or disable the global shortcut")
        self.shortcut_button.setAccessibleName("Configure global shortcut")
        footer_row.addWidget(self.shortcut_button)
        root.addLayout(footer_row)
        self.feedback_timer = QTimer(self)
        self.feedback_timer.setSingleShot(True)
        self.feedback_timer.timeout.connect(self.feedback_label.clear)
        self.search_input.setFocus()

    def _connect_signals(self) -> None:
        # We deliberately do not read the existing clipboard at startup.
        self.clipboard.dataChanged.connect(self._on_clipboard_changed)
        self.pause_button.clicked.connect(self._toggle_listening)
        self.panel_button.clicked.connect(self.show_quick_panel)
        self.shortcut_button.clicked.connect(self._edit_shortcut)
        self.search_input.textChanged.connect(self._refresh_history)
        self.history_list.currentItemChanged.connect(self._show_selection)
        self.copy_button.clicked.connect(self._copy_selected)
        self.delete_button.clicked.connect(self._delete_selected)
        self.clear_button.clicked.connect(self._clear_history)

    def _on_clipboard_changed(self) -> None:
        if self._closed or self.history.paused:
            return
        try:
            mime = self.clipboard.mimeData()
            if mime is None:
                self._notify("Clipboard unavailable; waiting for next copy.")
                return
            if (
                mime.hasFormat(INTERNAL_COPY_MIME)
                or mime.hasUrls()
                or mime.hasImage()
                or not mime.hasText()
            ):
                return
            entry = self.history.add(mime.text())
        except RuntimeError:
            # Qt may lose access while another process replaces clipboard data.
            self._notify("Clipboard unavailable; waiting for next copy.")
            return
        if entry is not None:
            # Keep the current preview steady while the user reads an older clip.
            self._refresh_history()

    def _selected_entry(self) -> ClipboardEntry | None:
        entry_id = self.history_list.selected_id()
        return self.history.get(entry_id) if entry_id is not None else None

    def _refresh_history(self) -> None:
        matches = self.history.search(self.search_input.text())
        self.history_list.populate(matches, self.search_input.text())
        if matches:
            self.history_stack.setCurrentWidget(self.history_list)
        else:
            if self.history.items:
                message = "No matching clips.\n\nTry a different search."
            elif self.history.paused:
                message = "Listening is paused.\n\nResume to save new text."
            else:
                message = "No clips yet.\n\nCopy text in any app to get started."
            self.empty_label.setText(message)
            self.history_stack.setCurrentWidget(self.empty_label)
        count = len(self.history.items)
        self.count_label.setText(f"{count} / {self.history.max_items}")
        self.clear_button.setEnabled(count > 0)
        self._show_selection()
        if self.quick_panel.isVisible():
            self.quick_panel.refresh()

    def _show_selection(self) -> None:
        entry = self._selected_entry()
        self.copy_button.setEnabled(entry is not None)
        self.delete_button.setEnabled(entry is not None)
        if entry is None:
            self.preview.clear()
            self.detail_label.setText("Select a clip to see the full text")
            self.text_stats.setText("Full text stays exactly as copied.")
            return
        if self.preview.toPlainText() != entry.text:
            self.preview.setPlainText(entry.text)
        self.detail_label.setText(entry.copied_at.strftime("Copied %d %b %Y at %H:%M:%S"))
        lines = entry.text.count("\n") + 1
        self.text_stats.setText(f"{len(entry.text):,} characters  ·  {lines:,} lines")

    def _copy_selected(self) -> None:
        entry_id = self.history_list.selected_id()
        if entry_id is not None:
            self.copy_entry(entry_id)

    def copy_entry(self, entry_id: int) -> bool:
        """Both views copy the original text, even when the displayed row is elided."""
        entry = self.history.get(entry_id)
        if self._closed or entry is None:
            return False
        mime = QMimeData()
        mime.setText(entry.text)
        mime.setData(INTERNAL_COPY_MIME, b"1")
        try:
            self.clipboard.setMimeData(mime)
            current = self.clipboard.mimeData()
            copied = current is not None and current.hasText() and current.text() == entry.text
        except RuntimeError:
            copied = False
        self._notify("Copied to clipboard." if copied else "Couldn't copy. Please try again.")
        return copied

    def _delete_selected(self) -> None:
        entry = self._selected_entry()
        if entry is not None:
            self.history.delete(entry.id)
            self._refresh_history()
            self._notify("Clip deleted.")

    def _clear_history(self) -> None:
        self.history.clear()
        self.search_input.clear()
        self._refresh_history()
        self._notify("History cleared.")

    def _toggle_listening(self) -> None:
        self.set_paused(not self.history.paused)

    def set_paused(self, paused: bool) -> None:
        """Share one state between the window and the tray; never catch up."""
        if self._closed or self.history.paused == paused:
            return
        self.history.paused = paused
        self._update_listening_state()
        self._refresh_history()
        self.listening_changed.emit(paused)

    def _update_listening_state(self) -> None:
        paused = self.history.paused
        self.status_label.setText("●  Paused" if paused else "●  Listening")
        self.status_label.setProperty("paused", paused)
        self.status_label.style().unpolish(self.status_label)
        self.status_label.style().polish(self.status_label)
        self.pause_button.setText("Resume" if paused else "Pause")

    def _notify(self, message: str) -> None:
        self.feedback_label.setText(message)
        self.feedback_timer.start(3500)

    def enable_tray(self, icon: QSystemTrayIcon) -> None:
        self.tray_icon = icon
        self.footer.setText("Local only  ·  Close hides to tray  ·  Exit clears history")

    def enable_shortcut(self, settings_path: Path | None = None) -> None:
        if self.shortcut is None and not self._closed:
            self.shortcut = GlobalShortcut(int(self.winId()), self._toggle_panel, settings_path)
            self._update_shortcut()

    def nativeEvent(self, event_type, message):
        if self.shortcut and self.shortcut.handle_message(event_type, message):
            return True, 0
        return super().nativeEvent(event_type, message)

    def _update_shortcut(self) -> None:
        if self.shortcut.error:
            self.shortcut_button.setText("Shortcut unavailable  ·  Change")
            self._notify(self.shortcut.error)
        else:
            self.shortcut_button.setText(f"Shortcut  ·  {self.shortcut.active}")
        hint = self.shortcut.active if self.shortcut.active != OFF else "Search and copy a clip"
        self.panel_button.setToolTip(hint)

    def _edit_shortcut(self) -> None:
        if self.shortcut is not None:
            dialog = ShortcutDialog(self.shortcut, self)
            if dialog.exec():
                self._update_shortcut()
                self.feedback_label.clear()
            dialog.deleteLater()

    def _toggle_panel(self) -> None:
        if self._closed:
            return
        if self.quick_panel.isVisible():
            self.quick_panel.dismiss()
        else:
            self.show_quick_panel()

    def show_quick_panel(self) -> None:
        if not self._closed and QApplication.activeModalWidget() is None:
            self.quick_panel.open_near_cursor()

    def restore(self) -> None:
        if not self._closed:
            self.quick_panel.hide()
            if self.isMinimized():
                self.showNormal()
            else:
                self.show()
            self.raise_()
            self.activateWindow()

    def cleanup(self) -> None:
        """Release session data once, on actual exit rather than on hiding."""
        if self._closed:
            return
        self._closed = True
        if self.shortcut:
            self.shortcut.close()
        self.quick_panel.hide()
        self.quick_panel.deleteLater()
        self.clipboard.dataChanged.disconnect(self._on_clipboard_changed)
        self.history.clear()
        self.search_input.clear()
        self._refresh_history()
        self.feedback_timer.stop()
        self.feedback_label.clear()

    def closeEvent(self, event: QCloseEvent) -> None:
        if (
            not self._closed
            and self.tray_icon is not None
            and self.tray_icon.isVisible()
            and QSystemTrayIcon.isSystemTrayAvailable()
        ):
            event.ignore()
            self.hide()
            self.hidden_to_tray.emit()
            return
        self.cleanup()
        super().closeEvent(event)
        self.closed.emit()
