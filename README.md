# ClipNest


**Your Clipboard, Organized.**

A small Windows clipboard history app built with Python and PySide6. Keep the text
you copy during a session, search it, read it in full, and copy it again.

[简体中文](README.zh-CN.md)

![ClipNest desktop window](docs/images/clipnest.png)

*The actual application rendered with synthetic sample text. No personal clipboard
content is included in this screenshot.*

## Features

- Automatically collect new text copies while ClipNest is running and listening.
- Keep the latest 100 entries, newest first, with a local timestamp.
- Ignore empty or whitespace-only text and consecutive identical entries.
- Search the full text, without case sensitivity.
- Preview the complete text; long list summaries are shortened.
- Copy an entry again without adding a duplicate from that action.
- Pause/resume listening, delete one entry, or clear all entries in one click.
- Use a light, resizable two-pane interface.
- Close to the system tray, keep recording in the background, and double-click to restore.
- Pause, resume, show the window, or fully exit from the tray menu.
- Start with `launch.bat`; repeated launches restore the existing instance.

The **v0.3.0 development preview** adds the quick panel. History is still text-only
and kept in memory. The published v0.2.1 download does not include the panel.

## Quick panel

Press **Ctrl+Alt+V** while ClipNest is running, including when the main window
is hidden in the tray. The panel opens near the pointer. Start typing to search
all your clips, use **↑ / ↓** to select, then press **Enter** or click a result
to copy its full text. Use **Ctrl+V** in your destination app to paste.

<img src="docs/images/quick-panel.png" alt="Quick panel with a search box, recent clips and keyboard hints" width="452">

Press **Esc** or repeat the shortcut to cancel. Switching to another window
also dismisses the panel. A failed copy leaves your selection available to retry.
The panel shares the main window's history and listening state but has its own search.

Click **Shortcut** at the bottom of the main window to change or disable the
global shortcut. Pick a combination you don't already use in another program.
If Windows rejects it, your previous binding stays active. The **Quick panel**
button and the tray menu work even when the shortcut is disabled or unavailable.

## Requirements

- Windows 11, 64-bit.
- Python 3.13, 64-bit (developed and tested with Python 3.13.7).
- An internet connection for the initial dependency installation. The running app
  does not use the network.

## Install and run

Download this repository as a ZIP and extract it, or clone it with Git. Open
PowerShell **in the project folder** containing this README, then run:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\launch.bat
```

Using the virtual environment's Python directly avoids changing PowerShell's
execution policy or activating a script. Nothing is installed into system Python.

For later launches, **double-click `launch.bat`**. It finds the project directory,
prefers `.venv`, checks Python/PySide6 and the stylesheet, and shows Chinese error
messages with repair instructions. A console may appear briefly during startup checks,
then the app starts with the selected environment's `pythonw.exe` and the launcher exits.
No terminal needs to stay open; closing the app window keeps ClipNest in the tray.
To diagnose a missing window or an unexpected exit, run `.\launch.bat --debug` from
PowerShell. Debug mode runs in the foreground and keeps console output available;
normal detached mode cannot report an app failure that happens after launch.
If `.venv` is absent, it tries `py -3`, then `python`; it never installs packages
automatically. Keep the complete project together, including `clipnest/style.qss`.
Recreate `.venv` if you move the project and the old environment no longer works.

### Windows EXE

For the published version, download the Windows ZIP from [the v0.2.1 release](https://github.com/alphameta22/ClipNest/releases/tag/v0.2.1),
or create a directory-based Windows build using the instructions below.
Run `ClipNest.exe` from the complete output folder; keep `_internal` alongside it.
The bundle includes Python and Qt. A local build has been tested on the development
machine; **verification on a clean Windows 11 machine without Python is pending**.
Choose `ClipNest-v0.2.1-windows-x64.zip` for the runnable application; GitHub's
automatic "Source code" archives contain source files instead.

## Use

1. Launch ClipNest. The status starts at **Listening**, with an empty history.
2. Copy text in another application. It appears at the top of the history.
3. Select an entry to view it, then choose **Copy text** to reuse it.
4. Type in **Search your history** to filter entries by their full text.
5. Choose **Pause** before copying anything you do not want collected. Choose
   **Resume** when ready to collect new copies again.
6. Use **Delete** for the selected entry or **Clear all** for the entire history.

When you are reading an entry, incoming copies do not replace that preview.
**Closing the window hides it to the tray and keeps its current listening state.**
Double-click the tray icon, choose **Show ClipNest**, or start ClipNest again to
restore it. Windows may put the icon under the taskbar's hidden-icons arrow.

The tray tooltip and menu show **Listening** or **Paused**. The menu includes
**Quick panel**, **Pause listening**, **Resume listening**, and **Exit ClipNest**. Choose **Exit
ClipNest** to stop the process and discard history. If no system tray is available,
the footer explains that closing the window exits instead. No startup registration
is created.

## Privacy behavior

- Clipboard history is processed locally and held only in process memory. ClipNest
  has no database, content files, analytics, uploads, or cloud sync.
- Clipboard text is never written to application debug logs.
- Changing or disabling the shortcut saves only the shortcut preference to
  `%LOCALAPPDATA%\ClipNest\settings.ini`. Windows delivers the registered
  combination to the app. ClipNest does not install a keyboard hook, record
  keystrokes, save search queries, or simulate pasting into other apps.
- Hiding the window does not clear history or pause listening. Use the tray menu
  to pause before copying sensitive text, or fully exit when finished.
- A per-user lock file in `%LOCALAPPDATA%\ClipNest\instance.lock` contains process
  metadata only, never clipboard text. It is normally removed on exit; Qt checks
  stale locks after a crash. Local IPC carries only a fixed show-window request
  and acknowledgement. It does not send clipboard content or contact a server.
- The clipboard's existing content is not imported at launch. Pausing stops
  automatic clipboard reads; resuming collects future changes without importing
  missed content. The manual **Copy text** action remains available while paused.
- Images and file-copy entries are ignored, including file copies that also
  expose text paths. Rich text is accepted only when a plain-text representation
  is available; previews display plain text.
- Passwords and verification codes are **not automatically recognized**. Pause
  listening before copying sensitive text.
- Deleting or clearing entries affects ClipNest's history. It does **not** clear
  the Windows clipboard, Windows clipboard history, or another clipboard manager.
  An entry copied with **Copy text** remains on the system clipboard after exit.
- Discarding in-memory history is not a guarantee of forensic memory erasure;
  operating-system paging and crash dumps are outside ClipNest's control.

## Development and tests

Install the separate development requirements and run pytest:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Ordinary tests use offscreen Qt windows, an isolated fake clipboard/tray, real
subprocesses for instance-lock tests, and temporary projects for the batch launcher.
They never read or modify the system clipboard. Native Windows clipboard, hotkey and tray
tests are skipped unless explicitly enabled. See [the verification record](docs/TESTING.md) for the
commands, actual local results, and limitations.

A GitHub Actions workflow runs these ordinary tests on Windows with Python 3.13.
Local results for this branch do not imply a successful remote CI run.

### Build the Windows application

On Windows, from the project folder:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m tools.build_windows
```

The result is `dist/ClipNest/ClipNest.exe` with its `_internal` directory. Distribute
the **whole `dist/ClipNest` folder**, not the EXE alone. The build uses PyInstaller
`onedir`, includes the QSS file, generates the application icon, and includes
third-party license notices. Build dependencies are separate from runtime/test
dependencies. No installer, auto-updater, or single-file extraction is involved.
See [the packaging notes](docs/PACKAGING.md) for verification and clean-machine checks.

For a short explanation of the code and its development stages, read the
[Chinese development guide](docs/DEVELOPMENT.zh-CN.md).

## Project structure

```text
ClipNest/
├── clipnest/
│   ├── __init__.py             # Version
│   ├── main.py                 # QApplication and startup
│   ├── main_window.py          # Widgets, signals, clipboard interaction
│   ├── quick_panel.py          # Quick search, selection and focus return
│   ├── clip_list.py            # History rows shared by both views
│   ├── global_shortcut.py      # Windows hotkey registration and preferences
│   ├── shortcut_dialog.py      # Change or disable the global shortcut
│   ├── system_tray.py          # Tray icon, menu and listening status
│   ├── single_instance.py      # Per-user lock and local restore requests
│   ├── clipboard_history.py    # Pure Python history rules
│   └── style.qss               # Light theme
├── tests/                     # History, UI, and opt-in Windows tests
├── tools/                     # Screenshot renderer and Windows build script
├── docs/                      # Screenshot, test record, learning notes
├── .github/workflows/tests.yml
├── requirements.txt           # Runtime dependency
├── requirements-dev.txt       # Test dependencies
├── requirements-build.txt     # PyInstaller; only needed to build an EXE
├── launch.bat                 # Windows source launcher
├── ClipNest.spec              # Directory-based EXE and bundled resources
├── README.md
├── README.zh-CN.md
├── .gitignore
└── LICENSE
```

## How it works

`QClipboard.dataChanged` → check the MIME data → `ClipboardHistory.add()` → refresh
the list and preview.

`clipboard_history.py` has no GUI dependency. It owns the 100-entry limit,
duplicate checks, search, and deletion. The window uses stable record IDs so that
deleting a filtered item always targets the correct record. Internal copy actions
carry a small MIME marker so their notifications are not recorded again.

The stack is Python, PySide6/Qt Widgets, pytest, and Git. No SQLite or Windows
native clipboard APIs are used.

## Current limits

- No persistent history, images, file history, installer,
  or cloud sync in this version.
- Windows controls foreground activation. If focus does not return, select
  the destination window before pressing Ctrl+V.
- The UI is currently English; it can capture and display Unicode text.
- The limit is 100 entries, not a byte quota. Very large text can consume noticeable
  memory or take time to display.
- Clipboard delivery depends on the source application's supported formats and
  Qt/Windows notifications. A failed read is skipped with a message; the app waits
  for the next clipboard change.
- Windows 11 is the target. Other operating systems have not been validated.

## Contributing

Small, focused fixes and clear bug reports are welcome. Include the Windows,
Python, and PySide6 versions, steps to reproduce, and **synthetic** example text.
Do not include real passwords or personal clipboard contents. Run the ordinary
test suite before submitting changes.

## License

ClipNest's source code is available under the [MIT License](LICENSE). PySide6 and
Qt are separate dependencies with their own licenses; they are not relicensed by
this repository. See [third-party notices](THIRD_PARTY_NOTICES.md) for the Windows bundle.
