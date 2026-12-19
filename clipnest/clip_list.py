"""Shared, compact history rows. Only summaries and stable IDs go into Qt."""

from PySide6.QtCore import QSignalBlocker, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter
from PySide6.QtWidgets import QListWidget, QListWidgetItem, QStyle, QStyledItemDelegate

from clipnest.clipboard_history import ClipboardEntry


class ClipList(QListWidget):
    def __init__(self, *, compact: bool = False):
        super().__init__()
        self.compact = compact
        self.setSpacing(2)
        self.setUniformItemSizes(True)
        self.setMouseTracking(True)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setVerticalScrollMode(QListWidget.ScrollMode.ScrollPerPixel)
        self.setItemDelegate(_ClipRow(self))

    def selected_id(self) -> int | None:
        item = self.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None

    def populate(self, entries: list[ClipboardEntry], query: str, *, keep_selection=True) -> None:
        selected = self.selected_id() if keep_selection else None
        with QSignalBlocker(self):
            self.clear()
            row = 0
            for index, entry in enumerate(entries):
                stamp = entry.copied_at.strftime("%H:%M" if self.compact else "%b %d · %H:%M:%S")
                item = QListWidgetItem(f"{entry.excerpt(query)}\n{stamp}")
                item.setData(Qt.ItemDataRole.UserRole, entry.id)
                item.setSizeHint(QSize(100, 42 if self.compact else 66))
                self.addItem(item)
                if entry.id == selected:
                    row = index
            if entries:
                self.setCurrentRow(row)
                self.scrollToItem(self.currentItem())


class _ClipRow(QStyledItemDelegate):
    """Keep timestamps legible even if the summary needs to be shortened."""

    def paint(self, painter, option, index):
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)
        compact = self.parent().compact
        summary, _, stamp = index.data().rpartition("\n")
        rect = option.rect
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#eaf0ff" if selected else "#f3f6fb" if hovered else "#ffffff"))
        painter.drawRoundedRect(rect, 8, 8)
        if selected:
            painter.setBrush(QColor("#3563dd"))
            painter.drawRoundedRect(rect.left() + 2, rect.top() + 9, 3, rect.height() - 18, 1, 1)

        font = QFont(option.font)
        font.setPixelSize(12)
        painter.setFont(font)
        painter.setPen(QColor("#4164af" if selected else "#63728b"))
        area = rect.adjusted(14, 0, -12, 0)
        align = Qt.AlignmentFlag
        if compact:
            painter.drawText(area, align.AlignRight | align.AlignVCenter, stamp)
            area.adjust(0, 0, -QFontMetrics(font).horizontalAdvance(stamp) - 16, 0)
        else:
            painter.drawText(area.adjusted(0, 22, 0, 0), align.AlignLeft | align.AlignVCenter, stamp)
            area.adjust(0, 0, 0, -20)
        font.setPixelSize(14)
        font.setWeight(QFont.Weight.Medium)
        painter.setFont(font)
        painter.setPen(QColor("#21489f" if selected else "#1e2c42"))
        shown = QFontMetrics(font).elidedText(summary, Qt.TextElideMode.ElideRight, area.width())
        painter.drawText(area, align.AlignLeft | align.AlignVCenter, shown)
        painter.restore()
