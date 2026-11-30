"""The window connects Qt clipboard events to the plain Python history."""

from pathlib import Path

from PySide6.QtCore import QMimeData, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QClipboard, QCloseEvent
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QPlainTextEdit,
    QPushButton,
    QSplitter,
    QStackedWidget,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)

from clipnest.clipboard_history import ClipboardEntry, ClipboardHistory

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
        self.tray_icon: QSystemTrayIcon | None = None
        self.setWindowTitle("ClipNest — Your Clipboard, Organized.")
        self.resize(1080, 720)
        self.setMinimumSize(760, 520)
        self.setStyleSheet(
            Path(__file__).with_name("style.qss").read_text(encoding="utf-8")
        )

        self._build_ui()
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
        self.history_list = QListWidget()
        self.history_list.setAccessibleName("Clipboard history")
        self.history_list.setSpacing(4)
        self.history_list.setUniformItemSizes(True)
        self.history_list.setTextElideMode(Qt.TextElideMode.ElideRight)
        self.history_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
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
        footer_row.addWidget(self.feedback_label)
        root.addLayout(footer_row)
        self.feedback_timer = QTimer(self)
        self.feedback_timer.setSingleShot(True)
        self.feedback_timer.timeout.connect(self.feedback_label.clear)
        self.search_input.setFocus()

    def _connect_signals(self) -> None:
        # We deliberately do not read the existing clipboard at startup.
        self.clipboard.dataChanged.connect(self._on_clipboard_changed)
        self.pause_button.clicked.connect(self._toggle_listening)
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
        item = self.history_list.currentItem()
        return self.history.get(item.data(Qt.ItemDataRole.UserRole)) if item else None

    def _refresh_history(self) -> None:
        selected = self._selected_entry()
        selected_id = selected.id if selected else None
        matches = self.history.search(self.search_input.text())
        self.history_list.blockSignals(True)
        self.history_list.clear()
        selected_row = 0
        for index, entry in enumerate(matches):
            timestamp = entry.copied_at.strftime("%b %d · %H:%M:%S")
            item = QListWidgetItem(f"{entry.summary}\n{timestamp}")
            item.setData(Qt.ItemDataRole.UserRole, entry.id)
            item.setSizeHint(QSize(100, 72))
            self.history_list.addItem(item)
            if entry.id == selected_id:
                selected_row = index
        if matches:
            self.history_list.setCurrentRow(selected_row)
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
        self.history_list.blockSignals(False)
        count = len(self.history.items)
        self.count_label.setText(f"{count} / {self.history.max_items}")
        self.clear_button.setEnabled(count > 0)
        self._show_selection()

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
        entry = self._selected_entry()
        if entry is None:
            return
        mime = QMimeData()
        mime.setText(entry.text)
        mime.setData(INTERNAL_COPY_MIME, b"1")
        try:
            self.clipboard.setMimeData(mime)
            current = self.clipboard.mimeData()
            if current is not None and current.hasText() and current.text() == entry.text:
                self._notify("Copied to clipboard.")
            else:
                self._notify("Couldn't copy. Please try again.")
        except RuntimeError:
            self._notify("Couldn't copy. Please try again.")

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

    def restore(self) -> None:
        if not self._closed:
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
