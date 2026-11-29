# ClipNest
<<<<<<< HEAD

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

ClipNest is a learning-focused first open-source project. Version 0.1.0 keeps its
history in memory and handles text only.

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
.\.venv\Scripts\python.exe -m clipnest.main
```

Using the virtual environment's Python directly avoids changing PowerShell's
execution policy or activating a script. Nothing is installed into system Python.

For later launches, only the final command is needed. Keep the project files
together: the window loads `clipnest/style.qss` at startup.

## Use

1. Launch ClipNest. The status starts at **Listening**, with an empty history.
2. Copy text in another application. It appears at the top of the history.
3. Select an entry to view it, then choose **Copy text** to reuse it.
4. Type in **Search your history** to filter entries by their full text.
5. Choose **Pause** before copying anything you do not want collected. Choose
   **Resume** when ready to collect new copies again.
6. Use **Delete** for the selected entry or **Clear all** for the entire history.

When you are reading an entry, incoming copies do not replace that preview.
Minimizing the window keeps listening active. Closing the window exits the app and
discards its history. There is no tray process or startup registration.

## Privacy behavior

- Clipboard history is processed locally and held only in process memory. ClipNest
  has no database, content files, analytics, uploads, or cloud sync.
- Clipboard text is never written to application debug logs.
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

Ordinary tests use offscreen Qt windows and an isolated fake clipboard. They never
read or modify the system clipboard. The real Windows clipboard test is skipped
unless explicitly enabled. See [the verification record](docs/TESTING.md) for the
commands, actual local results, and limitations.

A GitHub Actions workflow runs these ordinary tests on Windows with Python 3.13.
It is included as configuration; a successful remote run is not implied.

For a short explanation of the code and its development stages, read the
[Chinese development guide](docs/DEVELOPMENT.zh-CN.md).

## Project structure

```text
ClipNest/
├── clipnest/
│   ├── __init__.py             # Version
│   ├── main.py                 # QApplication and startup
│   ├── main_window.py          # Widgets, signals, clipboard interaction
│   ├── clipboard_history.py    # Pure Python history rules
│   └── style.qss               # Light theme
├── tests/                     # History, UI, and opt-in Windows tests
├── tools/capture_screenshot.py # Render synthetic examples in the real UI
├── docs/                      # Screenshot, test record, learning notes
├── .github/workflows/tests.yml
├── requirements.txt           # Runtime dependency
├── requirements-dev.txt       # Test dependencies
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

- No persistent history, images, file history, global hotkeys, tray icon, installer,
  or cloud sync in this version.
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
this repository.
=======
ClipNest 是一个 Windows 本地剪贴板历史管理工具。  核心用途：  用户复制过的文本可以被自动保存到程序运行期间的历史记录中，方便之后搜索、查看和重新复制。
>>>>>>> origin/main
