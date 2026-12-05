# Changelog

## 0.2.1 — 2026-12-05

- Start the source app with the selected environment's `pythonw.exe`, then close the launcher so no terminal needs to remain open.
- Add `launch.bat --debug` for foreground output and error diagnosis.
- Explain how to repair a missing `pythonw.exe` and retain existing environment/dependency/resource checks.
- Test detached startup, console-free child processes, debug output, and error handling; update both READMEs.
- Rebuild the Windows directory bundle with version 0.2.1. Clean Windows 11 testing without Python remains pending.

## 0.2.0 — 2026-12-01

- Add a system tray with show, pause, resume, and exit actions and visible listening status.
- Hide on window close; keep the listener running until explicit exit. Fall back to normal close if no tray is available.
- Prevent duplicate listeners with a per-user lock and restore an existing window on another launch.
- Add `launch.bat` with project environment preference and Chinese diagnostics.
- Add a PyInstaller directory build including QSS, icon, and dependency notices.
- Add tray/lifecycle, multi-process, launcher, and native Windows tests.
- Clarify background behavior and privacy in both READMEs.
- Clean Windows 11 testing without Python remains pending; see the release notes for the verified scope.

## 0.1.0

- Initial text-only, in-memory clipboard history with search, preview, copy, pause, delete, and clear.
