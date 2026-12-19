"""Render the actual window with synthetic examples, using no system clipboard."""

import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

os.environ["QT_QPA_PLATFORM"] = "windows" if sys.platform == "win32" else "offscreen"

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtWidgets import QSystemTrayIcon

from clipnest.main import create_application
from clipnest.main_window import MainWindow
from clipnest.system_tray import application_icon


class DemoClipboard(QObject):
    """No system clipboard subscription or contents in a documentation image."""

    dataChanged = Signal()


def main() -> None:
    app = create_application([])
    window = MainWindow(clipboard=DemoClipboard())
    # Set the real footer/icon without showing a system-tray entry during rendering.
    window.enable_tray(QSystemTrayIcon(window))
    window.setWindowIcon(application_icon())
    window.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    examples = [
        "A small space for the things worth keeping.",
        "git checkout -b feature/clipboard-history",
        "Shopping list\n- Coffee beans\n- A new notebook\n- Something green for the desk",
        "def greet(name):\n    return f'Hello, {name}!'",
        "https://doc.qt.io/qtforpython-6/",
        "Little ideas, neatly collected.\n\nClipNest keeps the text you copy close at hand.\nFind a snippet, read it in full, and copy it again.\n\n• Text only, stored in memory\n• Pause whenever you need a moment\n• A fresh start every time you open the app\n\nYour Clipboard, Organized.",
    ]
    start = datetime(2026, 12, 19, 14, 30, tzinfo=timezone(timedelta(hours=8)))
    for index, text in enumerate(examples):
        window.history.add(text, copied_at=start + timedelta(minutes=index * 3))
    window._refresh_history()
    window.show()
    app.processEvents()
    output = Path(__file__).resolve().parents[1] / "docs" / "images"
    output.mkdir(parents=True, exist_ok=True)
    if not window.grab().save(str(output / "clipnest.png")):
        raise RuntimeError("Could not save the screenshot")

    panel = window.quick_panel
    panel.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen)
    panel.resize(452, 432)
    panel.refresh()
    panel.show()
    panel.search.setFocus()
    app.processEvents()
    if not panel.grab().save(str(output / "quick-panel.png")):
        raise RuntimeError("Could not save the quick panel screenshot")
    panel.hide()

    window.resize(760, 520)
    app.processEvents()
    artifacts = Path(__file__).resolve().parents[1] / ".artifacts"
    artifacts.mkdir(exist_ok=True)
    if not window.grab().save(str(artifacts / "clipnest-small.png")):
        raise RuntimeError("Could not save the small-window screenshot")
    window.close()
    print("Saved application screenshots using synthetic sample text.")


if __name__ == "__main__":
    main()
