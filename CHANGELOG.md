# Changelog

## 0.2.0 — 2026-11-30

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
