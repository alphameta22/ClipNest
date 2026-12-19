"""Start ClipNest with: python -m clipnest.main."""

import sys

from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtWidgets import QApplication, QMessageBox

from clipnest import __version__
from clipnest.main_window import MainWindow
from clipnest.single_instance import InstanceError, SingleInstance
from clipnest.system_tray import SystemTray


def create_application(argv: list[str] | None = None) -> QApplication:
    """Use an explicit light palette, including when Windows uses dark mode."""
    app = QApplication(sys.argv if argv is None else argv)
    app.setApplicationName("ClipNest")
    app.setApplicationVersion(__version__)
    app.setStyle("Fusion")
    app.setFont(QFont("Segoe UI", 10))

    palette = QPalette()
    for role, color in {
        QPalette.ColorRole.Window: "#f5f7fb",
        QPalette.ColorRole.WindowText: "#192338",
        QPalette.ColorRole.Base: "#ffffff",
        QPalette.ColorRole.AlternateBase: "#f5f7fb",
        QPalette.ColorRole.Text: "#192338",
        QPalette.ColorRole.Button: "#ffffff",
        QPalette.ColorRole.ButtonText: "#192338",
        QPalette.ColorRole.Highlight: "#dce7ff",
        QPalette.ColorRole.HighlightedText: "#153e91",
        QPalette.ColorRole.PlaceholderText: "#788297",
    }.items():
        palette.setColor(role, QColor(color))
    app.setPalette(palette)
    return app


def main() -> int:
    app = create_application()
    instance = None
    window = None
    tray = None
    try:
        instance = SingleInstance(app)
        if not instance.acquire():
            return 0
        window = MainWindow()
        tray = SystemTray(app, window)
        instance.show_requested.connect(window.restore)
        app.setQuitOnLastWindowClosed(not tray.available)
        window.closed.connect(app.quit)
        app.aboutToQuit.connect(window.cleanup)
        app.aboutToQuit.connect(tray.shutdown)
        app.aboutToQuit.connect(instance.close)
        window.show()
        window.enable_shortcut()
        return app.exec()
    except (InstanceError, OSError, RuntimeError) as error:
        QMessageBox.critical(None, "ClipNest 启动失败", f"无法启动 ClipNest。\n\n{error}")
        return 1
    finally:
        if window is not None:
            window.cleanup()
        if tray is not None:
            tray.shutdown()
        if instance is not None:
            instance.close()


if __name__ == "__main__":
    raise SystemExit(main())
