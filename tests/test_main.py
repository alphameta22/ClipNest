"""Startup must acquire the instance lock before creating a clipboard listener."""

from clipnest import main
from clipnest.single_instance import InstanceError


def test_secondary_launch_never_constructs_a_window(app, monkeypatch):
    closed = []

    class ExistingInstance:
        def __init__(self, parent):
            pass

        def acquire(self):
            return False

        def close(self):
            closed.append(True)

    def unexpected_window():
        raise AssertionError("A secondary instance must not subscribe to the clipboard")

    monkeypatch.setattr(main, "create_application", lambda: app)
    monkeypatch.setattr(main, "SingleInstance", ExistingInstance)
    monkeypatch.setattr(main, "MainWindow", unexpected_window)
    assert main.main() == 0
    assert closed == [True]


def test_instance_failure_shows_error_without_opening_a_window(app, monkeypatch):
    messages = []

    def failed_instance(parent):
        raise InstanceError("运行状态目录不可用")

    def unexpected_window():
        raise AssertionError("A failed instance check must not create a listener")

    monkeypatch.setattr(main, "create_application", lambda: app)
    monkeypatch.setattr(main, "SingleInstance", failed_instance)
    monkeypatch.setattr(main, "MainWindow", unexpected_window)
    monkeypatch.setattr(main.QMessageBox, "critical", lambda *args: messages.append(args))
    assert main.main() == 1
    assert "运行状态目录不可用" in messages[0][2]
