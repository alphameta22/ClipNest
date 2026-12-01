# Build with: .\.venv\Scripts\python.exe -m tools.build_windows
from pathlib import Path
import sys

from PyInstaller.utils.hooks import copy_metadata

root = Path(SPECPATH)
metadata = (copy_metadata("PySide6_Essentials") + copy_metadata("shiboken6")
            + copy_metadata("pyinstaller"))
a = Analysis(
    [str(root / "clipnest" / "main.py")],
    pathex=[str(root)],
    binaries=[],
    datas=[
        (str(root / "clipnest" / "style.qss"), "clipnest"),
        (str(root / "LICENSE"), "licenses/ClipNest"),
        (str(root / "THIRD_PARTY_NOTICES.md"), "."),
        (str(root / "docs" / "licenses"), "licenses/Qt"),
        (str(Path(sys.base_prefix) / "LICENSE.txt"), "licenses/Python"),
    ] + metadata,
    hiddenimports=[],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name="ClipNest",
    console=False,
    upx=False,
    icon=str(root / "build" / "clipnest.ico"),
)
coll = COLLECT(exe, a.binaries, a.datas, name="ClipNest", upx=False)
