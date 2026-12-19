# Verification record

Local v0.2.0 verification on **2026-11-30**, on `feature/system-tray`:

| Component | Observed version |
| --- | --- |
| OS | Windows 11, build 26200, x64 |
| Python | 3.13.7 |
| pip inside `.venv` | 25.2 |
| PySide6 | 6.12.0 |
| pytest | 9.2.0 |
| PyInstaller | 6.22.3 |
| PyInstaller hooks | 2026.10 |
| Git | 2.56.0.windows.4 |

## Results actually obtained

| Check | Result |
| --- | --- |
| Create an independent `.venv` and install PySide6/pytest | Passed |
| Resolve the checked-in requirement files in that environment | Passed |
| `python -m pip check` | No broken requirements found |
| Native Windows foundation window: show, resize, close | Passed |
| v0.1.0 baseline before changes | **46 passed, 1 skipped** |
| Ordinary v0.2.0 pytest suite | **67 passed, 2 skipped** |
| Explicit Windows clipboard + native tray integration run | **2 passed** |
| Concurrent launches, existing-instance notification, exit/restart and crash recovery | Passed in isolated real subprocesses |
| Batch launcher: different cwd, Chinese/spaces/symbols in path, broken venv, missing dependency/QSS, app failure | Passed using temporary fixture projects |
| Visual inspection of 1080 × 720 and 760 × 520 logical-pixel windows | Passed |
| Local PyInstaller directory build | Passed |
| Packaged EXE startup, QSS, Pause, close-to-hide and repeat-launch restore | Observed on this development machine |
| Packaged EXE's physical tray-menu clicks | Not manually completed; tray actions/exit are covered by source-level native integration tests |
| Clean Windows 11 without Python | **Not tested; still required** |
| GitHub-hosted CI for feature commit `44c17b6` | [Passed](https://github.com/alphameta22/ClipNest/actions/runs/46454468421) |

The two skipped ordinary-suite tests are the native tests run separately.
There are **69 distinct passing cases** across those runs. Test counts describe
this revision and may change with development. A successful local build and native
source test are not substituted for the outstanding clean-machine binary test.

Local build artifact: `ClipNest-v0.2.0-windows-x64.zip`, 48,363,309 bytes.
SHA-256: `d0f53edee2380adcf76f6ac16dfbcafdf02561a7fb5b64661e790f2b2a2d5a15`.
The packaged QSS hash matches the source file; Python DLL, Qt Widgets, Windows
platform plugin, and bundled license texts were checked. These are the files
prepared for the v0.2.0 release; clean-machine validation remains outstanding.

Screenshots use Qt's native Windows font rendering and artificial sample text.
The small-window screenshot is a local ignored artifact; the README screenshot
is kept in `docs/images/clipnest.png`.

## Windowless source launcher follow-up (2026-12-05)

After changing `launch.bat` to launch the selected environment's `pythonw.exe`,
the complete local suite reported **70 passed, 2 skipped**. The two optional native
Windows tests were not rerun for this launcher-only change.

The actual batch file was tested with isolated fixture projects. Checks confirmed
the selected `.venv` interpreter, a zero Windows console handle, successful startup
from a different working directory with Chinese characters/spaces/symbols in the
project path, and a child process remaining alive after the launcher returned.
Debug-mode output and failure codes, missing `pythonw.exe`, broken environments,
missing dependencies, and missing QSS were also checked.

This run used a fresh `--basetemp` directory under ignored `.artifacts/` and
`-p no:cacheprovider` because existing temporary/cache directories were inaccessible.
No system permissions were changed. Tests used synthetic fixture modules and did
not read the real clipboard. The v0.2.0 EXE was not rebuilt for this source-launcher fix.

## v0.2.1 release verification (2026-12-05)

- Complete local suite after the version bump: **70 passed, 2 skipped**.
- `python -m pip check`: no broken requirements found.
- PyInstaller directory build completed; the executable contains version `0.2.1`
  and uses the x64 Windows GUI subsystem.
- Bundled QSS matches the source. Python, Qt Widgets, the Windows platform plugin,
  and license files are present. All 233 files passed ZIP integrity verification.
- The ZIP was extracted to a path containing Chinese characters and spaces. The
  packaged app created its expected main window on this development Windows 11 PC.
  A second launch exited successfully while the first instance stayed running.
- Only the smoke-test processes were terminated for cleanup; this does not verify
  menu-driven exit. Native clipboard/tray interaction tests were not rerun, and
  a clean Windows 11 computer without Python is still **not tested**.

Artifact: `ClipNest-v0.2.1-windows-x64.zip`, 46,946,660 bytes.
SHA-256: `9c14b11cb943e8c44703823bea4d88ea6b4f27cd25d680fdc9ce9c63c09a6af3`.

## v0.3.0 development preview (2026-12-19)

Verified locally on Windows 11 with Python 3.13.7 and PySide6 6.12.0.

- The original v0.2.1 suite reported **70 passed, 2 skipped** before the changes.
- The preview suite reported **91 passed, 3 skipped**. A fresh project-local
  temporary directory and `-p no:cacheprovider` were used. Dependency checks passed.
- The two opt-in native shortcut and tray tests passed separately using synthetic
  clipboard data. The real system clipboard round-trip test was not run.
- The shortcut test registers a temporary Ctrl+Alt+Shift+9 binding with Windows,
  verifies that a conflicting registration fails, and posts a WM_HOTKEY message
  directly to the hidden test window. Qt handles selection, copying and cleanup.
  The test checks that the combination can be registered again after exit.
- Windows denied foreground activation to the background test runner. Focus
  restoration and switching away were covered with isolated tests. A physical
  shortcut from another foreground application and cross-app focus return still
  need a manual check.
- Rendered the main window at 1080 × 720 and 760 × 520 and the quick panel at
  452 × 432 logical pixels using synthetic examples. Screen placement tests
  include negative coordinates and taskbar edges.
- A PyInstaller x64 GUI preview was built in a separate directory. Verified its
  embedded version, new modules, QSS, runtime, licenses and all 235 ZIP entries.
  Extracted to a path containing Chinese characters and spaces. The EXE opened,
  stayed alive on close, opened and dismissed the panel via posted WM_HOTKEY
  messages, and restored its original window on another launch. The test process
  was then terminated. This did not test packaged tray-menu exit or a clean PC.

To exercise the two native tests that use a synthetic clipboard, open a fresh
PowerShell in the project folder and run

```powershell
$env:QT_QPA_PLATFORM = 'windows'
$env:CLIPNEST_TEST_NATIVE_SHORTCUT = '1'
$env:CLIPNEST_TEST_NATIVE_TRAY = '1'
.\.venv\Scripts\python.exe -m pytest -q tests/test_windows_shortcut.py tests/test_windows_tray.py
```

## v0.3.0 release verification (2026-12-19)

The final build embeds version `0.3.0`. The local Windows suite reported
**91 passed, 3 skipped**. The optional Windows shortcut and tray tests both
passed in a separate run using synthetic clipboard data. The real clipboard
round trip was not rerun. `pip check` found no broken requirements.

Verified the x64 GUI executable, all four quick-panel modules, the bundled QSS,
runtime files and license notices. All 235 ZIP entries passed integrity checks.
The extracted EXE opened from a path containing Chinese characters and spaces.
Closing the window kept the process alive. Two posted `WM_HOTKEY` messages
opened and dismissed the panel. Launching the EXE again restored the original
window. The test runner stopped its own process at the end.

Physical shortcut use from a different application, cross-app focus restoration,
packaged tray-menu exit and clean Windows 11 without Python remain unverified.

Artifact `ClipNest-v0.3.0-windows-x64.zip`, 47,070,589 bytes.
SHA-256 `859afd6529e84d2ff0404cb54ede3657f61d2e23b6b25ad7b8adc3813d959a0c`.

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
- Close-to-tray preserves history and listening; actual exit disconnects the listener and clears history.
- Tray status/menu synchronization, double-click restore, one-time non-sensitive notice, and no-tray fallback.
- Repeated and simultaneous starts; lock recovery after a process crash.
- A secondary or failed startup never constructs a clipboard listener.
- Windows launcher success/error paths without installing any dependencies into the system environment.
- Shortcut registration, conflict handling, preference saving, disabling and cleanup.
- Quick-panel keyboard and click paths, IME composition, pause state, cancellation and copy retry.
- Full-text matches beyond the initial summary, Unicode case folding and stable selection.
- Layout controls at three window sizes.

Ordinary tests do not subscribe to the Windows system clipboard. `conftest.py`
selects Qt's offscreen platform by default and supplies `FakeClipboard` to the
window.

## Optional native Windows clipboard test

This test **temporarily changes the real clipboard**. It copies synthetic text
from a separate Qt process, verifies recording while hidden and re-copying, then
tests tray pause/resume, window restore and clearing. The original MIME data is backed up in memory only and
restored at the end, unless the user has copied something else in the meantime.
Avoid other clipboard activity while it runs.

Use a separate PowerShell window for this optional command, then close that shell
when finished. The two variables apply to that shell and its child processes only:

```powershell
$env:QT_QPA_PLATFORM = 'windows'
$env:CLIPNEST_TEST_SYSTEM_CLIPBOARD = '1'
$env:CLIPNEST_TEST_NATIVE_TRAY = '1'
.\.venv\Scripts\python.exe -m pytest -q tests/test_windows_clipboard.py tests/test_windows_tray.py
```

The original clipboard data is never printed, included in screenshots, or saved
to disk by the test. The tests close their own application windows.
The native tray subprocess test uses a synthetic clipboard, a real Windows tray
icon/menu and Qt event loop. It triggers the tray actions and double-click signal,
then verifies the exit action actually terminates the subprocess. It does not
simulate a physical mouse double-click on Windows' taskbar.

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
validation on another Windows machine. Very large clipboard payloads remain a documented
limitation. A directory-based EXE has been built; an installer is not provided.
See [PACKAGING.md](PACKAGING.md) for the pending clean-machine
acceptance procedure. During the packaged UI check, the actual Pause button and
window close were clicked and repeat launch restored the same window. The UI
automation was interrupted before a complete physical tray-menu cycle. Test
process cleanup is not counted as successful menu-driven exit.
