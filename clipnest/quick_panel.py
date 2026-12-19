"""A transient keyboard-first view of the existing session history."""

from collections.abc import Callable

from PySide6.QtCore import QEvent, QPoint, QRect, QSignalBlocker, QSize, Qt
from PySide6.QtGui import QColor, QCursor
from PySide6.QtWidgets import (
    QApplication, QFrame, QGraphicsDropShadowEffect, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QStackedWidget, QVBoxLayout, QWidget,
)

from clipnest.clip_list import ClipList
from clipnest.clipboard_history import ClipboardHistory
from clipnest.global_shortcut import windows_api


def panel_geometry(cursor: QPoint, work_area: QRect) -> QRect:
    """Use Qt logical coordinates, including on screens left of the primary."""
    size = QSize(452, 432).boundedTo(work_area.size())
    x = cursor.x() + 10
    y = cursor.y() + 12
    if x + size.width() > work_area.right() + 1:
        x = cursor.x() - size.width() - 10
    if y + size.height() > work_area.bottom() + 1:
        y = cursor.y() - size.height() - 12
    # The cursor itself may be outside the usable area, e.g. over the tray menu.
    x = max(work_area.left(), min(x, work_area.right() + 1 - size.width()))
    y = max(work_area.top(), min(y, work_area.bottom() + 1 - size.height()))
    return QRect(QPoint(x, y), size)


class QuickPanel(QWidget):
    def __init__(self, history: ClipboardHistory, copy_entry: Callable[[int], bool], style: str):
        # An independent tool window can appear even when the main window is minimized.
        flags = Qt.WindowType
        super().__init__(None, flags.Tool | flags.FramelessWindowHint | flags.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_QuitOnClose, False)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowTitle("ClipNest quick panel")
        self.setStyleSheet(style)
        self.history = history
        self.copy_entry = copy_entry
        self._api = windows_api()
        self._previous_window = None
        self._composing = False
        self._build_ui()

    def _build_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(12, 10, 12, 14)
        card = QFrame()
        card.setObjectName("quickCard")
        shadow = QGraphicsDropShadowEffect(card)
        shadow.setColor(QColor(22, 43, 86, 45))
        shadow.setBlurRadius(22)
        shadow.setOffset(0, 3)
        card.setGraphicsEffect(shadow)
        outer.addWidget(card)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 13, 16, 12)
        layout.setSpacing(9)

        header = QHBoxLayout()
        brand = QLabel("CN")
        brand.setObjectName("quickBrand")
        brand.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand.setFixedSize(30, 30)
        header.addWidget(brand)
        title = QLabel("Quick panel")
        title.setObjectName("sectionTitle")
        header.addWidget(title)
        header.addStretch()
        self.status = QLabel()
        self.status.setObjectName("quickStatus")
        header.addWidget(self.status)
        close = QPushButton("×")
        close.setObjectName("quickClose")
        close.setAccessibleName("Close quick panel")
        close.setToolTip("Close (Esc)")
        close.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        close.setFixedSize(28, 28)
        close.clicked.connect(self.dismiss)
        header.addWidget(close)
        layout.addLayout(header)

        self.search = QLineEdit()
        self.search.setObjectName("quickSearch")
        self.search.setPlaceholderText("Search copied text…")
        self.search.setClearButtonEnabled(True)
        self.search.setAccessibleName("Search all clips")
        self.search.installEventFilter(self)
        self.search.textChanged.connect(lambda: self.refresh(keep_selection=False))
        layout.addWidget(self.search)

        self.caption = QLabel()
        self.caption.setObjectName("quickCaption")
        layout.addWidget(self.caption)
        self.stack = QStackedWidget()
        self.results = ClipList(compact=True)
        self.results.setAccessibleName("Matching clips")
        self.results.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.results.itemClicked.connect(self._copy_current)
        self.stack.addWidget(self.results)
        self.empty = QLabel()
        self.empty.setObjectName("emptyState")
        self.empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty.setWordWrap(True)
        self.stack.addWidget(self.empty)
        layout.addWidget(self.stack, 1)

        divider = QFrame()
        divider.setObjectName("divider")
        divider.setFixedHeight(1)
        layout.addWidget(divider)
        footer = QHBoxLayout()
        for key, action in [("↑ ↓", "Select"), ("Enter", "Copy"), ("Esc", "Close")]:
            badge = QLabel(key)
            badge.setObjectName("keycap")
            footer.addWidget(badge)
            hint = QLabel(action)
            hint.setObjectName("quickHint")
            footer.addWidget(hint)
            footer.addSpacing(6)
        footer.addStretch()
        layout.addLayout(footer)

    def open_near_cursor(self):
        cursor = QCursor.pos()
        screen = QApplication.screenAt(cursor) or QApplication.primaryScreen()
        self.setGeometry(panel_geometry(cursor, screen.availableGeometry()))
        if self._api and not self.isVisible():
            self._previous_window = self._api.GetForegroundWindow()
        self.refresh(keep_selection=False)
        self.show()
        self.raise_()
        if self._api:
            self._api.SetForegroundWindow(int(self.winId()))
        self.activateWindow()
        self.search.setFocus()

    def refresh(self, *, keep_selection=True):
        matches = self.history.search(self.search.text())
        paused = self.history.paused
        self.status.setText("●  Paused" if paused else "●  Listening")
        self.status.setProperty("paused", paused)
        self.status.style().unpolish(self.status)
        self.status.style().polish(self.status)
        self.results.populate(matches, self.search.text(), keep_selection=keep_selection)
        heading = "Matches" if self.search.text().strip() else "Recent"
        self.caption.setText(f"{heading}   ·   {len(matches)}")
        if not matches:
            if self.history.items:
                message = "No matching clips.\nTry another search."
            elif paused:
                message = "Listening is paused.\nResume to save new text."
            else:
                message = "No clips yet.\nCopy text in any app to get started."
            self.empty.setText(message)
        self.stack.setCurrentWidget(self.results if matches else self.empty)

    def eventFilter(self, watched, event):
        if watched is self.search:
            if event.type() == QEvent.Type.InputMethod:
                self._composing = bool(event.preeditString())
            if event.type() == QEvent.Type.KeyPress and not self._composing:
                key = event.key()
                if key in (Qt.Key.Key_Up, Qt.Key.Key_Down):
                    row = self.results.currentRow() + (1 if key == Qt.Key.Key_Down else -1)
                    if 0 <= row < self.results.count():
                        self.results.setCurrentRow(row)
                    return True
                if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
                    if not event.isAutoRepeat():
                        self._copy_current()
                    return True
                if key == Qt.Key.Key_Escape:
                    self.dismiss()
                    return True
        return super().eventFilter(watched, event)

    def _copy_current(self):
        entry_id = self.results.selected_id()
        if entry_id is None:
            return
        if self.copy_entry(entry_id):
            self.dismiss()
        else:
            self.caption.setText("Couldn't copy. Press Enter to try again.")
            self.search.setFocus()

    def dismiss(self):
        # Only return focus if we still own it. A click in another app takes priority.
        previous = self._previous_window
        restore = previous and self._api.GetForegroundWindow() == int(self.winId())
        self.hide()
        if restore:
            self._api.SetForegroundWindow(previous)

    def changeEvent(self, event):
        super().changeEvent(event)
        if event.type() == QEvent.Type.ActivationChange and not self.isActiveWindow():
            self.hide()

    def hideEvent(self, event):
        self._previous_window = None
        self._composing = False
        with QSignalBlocker(self.search):
            self.search.clear()
        self.results.clear()
        super().hideEvent(event)
