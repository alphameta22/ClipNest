"""One Windows hotkey, delivered by Qt's event loop without a keyboard hook."""

import ctypes
from ctypes import wintypes
from pathlib import Path
from string import ascii_uppercase, digits
import sys

from PySide6.QtCore import QSettings, QStandardPaths, QTimer
from PySide6.QtWidgets import QApplication


DEFAULT_SHORTCUT = "Ctrl+Alt+V"
OFF = "Off"
KEYS = ascii_uppercase + digits
MODIFIERS = {"Ctrl+Alt": 3, "Ctrl+Shift": 6, "Alt+Shift": 5, "Ctrl+Alt+Shift": 7}
MOD_NOREPEAT = 0x4000
WM_HOTKEY = 0x0312


def windows_api():
    if sys.platform != "win32" or QApplication.platformName() != "windows":
        return None
    user32 = ctypes.WinDLL("user32")
    user32.RegisterHotKey.argtypes = [
        wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT
    ]
    user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.SetForegroundWindow.argtypes = [wintypes.HWND]
    return user32


def is_shortcut(value: str) -> bool:
    if not isinstance(value, str):
        return False
    modifiers, _, key = value.rpartition("+")
    return modifiers in MODIFIERS and len(key) == 1 and key in KEYS


class GlobalShortcut:
    """Keep the previous binding if Windows rejects a new combination."""

    def __init__(self, hwnd: int, on_pressed, settings_path: Path | None = None):
        self.hwnd = hwnd
        self.on_pressed = on_pressed
        self.api = windows_api()
        self._registered_id = None
        if settings_path is None:
            folder = QStandardPaths.writableLocation(QStandardPaths.AppLocalDataLocation)
            settings_path = Path(folder) / "settings.ini"
        self.settings = QSettings(str(settings_path), QSettings.Format.IniFormat)
        value = self.settings.value("shortcut", DEFAULT_SHORTCUT)
        self.preferred = value if value == OFF or is_shortcut(value) else DEFAULT_SHORTCUT
        self.active = OFF
        self.error = self._apply(self.preferred, save=False)

    def change(self, shortcut: str) -> str:
        """Return an error for the dialog, or an empty string on success."""
        error = self._apply(shortcut, save=True)
        if not error:
            self.error = ""
        return error

    def _apply(self, shortcut: str, *, save: bool) -> str:
        new_id = None
        if shortcut != OFF:
            if not is_shortcut(shortcut):
                return "Choose a modifier pair and one letter or digit."
            if self.api is None:
                return "Global shortcuts require Windows. Use the Quick panel button."
            if shortcut == self.active:
                return ""
            modifiers, _, key = shortcut.rpartition("+")
            # Use a second ID so the original shortcut stays live until the new one works.
            new_id = 2 if self._registered_id == 1 else 1
            if not self.api.RegisterHotKey(
                self.hwnd, new_id, MODIFIERS[modifiers] | MOD_NOREPEAT, ord(key)
            ):
                return f"{shortcut} is unavailable. Try a different shortcut."

        if save:
            self.settings.setValue("shortcut", shortcut)
            self.settings.sync()
            if self.settings.status() != QSettings.Status.NoError:
                if new_id is not None:
                    self.api.UnregisterHotKey(self.hwnd, new_id)
                self.settings.setValue("shortcut", self.preferred)
                return "Could not save this shortcut. Check your settings folder."

        self._unregister()
        self._registered_id = new_id
        self.preferred = self.active = shortcut
        return ""

    def handle_message(self, event_type, message) -> bool:
        if self._registered_id is None or bytes(event_type) != b"windows_generic_MSG":
            return False
        msg = wintypes.MSG.from_address(int(message))
        if msg.message != WM_HOTKEY or msg.hWnd != self.hwnd or msg.wParam != self._registered_id:
            return False
        # Show the panel after returning from the window's Windows message handler.
        QTimer.singleShot(0, self.on_pressed)
        return True

    def _unregister(self) -> None:
        if self._registered_id is not None:
            self.api.UnregisterHotKey(self.hwnd, self._registered_id)
            self._registered_id = None
        self.active = OFF

    def close(self) -> None:
        self._unregister()
