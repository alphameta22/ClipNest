# Verification record

Local verification on **2026-11-29**:

| Component | Observed version |
| --- | --- |
| OS | Windows 11, build 26200, x64 |
| Python | 3.13.7 |
| pip inside `.venv` | 25.2 |
| PySide6 | 6.12.0 |
| pytest | 9.2.0 |
| Git | 2.56.0.windows.4 |

## Results actually obtained

| Check | Result |
| --- | --- |
| Create an independent `.venv` and install PySide6/pytest | Passed |
| Resolve the checked-in requirement files in that environment | Passed |
| `python -m pip check` | No broken requirements found |
| Native Windows foundation window: show, resize, close | Passed |
| Ordinary pytest suite | **46 passed, 1 skipped** |
| Explicit Windows clipboard integration run | **1 passed** |
| Visual inspection of 1080 × 720 and 760 × 520 logical-pixel windows | Passed |
| GitHub-hosted CI | Not run; workflow configuration is provided |

The skipped test in the ordinary suite is the same Windows integration test that
was run separately. There are **47 distinct passing test cases across the two
runs**, not 48. Test counts describe this revision and may change with development.

Screenshots use Qt's native Windows font rendering and artificial sample text.
The small-window screenshot is a local ignored artifact; the README screenshot
is kept in `docs/images/clipnest.png`.

## Ordinary tests

From the project folder:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

The suite covers:

- Newest-first order, timestamps, Unicode, significant whitespace, and multiline text.
- Empty inputs, consecutive duplicates, non-consecutive repeats, and the 100-entry limit.
- Full-content case-insensitive search, stable-ID deletion, and clearing.
- Pause/resume with no automatic reads during pause and no catch-up on resume.
- Full original text on copying, including Windows CRLF line endings.
- Own-copy notifications, delayed duplicate notifications, file/image MIME filtering.
- Clipboard read failures, missing MIME data, raised and silent write failures.
- History cleanup and listener disconnection on close.
- Layout controls at three window sizes.

Ordinary tests do not subscribe to the Windows system clipboard. `conftest.py`
selects Qt's offscreen platform by default and supplies `FakeClipboard` to the
window.

## Optional Windows system clipboard test

This test **temporarily changes the real clipboard**. It copies synthetic text
from a separate Qt process, verifies recording and re-copying, then tests
pause/resume and clearing. The original MIME data is backed up in memory only and
restored at the end, unless the user has copied something else in the meantime.
Avoid other clipboard activity while it runs.

Use a separate PowerShell window for this optional command, then close that shell
when finished. The two variables apply to that shell and its child processes only:

```powershell
$env:QT_QPA_PLATFORM = 'windows'
$env:CLIPNEST_TEST_SYSTEM_CLIPBOARD = '1'
.\.venv\Scripts\python.exe -m pytest -q tests/test_windows_clipboard.py
```

The original clipboard data is never printed, included in screenshots, or saved
to disk by the test. The test closes its own application window.

## Recreate the documentation screenshot

```powershell
.\.venv\Scripts\python.exe -m tools.capture_screenshot
```

On Windows the script renders the real widgets with the native font engine,
injects a disconnected demo clipboard, and fills the history with synthetic text.
It never uses the current system clipboard as screenshot content.

## Limits of this verification

This is local verification on one Windows 11 machine. It is not a benchmark,
long-duration soak test, compatibility claim for every source application, or a
successful GitHub Actions run. Very large clipboard payloads remain a documented
limitation. No installer or standalone executable has been built.
