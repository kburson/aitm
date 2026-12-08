"""Local UNIX-domain IPC with bounded frames and host peer identity."""

import ctypes
import errno
import os
import select
import socket
import stat
import sys
from collections.abc import Callable, Iterator
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from pathlib import Path
from time import monotonic
from typing import ContextManager, Protocol

from .ledger import LedgerError, _check_acl, _pin_directory, _PinnedPath

_SOCKET = "wake.sock"
_ADDRESS_BYTES = 103
_FRAME_BYTES = 2048
_SOCKET_SECONDS = 0.03
_PENDING = {errno.EINPROGRESS, errno.EALREADY, errno.EAGAIN, errno.EWOULDBLOCK}


class WakeListener(Protocol):
    def receive(self) -> bytes | None: ...


class WakeTransport(Protocol):
    def send(self, root: Path, data: bytes) -> bool: ...

    def listen(
        self, root: Path, check: Callable[[], None]
    ) -> ContextManager[WakeListener]: ...


def _endpoint(directory: _PinnedPath) -> str:
    address = str(directory.path / _SOCKET)
    if len(os.fsencode(address)) > _ADDRESS_BYTES:
        raise LedgerError("Private wake socket address is too long")
    return address


def _socket_entry(directory: _PinnedPath) -> os.stat_result:
    directory.check()
    info = os.stat(_SOCKET, dir_fd=directory.fd, follow_symlinks=False)
    if (
        not stat.S_ISSOCK(info.st_mode)
        or info.st_uid != os.geteuid()
        or not os.path.samestat(info, os.lstat(_endpoint(directory)))
    ):
        raise LedgerError("Private wake socket identity is unavailable")
    return info


def _read_frame(fd: int, deadline: float) -> bytes:
    data = bytearray()
    while (remaining := deadline - monotonic()) > 0:
        if not select.select([fd], [], [], remaining)[0]:
            break
        try:
            part = os.read(fd, _FRAME_BYTES + 1 - len(data))
        except BlockingIOError:
            continue
        if not part:
            return bytes(data)
        data.extend(part)
        if len(data) > _FRAME_BYTES:
            raise ValueError("Wake frame is too large")
    raise ValueError("Wake frame deadline expired")


class _LinuxPeer(ctypes.Structure):
    _fields_ = [("pid", ctypes.c_int), ("uid", ctypes.c_uint), ("gid", ctypes.c_uint)]


def _peer_uid(connection: socket.socket) -> int:
    try:
        libc = ctypes.CDLL(None, use_errno=True)
        if sys.platform == "darwin":
            function = libc.getpeereid
            function.argtypes = [
                ctypes.c_int,
                ctypes.POINTER(ctypes.c_uint),
                ctypes.POINTER(ctypes.c_uint),
            ]
            function.restype = ctypes.c_int
            uid, gid = ctypes.c_uint(), ctypes.c_uint()
            if function(connection.fileno(), ctypes.byref(uid), ctypes.byref(gid)) == 0:
                return uid.value
        elif sys.platform == "linux":
            function = libc.getsockopt
            function.argtypes = [
                ctypes.c_int,
                ctypes.c_int,
                ctypes.c_int,
                ctypes.c_void_p,
                ctypes.POINTER(ctypes.c_uint),
            ]
            function.restype = ctypes.c_int
            peer = _LinuxPeer()
            expected = ctypes.sizeof(peer)
            size = ctypes.c_uint(expected)
            if (
                function(
                    connection.fileno(),
                    socket.SOL_SOCKET,
                    socket.SO_PEERCRED,
                    ctypes.byref(peer),
                    ctypes.byref(size),
                )
                == 0
                and size.value == expected
                and peer.pid > 0
            ):
                return peer.uid
    except (AttributeError, OSError):
        pass
    raise LedgerError("Private wake peer credentials are unavailable")


@dataclass(frozen=True, slots=True)
class NativeWakeListener:
    directory: _PinnedPath
    server: socket.socket
    identity: os.stat_result
    check: Callable[[], None]

    def receive(self) -> bytes | None:
        try:
            current = _socket_entry(self.directory)
            if (
                not os.path.samestat(self.identity, current)
                or stat.S_IMODE(current.st_mode) != 0o600
            ):
                return None
            client, _ = self.server.accept()
            with client:
                if _peer_uid(client) != os.geteuid():
                    return None
                client.setblocking(False)
                frame = _read_frame(client.fileno(), monotonic() + _SOCKET_SECONDS)
            self.check()
            self.directory.check()
            return frame
        except (LedgerError, OSError, ValueError):
            return None


class NativeWakeTransport:
    def send(self, root: Path, data: bytes) -> bool:
        if len(data) > _FRAME_BYTES:
            return False
        try:
            with (
                _pin_directory(root) as directory,
                socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection,
            ):
                info = _socket_entry(directory)
                if stat.S_IMODE(info.st_mode) != 0o600:
                    return False
                deadline = monotonic() + _SOCKET_SECONDS
                connection.setblocking(False)
                result = connection.connect_ex(_endpoint(directory))
                if result in _PENDING:
                    if not self._writable(connection, deadline):
                        return False
                    result = connection.getsockopt(socket.SOL_SOCKET, socket.SO_ERROR)
                if result or not os.path.samestat(info, _socket_entry(directory)):
                    return False
                pending = memoryview(data)
                while pending:
                    if not self._writable(connection, deadline):
                        return False
                    try:
                        sent = connection.send(pending)
                    except BlockingIOError:
                        continue
                    if sent == 0:
                        return False
                    pending = pending[sent:]
                if monotonic() > deadline:
                    return False
                connection.shutdown(socket.SHUT_WR)
                return True
        except (LedgerError, OSError, ValueError):
            return False

    @staticmethod
    def _writable(connection: socket.socket, deadline: float) -> bool:
        remaining = deadline - monotonic()
        return remaining > 0 and bool(select.select([], [connection], [], remaining)[1])

    @contextmanager
    def listen(
        self, root: Path, check: Callable[[], None]
    ) -> Iterator[NativeWakeListener]:
        with (
            _pin_directory(root) as directory,
            socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server,
        ):
            address = _endpoint(directory)
            try:
                self._reclaim(directory, check, address)
                check()
                directory.check()
                server.bind(address)
                created = _socket_entry(directory)
            except (OSError, ValueError):
                raise LedgerError("Private wake socket is unavailable") from None
            try:
                try:
                    if not os.path.samestat(created, _socket_entry(directory)):
                        raise LedgerError("Private wake socket changed")
                    os.chmod(_SOCKET, 0o600, dir_fd=directory.fd, follow_symlinks=False)
                    current = _socket_entry(directory)
                    if (
                        not os.path.samestat(created, current)
                        or stat.S_IMODE(current.st_mode) != 0o600
                    ):
                        raise LedgerError("Private wake socket changed")
                    check()
                    server.listen(8)
                    server.setblocking(False)
                except (NotImplementedError, OSError, ValueError):
                    raise LedgerError("Private wake socket is unavailable") from None
                yield NativeWakeListener(directory, server, created, check)
            finally:
                self._retire(directory, check, created)

    @staticmethod
    def _retire(
        directory: _PinnedPath, check: Callable[[], None], created: os.stat_result
    ) -> None:
        with suppress(OSError, LedgerError):
            check()
            if os.path.samestat(created, _socket_entry(directory)):
                os.unlink(_SOCKET, dir_fd=directory.fd)
                os.fsync(directory.fd)

    @staticmethod
    def _reclaim(
        directory: _PinnedPath, check: Callable[[], None], address: str
    ) -> None:
        try:
            previous = _socket_entry(directory)
        except FileNotFoundError:
            return
        if stat.S_IMODE(previous.st_mode) != 0o600:
            raise LedgerError("Unverified wake socket requires owner removal")
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as probe:
            probe.setblocking(False)
            if probe.connect_ex(address) != errno.ECONNREFUSED:
                raise LedgerError("Private wake endpoint is active or unavailable")
        if not os.path.samestat(previous, _socket_entry(directory)):
            raise LedgerError("Private wake socket changed")
        check()
        os.unlink(_SOCKET, dir_fd=directory.fd)
        os.fsync(directory.fd)


class NativeStatusTransport:
    def status_matches(self, endpoint: Path, payload: bytes) -> bool:
        try:
            with (
                _pin_directory(endpoint.parent) as directory,
                socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection,
            ):
                expected = endpoint.lstat()
                if (
                    not stat.S_ISSOCK(expected.st_mode)
                    or stat.S_IMODE(expected.st_mode) != 0o600
                    or expected.st_uid != os.geteuid()
                ):
                    return False
                _check_acl(endpoint)
                connection.settimeout(1)
                connection.connect(str(endpoint))
                if _peer_uid(connection) != os.geteuid():
                    return False
                with connection.makefile("rb") as response:
                    observed = response.read(len(payload) + 1)
                directory.check()
                return observed == payload and os.path.samestat(
                    expected, endpoint.lstat()
                )
        except (LedgerError, OSError):
            return False

    def serve_status(
        self,
        server: socket.socket,
        response: Callable[[], bytes | None],
        timeout: float,
    ) -> None:
        try:
            connection, _ = server.accept()
        except TimeoutError:
            return
        with connection:
            try:
                connection.settimeout(timeout)
                if _peer_uid(connection) == os.geteuid():
                    payload = response()
                    if payload is not None:
                        connection.sendall(payload)
            except (LedgerError, OSError):
                pass

    @contextmanager
    def status_listener(
        self, endpoint: Path, timeout: float
    ) -> Iterator[socket.socket]:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as server:
            server.bind(str(endpoint))
            endpoint.chmod(0o600)
            server.listen(4)
            server.settimeout(timeout)
            yield server
