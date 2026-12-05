"""Run the actual batch launcher against isolated small fixture projects."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import time
import venv

import PySide6
import pytest


pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows batch launcher")
ROOT = Path(__file__).resolve().parents[1]


def run_launcher(directory, cwd, *, debug=False):
    arguments = " --debug" if debug else ""
    return subprocess.run(
        f'cmd.exe /d /s /c ""{directory / "launch.bat"}"{arguments}"',
        cwd=cwd,
        input="\n",
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
        timeout=15,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )


def wait_for_file(path):
    deadline = time.monotonic() + 5
    while not path.exists() and time.monotonic() < deadline:
        time.sleep(0.05)
    assert path.exists(), f"The fixture did not create {path.name}"


@pytest.fixture
def project(tmp_path):
    project = tmp_path / "测试项目 with spaces & exclamation!"
    project.mkdir()
    shutil.copyfile(ROOT / "launch.bat", project / "launch.bat")
    package = project / "clipnest"
    package.mkdir()
    (package / "__init__.py").touch()
    (package / "style.qss").touch()
    # The batch wrapper should invoke this project's module, not one in cwd.
    (package / "main.py").write_text(
        "import ctypes, json, sys, time\n"
        "from pathlib import Path\n"
        "assert Path('clipnest/style.qss').is_file()\n"
        "Path('launch-result.tmp').write_text(json.dumps({\n"
        "    'executable': sys.executable,\n"
        "    'console': ctypes.windll.kernel32.GetConsoleWindow(),\n"
        "}), encoding='utf-8')\n"
        "Path('launch-result.tmp').replace('launch-result.json')\n"
        "if sys.stdout is not None:\n"
        "    print('LAUNCH_OK')\n"
        "deadline = time.monotonic() + 20\n"
        "while Path('hold-open').exists() and not Path('stop').exists() and time.monotonic() < deadline:\n"
        "    time.sleep(0.05)\n"
        "Path('finished').touch()\n",
        encoding="utf-8",
    )
    return project


def add_environment(project, with_dependencies=True):
    environment = project / ".venv"
    venv.EnvBuilder(with_pip=False).create(environment)
    if with_dependencies:
        # Reuse installed Qt only in this disposable test environment; no pip/network.
        packages = environment / "Lib" / "site-packages"
        (packages / "test-qt.pth").write_text(
            str(Path(PySide6.__file__).resolve().parent.parent) + "\n", encoding="utf-8"
        )


def test_launch_uses_venv_and_project_directory_with_unicode_spaces_and_symbols(project, tmp_path):
    add_environment(project)
    result = run_launcher(project, tmp_path)
    assert result.returncode == 0, result.stdout
    wait_for_file(project / "finished")
    launched = json.loads((project / "launch-result.json").read_text(encoding="utf-8"))
    assert Path(launched["executable"]) == project / ".venv" / "Scripts" / "pythonw.exe"
    assert launched["console"] == 0


def test_launcher_exits_while_windowless_child_remains_running(project, tmp_path):
    add_environment(project)
    (project / "hold-open").touch()
    try:
        result = run_launcher(project, tmp_path)
        assert result.returncode == 0, result.stdout
        wait_for_file(project / "launch-result.json")
        assert not (project / "finished").exists()
    finally:
        (project / "stop").touch()
        if (project / "launch-result.json").exists():
            wait_for_file(project / "finished")


def test_debug_mode_keeps_console_output(project, tmp_path):
    add_environment(project)
    result = run_launcher(project, tmp_path, debug=True)
    assert result.returncode == 0, result.stdout
    assert "LAUNCH_OK" in result.stdout
    assert (project / "finished").exists()


def test_missing_pythonw_shows_repair_and_debug_instructions(project, tmp_path):
    add_environment(project)
    (project / ".venv" / "Scripts" / "pythonw.exe").unlink()
    result = run_launcher(project, tmp_path)
    assert result.returncode == 1
    assert "缺少 pythonw.exe" in result.stdout
    assert "请修复 Python 或重建 .venv" in result.stdout
    assert "launch.bat --debug" in result.stdout


def test_broken_venv_shows_chinese_error(project, tmp_path):
    (project / ".venv").mkdir()
    result = run_launcher(project, tmp_path)
    assert result.returncode == 1
    assert "项目 .venv 不完整" in result.stdout


def test_missing_dependencies_show_install_instructions(project, tmp_path):
    add_environment(project, with_dependencies=False)
    result = run_launcher(project, tmp_path)
    assert result.returncode == 1
    assert "缺少 PySide6" in result.stdout
    assert "pip install -r requirements.txt" in result.stdout


def test_missing_stylesheet_has_clear_error(project, tmp_path):
    add_environment(project)
    (project / "clipnest" / "style.qss").unlink()
    result = run_launcher(project, tmp_path)
    assert result.returncode == 1
    assert "找不到 clipnest\\style.qss" in result.stdout


def test_failed_app_in_debug_mode_stays_nonzero_and_explains_failure(project, tmp_path):
    add_environment(project)
    (project / "clipnest" / "main.py").write_text("raise SystemExit(1)\n", encoding="utf-8")
    result = run_launcher(project, tmp_path, debug=True)
    assert result.returncode == 1
    assert "ClipNest 未能正常运行" in result.stdout
