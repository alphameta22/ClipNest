"""Start ClipNest with: python -m clipnest.main."""

import sys

from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtWidgets import QApplication

from clipnest import __version__
from clipnest.main_window import MainWindow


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
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
