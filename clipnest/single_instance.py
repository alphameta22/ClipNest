"""A per-user Qt lock prevents duplicates; a local pipe requests window restore."""

import hashlib
from pathlib import Path
import time

from PySide6.QtCore import QLockFile, QObject, QStandardPaths, QTimer, Signal
from PySide6.QtNetwork import QLocalServer, QLocalSocket


class InstanceError(RuntimeError):
    """A startup problem that should be shown without starting another listener."""


class SingleInstance(QObject):
    show_requested = Signal()

    def __init__(self, parent: QObject, directory: Path | None = None) -> None:
        super().__init__(parent)
        directory = directory or Path(QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.AppLocalDataLocation
        ))
        try:
            directory.mkdir(parents=True, exist_ok=True)
        except OSError as error:
            raise InstanceError("无法创建 ClipNest 运行状态目录，请检查目录权限。") from error
        lock_path = directory.resolve() / "instance.lock"
        self.lock = QLockFile(str(lock_path))
        # A running app must not lose its lock simply because 30 seconds elapsed.
        self.lock.setStaleLockTime(0)
        digest = hashlib.sha256(str(lock_path).casefold().encode("utf-8")).hexdigest()[:32]
        self.server_name = f"ClipNest-{digest}"
        self.server = QLocalServer(self)
        self.server.setSocketOptions(QLocalServer.SocketOption.UserAccessOption)
        self.server.setMaxPendingConnections(4)
        self.server.newConnection.connect(self._accept_connections)
        self._owns_lock = False

    def acquire(self) -> bool:
        """True for the primary; False after an existing instance acknowledges."""
        if self.lock.tryLock(0):
            self._owns_lock = True
            # Unlike Unix sockets, Windows pipes alone do not guarantee exclusivity.
            if not self.server.listen(self.server_name):
                self.close()
                raise InstanceError("无法建立 ClipNest 本地通信，请稍后重试。")
            return True
        if self.lock.error() != QLockFile.LockError.LockFailedError:
            raise InstanceError("无法读取或锁定 ClipNest 运行状态，请检查目录权限。")
        self._notify_existing()
        return False

    def _notify_existing(self) -> None:
        socket = QLocalSocket()
        deadline = time.monotonic() + 5
        try:
            # Another process may hold the lock while still constructing its window.
            while time.monotonic() < deadline:
                socket.connectToServer(self.server_name)
                if socket.waitForConnected(200):
                    break
                socket.abort()
                time.sleep(0.05)
            else:
                raise InstanceError("ClipNest 已在运行，但暂时无法响应。请稍后重试。")
            socket.write(b"show\n")
            if socket.bytesToWrite() and not socket.waitForBytesWritten(500):
                raise InstanceError("无法通知正在运行的 ClipNest，请稍后重试。")
            while time.monotonic() < deadline:
                if socket.canReadLine():
                    if bytes(socket.readLine(16)) == b"ok\n":
                        return
                    break
                if socket.state() == QLocalSocket.LocalSocketState.UnconnectedState:
                    break
                socket.waitForReadyRead(100)
            raise InstanceError("ClipNest 已在运行，但窗口尚未响应。请稍后重试。")
        finally:
            socket.abort()

    def _accept_connections(self) -> None:
        while self.server.hasPendingConnections():
            socket = self.server.nextPendingConnection()
            socket.setReadBufferSize(32)
            socket.disconnected.connect(socket.deleteLater)
            timeout = QTimer(socket)
            timeout.setSingleShot(True)
            timeout.timeout.connect(socket.abort)
            timeout.timeout.connect(socket.deleteLater)
            timeout.start(1500)
            socket.readyRead.connect(lambda s=socket: self._read_request(s))
            if socket.bytesAvailable():
                self._read_request(socket)

    def _read_request(self, socket: QLocalSocket) -> None:
        if socket.canReadLine():
            if bytes(socket.readLine(16)) == b"show\n":
                self.show_requested.emit()
                socket.write(b"ok\n")
                socket.flush()
            socket.disconnectFromServer()
        elif socket.bytesAvailable() >= 16:
            socket.abort()

    def close(self) -> None:
        self.server.close()
        for socket in self.server.findChildren(QLocalSocket):
            socket.abort()
            socket.deleteLater()
        if self._owns_lock:
            self.lock.unlock()
            self._owns_lock = False
