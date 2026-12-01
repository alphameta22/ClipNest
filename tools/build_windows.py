"""Create the application icon and a complete, directory-based Windows bundle."""

from pathlib import Path
import subprocess
import sys

from PySide6.QtWidgets import QApplication

from clipnest.system_tray import application_icon


def main() -> int:
    if sys.platform != "win32":
        raise SystemExit("Build the Windows bundle on Windows.")
    root = Path(__file__).resolve().parents[1]
    # PyInstaller replaces its output folder; reject redirected paths outside this repo.
    for relative in ("build", "build/ClipNest", "dist", "dist/ClipNest"):
        if not (root / relative).resolve().is_relative_to(root):
            raise SystemExit(f"Build output must stay inside the project: {relative}")
    build = root / "build"
    build.mkdir(exist_ok=True)
    app = QApplication([])
    if not application_icon().pixmap(256, 256).save(str(build / "clipnest.ico"), "ICO"):
        raise SystemExit("Could not create the Windows application icon.")
    result = subprocess.run(
        [sys.executable, "-m", "PyInstaller", "--noconfirm", str(root / "ClipNest.spec")],
        cwd=root,
        check=False,
    )
    app.quit()
    if result.returncode == 0:
        print(f"Built {root / 'dist' / 'ClipNest' / 'ClipNest.exe'}")
        print("Distribute the entire ClipNest folder, including _internal.")
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
