# Windows packaging / Windows 打包说明

## Build

Use Windows 11 x64 and the project virtual environment. From the repository root:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m tools.build_windows
```

`tools/build_windows.py` generates an ICO using the same Qt drawing code as the
tray, then invokes `ClipNest.spec`. Only the build environment needs PyInstaller.
The runtime dependency remains PySide6. Build output stays in this repository's
ignored `build/` and `dist/` directories; a rebuild replaces `dist/ClipNest`.
Exit any running copy from that output directory before rebuilding.

The spec uses `onedir` with a windowed executable and no UPX compression. It includes:

- The Python interpreter and required Qt modules/plugins collected by PyInstaller.
- `clipnest/style.qss` at the same relative package location used by `__file__`.
- The application icon embedded in the executable.
- ClipNest's license, Python's license, Qt license texts, wheel metadata, and
  third-party notices.

Distribute **all of `dist/ClipNest`**, with `_internal` intact. For example:

```powershell
Compress-Archive -LiteralPath .\dist\ClipNest -DestinationPath .\dist\ClipNest-v0.3.0-windows-x64.zip
```

Do not commit `.venv`, `build`, or `dist` into Git. This project does not automatically
publish a GitHub Release or upload the binary.

## Verification status

A local directory build was created and launched on the development Windows 11
machine. The stylesheet loaded, the Pause button worked, closing hid the window,
and a second EXE launch restored the same window. These observations do **not**
prove that a machine without Python can run the bundle.

**Clean Windows 11 without Python: not tested yet.** The development computer has
Python installed and no confirmed usable Windows Sandbox. A separate clean VM or
test computer is still required. Do not mark this release criterion as passed
based on PATH changes or a successful development-machine launch.

## Clean-machine acceptance steps / 干净电脑验收

On a clean Windows 11 x64 VM or PC without Python or Qt installed:

1. Copy only the ZIP; extract the complete folder to a path containing spaces or Chinese characters.
2. Disconnect networking. Double-click `ClipNest.exe` and confirm the styled window opens.
3. Copy synthetic multiline text in Notepad; confirm the history shows it.
4. Close ClipNest's window, copy another sample, and restore it by double-clicking its tray icon.
5. Right-click the tray icon. Pause, copy a sample, resume, and confirm the paused sample was not imported.
6. Launch the EXE repeatedly, including while hidden. Confirm one listener/window remains.
7. For v0.3 and later, put the cursor in Notepad, leave ClipNest hidden, and press Ctrl+Alt+V.
   Search for a sample, use the arrow keys, press Enter, then Ctrl+V. Check that the
   correct original text appears in Notepad. Repeat near a screen edge and cancel with Esc.
8. Change the shortcut, disable it and check that the tray still opens the panel.
   Restore your preferred shortcut and check that the setting survives a restart.
9. Choose **Exit ClipNest**. Confirm its process is gone, then reopen and confirm history is empty.
10. Record the Windows version, bundle SHA-256, observed results and any error messages in `TESTING.md`.

只上传测试结论和人工示例，不保存或分享个人剪贴板内容。此清单描述待执行步骤，不代表已经通过。
