"""Use separate processes and isolated locks to test real Qt local IPC."""

import os
from pathlib import Path
import subprocess
import sys
import time

import pytest

from clipnest.single_instance import InstanceError, SingleInstance


WORKER = """
import sys
from pathlib import Path
from PySide6.QtCore import QCoreApplication, QTimer
from clipnest.single_instance import SingleInstance
app = QCoreApplication([])
instance = SingleInstance(app, Path(sys.argv[1]))
if not instance.acquire():
    print('secondary', flush=True)
    sys.exit(0)
print('primary', flush=True)
instance.show_requested.connect(lambda: print('shown', flush=True))
Path(sys.argv[2]).touch()
QTimer.singleShot(int(sys.argv[3]), app.quit)
app.exec()
instance.close()
"""


def start_worker(directory, ready, lifetime=2000):
    return subprocess.Popen(
        [sys.executable, "-c", WORKER, str(directory), str(ready), str(lifetime)],
        cwd=Path(__file__).resolve().parents[1],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
    )


def wait_ready(process, path):
    deadline = time.monotonic() + 5
    while not path.exists():
        if process.poll() is not None or time.monotonic() > deadline:
            raise AssertionError("Primary instance did not become ready")
        time.sleep(0.02)


def finish(process):
    output, error = process.communicate(timeout=10)
    assert process.returncode == 0, error
    return output.splitlines()


def stop(process):
    if process.poll() is None:
        process.kill()
    process.communicate(timeout=5)


def test_second_instance_notifies_primary_and_clean_exit_allows_restart(tmp_path):
    directory = tmp_path / "state"
    ready = tmp_path / "ready"
    primary = start_worker(directory, ready)
    try:
        wait_ready(primary, ready)
        secondary = start_worker(directory, tmp_path / "secondary")
        try:
            assert finish(secondary) == ["secondary"]
        finally:
            stop(secondary)
        assert finish(primary) == ["primary", "shown"]
        assert not (directory / "instance.lock").exists()
    finally:
        stop(primary)
    restarted = start_worker(directory, tmp_path / "restarted", lifetime=50)
    try:
        assert finish(restarted) == ["primary"]
    finally:
        stop(restarted)


def test_simultaneous_launches_have_only_one_primary(tmp_path):
    processes = [start_worker(tmp_path / "state", tmp_path / f"ready-{i}") for i in range(3)]
    try:
        results = [finish(process) for process in processes]
        assert sum("primary" in result for result in results) == 1
        assert sum("secondary" in result for result in results) == 2
        assert sum(result.count("shown") for result in results) == 2
    finally:
        for process in processes:
            stop(process)


def test_crashed_primary_does_not_leave_permanent_lock(tmp_path):
    ready = tmp_path / "ready"
    process = start_worker(tmp_path / "state", ready, lifetime=30000)
    try:
        wait_ready(process, ready)
    finally:
        stop(process)
    restarted = start_worker(tmp_path / "state", tmp_path / "restarted", lifetime=50)
    try:
        assert finish(restarted) == ["primary"]
    finally:
        stop(restarted)


def test_unusable_state_directory_has_a_clear_error(app, tmp_path):
    invalid = tmp_path / "file"
    invalid.write_text("not a directory")
    with pytest.raises(InstanceError, match="运行状态目录"):
        SingleInstance(app, invalid)
