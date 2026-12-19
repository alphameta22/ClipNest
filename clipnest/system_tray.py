"""Tray controls share the main window's listener and in-memory history."""

from PySide6.QtCore import QObject, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from clipnest.main_window import MainWindow


def application_icon(paused: bool = False) -> QIcon:
    """Draw a small clipboard at several sizes, without another dependency."""
    icon = QIcon()
    for size in (16, 24, 32, 48, 64, 128, 256):
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.GlobalColor.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.scale(size / 32, size / 32)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor("#3568d4"))
        painter.drawRoundedRect(4, 3, 23, 27, 5, 5)
        painter.setBrush(QColor("#ffffff"))
        painter.drawRoundedRect(10, 1, 11, 6, 2, 2)
        painter.setPen(QPen(QColor("#ffffff"), 2))
        painter.drawLine(10, 13, 21, 13)
        painter.drawLine(10, 19, 19, 19)
        painter.setBrush(QColor("#b86c00" if paused else "#21854a"))
        painter.drawEllipse(21, 21, 10, 10)
        painter.end()
        icon.addPixmap(pixmap)
    return icon


class SystemTray(QObject):
    def __init__(self, app: QApplication, window: MainWindow) -> None:
        super().__init__(app)
        self.app = app
        self.window = window
        self.icon: QSystemTrayIcon | None = None
        self._notified = False
        window.setWindowIcon(application_icon())
        self.available = QSystemTrayIcon.isSystemTrayAvailable()
        if not self.available:
            window.footer.setText("System tray unavailable  ·  Closing exits ClipNest")
            return

        self.icon = QSystemTrayIcon(self)
        self.menu = QMenu(window)
        self.status_action = self.menu.addAction("Listening")
        self.status_action.setEnabled(False)
        self.menu.addSeparator()
        self.show_action = self.menu.addAction("Show ClipNest", window.restore)
        self.quick_action = self.menu.addAction("Quick panel", window.show_quick_panel)
        self.pause_action = self.menu.addAction("Pause listening", lambda: window.set_paused(True))
        self.resume_action = self.menu.addAction("Resume listening", lambda: window.set_paused(False))
        self.menu.addSeparator()
        self.exit_action = self.menu.addAction("Exit ClipNest", self.exit_application)
        self.icon.setContextMenu(self.menu)
        self.icon.activated.connect(self._activated)
        window.listening_changed.connect(self._update_state)
        window.hidden_to_tray.connect(self._notify_hidden)
        self._update_state(window.history.paused)
        self.icon.show()
        window.enable_tray(self.icon)

    def _update_state(self, paused: bool) -> None:
        state = "Paused" if paused else "Listening"
        self.status_action.setText(state)
        self.pause_action.setEnabled(not paused)
        self.resume_action.setEnabled(paused)
        self.icon.setToolTip(f"ClipNest — {state}")
        self.icon.setIcon(application_icon(paused))

    def _activated(self, reason: QSystemTrayIcon.ActivationReason) -> None:
        if reason == QSystemTrayIcon.ActivationReason.DoubleClick:
            self.window.restore()

    def _notify_hidden(self) -> None:
        if not self._notified:
            self._notified = True
            self.icon.showMessage(
                "ClipNest is running in the tray",
                "Listening is paused." if self.window.history.paused else
                "Clipboard listening continues. Right-click the tray icon to pause or exit.",
                QSystemTrayIcon.MessageIcon.Information,
                5000,
            )

    def exit_application(self) -> None:
        self.window.cleanup()
        self.shutdown()
        self.app.quit()

    def shutdown(self) -> None:
        if self.icon is not None:
            self.icon.hide()
