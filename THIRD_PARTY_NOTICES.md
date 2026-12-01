# Third-party notices

ClipNest's own source code is MIT licensed. The bundled Python interpreter,
PySide6/Shiboken, Qt libraries, and PyInstaller bootloader have separate licenses.
Their copyright and license notices are not replaced by ClipNest's MIT license.

- **Python 3.13:** the interpreter's `LICENSE.txt` is copied to
  `_internal/licenses/Python`. Source: https://www.python.org/downloads/source/.
- **PySide6, Shiboken and Qt 6:** ClipNest uses these unmodified shared libraries.
  The installed PySide6 Essentials metadata lists LGPL-3.0-only OR GPL-2.0-only OR
  GPL-3.0-only. LGPLv3 and GPLv3 license texts are included under
  `_internal/licenses/Qt`; wheel metadata/notices are also preserved.
  Sources: https://code.qt.io/cgit/pyside/pyside-setup.git/ and
  https://code.qt.io/cgit/qt/qtbase.git/.
- **PyInstaller bootloader:** its license, including the bootloader exception,
  is retained under `_internal/pyinstaller-*.dist-info/licenses/COPYING.txt`.
  Source: https://github.com/pyinstaller/pyinstaller.

The Qt license texts in `docs/licenses` are verbatim copies from the Qt project's
`qtbase/LICENSES` directory. The build retains dynamically loaded DLLs in
`_internal`; compatible modified dependencies can be used there. Keep the complete
bundle and its notices together when redistributing. Match upstream sources and
notices to the dependency versions in the build being distributed.
