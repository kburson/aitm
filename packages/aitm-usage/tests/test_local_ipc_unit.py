"""Check bounded IPC behavior with injected endpoint and peer observations."""

import ctypes
import errno
import os
import socket
import stat
from contextlib import nullcontext
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, call

import pytest

from aitm_usage import local_ipc
from aitm_usage.ledger import LedgerError

ROOT = Path("/fixture")
UID = 501
PAYLOAD = b"owner response"


def _socket_info(mode=0o600, *, uid=UID, inode=14):
    return os.stat_result((stat.S_IFSOCK | mode, inode, 1, 1, uid, 0, 0, 0, 0, 0))


@pytest.mark.parametrize("event", ["timeout", "interrupted", "not-ready"])
def test_read_frame_has_end_to_end_deadline_and_retries_transient_read(
    monkeypatch, event
):
    clock = Mock(return_value=0.0)
    ready = Mock(return_value=([7], [], []))
    read = Mock()
    monkeypatch.setattr(local_ipc, "monotonic", clock)
    monkeypatch.setattr(local_ipc, "select", SimpleNamespace(select=ready))
    monkeypatch.setattr(local_ipc, "os", SimpleNamespace(read=read))
    if event == "interrupted":
        read.side_effect = [BlockingIOError(), b"wake", b""]
        assert local_ipc._read_frame(7, 0.1) == b"wake"
        assert read.call_args_list == [call(7, 2049), call(7, 2049), call(7, 2045)]
    else:
        if event == "timeout":
            clock.return_value = 0.1
        else:
            ready.return_value = ([], [], [])
        with pytest.raises(ValueError, match="deadline expired"):
            local_ipc._read_frame(7, 0.1)
        read.assert_not_called()


@pytest.mark.parametrize(
    "reply",
    ["darwin", "darwin-refused", "linux", "linux-invalid", "unavailable", "missing"],
)
def test_peer_uid_requires_successful_kernel_credentials(monkeypatch, reply):
    def getpeereid(fd, uid, gid):
        assert fd == 81
        if reply == "darwin":
            ctypes.cast(uid, ctypes.POINTER(ctypes.c_uint)).contents.value = UID
            return 0
        return -1

    def getsockopt(fd, level, option, peer, size):
        assert (fd, level, option) == (81, socket.SOL_SOCKET, 17)
        observed = ctypes.cast(peer, ctypes.POINTER(local_ipc._LinuxPeer)).contents
        observed.pid = 45 if reply == "linux" else 0
        observed.uid = UID
        assert ctypes.cast(
            size, ctypes.POINTER(ctypes.c_uint)
        ).contents.value == ctypes.sizeof(observed)
        return 0

    platform = "darwin" if reply.startswith("darwin") else "linux"
    local_socket = SimpleNamespace(SOL_SOCKET=socket.SOL_SOCKET, SO_PEERCRED=17)
    library = SimpleNamespace(getpeereid=Mock(side_effect=getpeereid))
    if reply != "missing":
        library.getsockopt = Mock(side_effect=getsockopt)
    cdll = Mock(return_value=library)
    if reply == "unavailable":
        cdll.side_effect = OSError("kernel adapter unavailable")
    fake_ctypes = SimpleNamespace(
        **{
            name: getattr(ctypes, name)
            for name in ("c_int", "c_uint", "c_void_p", "POINTER", "sizeof", "byref")
        },
        CDLL=cdll,
    )
    monkeypatch.setattr(local_ipc, "ctypes", fake_ctypes)
    monkeypatch.setattr(local_ipc, "socket", local_socket)
    monkeypatch.setattr(local_ipc, "sys", SimpleNamespace(platform=platform))
    connection = SimpleNamespace(fileno=lambda: 81)
    if reply in ("darwin", "linux"):
        assert local_ipc._peer_uid(connection) == UID
    else:
        with pytest.raises(LedgerError, match="credentials are unavailable"):
            local_ipc._peer_uid(connection)
    cdll.assert_called_once_with(None, use_errno=True)


@pytest.fixture
def transport(monkeypatch):
    directory = SimpleNamespace(path=ROOT, fd=5, check=Mock())
    connection = MagicMock(spec=socket.socket)
    connection.__enter__.return_value = connection
    connection.connect_ex.return_value = 0
    info = _socket_info()
    connection.makefile.return_value = BytesIO(PAYLOAD)
    fs = SimpleNamespace(
        fsencode=os.fsencode,
        path=os.path,
        geteuid=lambda: UID,
        chmod=Mock(),
        unlink=Mock(),
        fsync=Mock(),
    )
    sockets = SimpleNamespace(
        AF_UNIX=socket.AF_UNIX,
        SOCK_STREAM=socket.SOCK_STREAM,
        SHUT_WR=socket.SHUT_WR,
        socket=Mock(return_value=connection),
    )
    entry = Mock(return_value=info)
    peer = Mock(return_value=UID)
    acl = Mock()
    monkeypatch.setattr(local_ipc, "_pin_directory", lambda _: nullcontext(directory))
    monkeypatch.setattr(local_ipc, "_socket_entry", entry)
    monkeypatch.setattr(local_ipc, "_peer_uid", peer)
    monkeypatch.setattr(local_ipc, "_check_acl", acl)
    monkeypatch.setattr(local_ipc, "socket", sockets)
    monkeypatch.setattr(local_ipc, "os", fs)
    monkeypatch.setattr(local_ipc, "monotonic", lambda: 0.0)
    return SimpleNamespace(
        directory=directory,
        connection=connection,
        info=info,
        entry=entry,
        peer=peer,
        acl=acl,
        fs=fs,
        sockets=sockets,
    )


@pytest.mark.parametrize(
    "failure", ["oversize", "public-mode", "zero-write", "elapsed", "changed-inode"]
)
def test_send_refuses_incomplete_or_unowned_wake_without_signal(
    transport, monkeypatch, failure
):
    wake = local_ipc.NativeWakeTransport()
    monkeypatch.setattr(wake, "_writable", Mock(return_value=True))
    raw = b"x" * (local_ipc._FRAME_BYTES + 1) if failure == "oversize" else b"x"
    transport.connection.send.return_value = 1
    if failure == "public-mode":
        transport.entry.return_value = _socket_info(0o644)
    elif failure == "zero-write":
        transport.connection.send.return_value = 0
    elif failure == "elapsed":
        monkeypatch.setattr(local_ipc, "monotonic", Mock(side_effect=[0.0, 2.0]))
    elif failure == "changed-inode":
        transport.entry.side_effect = [transport.info, _socket_info(inode=15)]
    assert not wake.send(ROOT, raw)
    transport.connection.shutdown.assert_not_called()
    if failure in ("oversize", "public-mode", "changed-inode"):
        transport.connection.send.assert_not_called()


@pytest.mark.parametrize(
    "failure", ["bind", "before-mode", "after-mode", "mode-unsupported"]
)
def test_listen_preserves_an_unverified_replacement(transport, monkeypatch, failure):
    wake = local_ipc.NativeWakeTransport()
    monkeypatch.setattr(wake, "_reclaim", Mock())
    replacement = _socket_info(inode=16)
    if failure == "bind":
        transport.connection.bind.side_effect = OSError("cannot bind")
    elif failure == "before-mode":
        transport.entry.side_effect = [transport.info, replacement, replacement]
    elif failure == "after-mode":
        transport.entry.side_effect = [
            transport.info,
            transport.info,
            replacement,
            replacement,
        ]
    else:
        transport.fs.chmod.side_effect = NotImplementedError
        transport.entry.side_effect = [transport.info, transport.info, replacement]
    with pytest.raises(LedgerError, match="socket is unavailable|socket changed"):
        with wake.listen(ROOT, Mock()):
            pytest.fail("unverified socket was offered")
    transport.fs.unlink.assert_not_called()


def test_reclaim_refuses_to_unlink_changed_endpoint_after_refused_probe(transport):
    transport.connection.connect_ex.return_value = errno.ECONNREFUSED
    transport.entry.side_effect = [transport.info, _socket_info(inode=16)]
    verify = Mock()
    with pytest.raises(LedgerError, match="socket changed"):
        local_ipc.NativeWakeTransport._reclaim(
            transport.directory, verify, "/fixture/wake.sock"
        )
    transport.fs.unlink.assert_not_called()
    verify.assert_not_called()


@pytest.mark.parametrize(
    "scenario", ["mode", "peer", "io-error", "bytes", "inode", "matching"]
)
def test_status_requires_exact_response_from_same_private_endpoint(
    transport, monkeypatch, scenario
):
    endpoint = ROOT / "status"
    lstat = Mock(return_value=transport.info)
    monkeypatch.setattr(Path, "lstat", lambda path: lstat(path))

    if scenario == "mode":
        lstat.return_value = _socket_info(0o644)
    elif scenario == "peer":
        transport.peer.return_value = UID + 1
    elif scenario == "io-error":
        transport.connection.connect.side_effect = OSError("fixture")
    elif scenario == "bytes":
        transport.connection.makefile.return_value = BytesIO(PAYLOAD + b"x")
    elif scenario == "inode":
        lstat.side_effect = [transport.info, _socket_info(inode=16)]

    assert local_ipc.NativeStatusTransport().status_matches(endpoint, PAYLOAD) is (
        scenario == "matching"
    )
    if scenario in ("mode", "peer", "io-error"):
        transport.connection.makefile.assert_not_called()
    if scenario in ("bytes", "inode", "matching"):
        transport.directory.check.assert_called_once_with()


@pytest.mark.parametrize(
    "scenario", ["timeout", "foreign", "unavailable", "no-payload", "payload"]
)
def test_status_server_keeps_private_response_behind_peer_check(transport, scenario):
    server = Mock()
    server.accept.return_value = (transport.connection, None)
    response = Mock(return_value=PAYLOAD)
    if scenario == "timeout":
        server.accept.side_effect = TimeoutError
    elif scenario == "foreign":
        transport.peer.return_value = UID + 1
    elif scenario == "unavailable":
        transport.peer.side_effect = LedgerError("fixture")
    elif scenario == "no-payload":
        response.return_value = None

    local_ipc.NativeStatusTransport().serve_status(server, response, 0.1)

    if scenario == "payload":
        transport.connection.sendall.assert_called_once_with(PAYLOAD)
    else:
        transport.connection.sendall.assert_not_called()
    if scenario in ("timeout", "foreign", "unavailable"):
        response.assert_not_called()


def test_status_listener_binds_private_endpoint_before_listen(transport, monkeypatch):
    endpoint = ROOT / "status"
    chmod = Mock()
    # Put filesystem and socket operations on one spy to assert their order.
    operations = Mock()
    operations.attach_mock(chmod, "chmod")
    operations.attach_mock(transport.connection.bind, "bind")
    operations.attach_mock(transport.connection.listen, "listen")
    operations.attach_mock(transport.connection.settimeout, "settimeout")
    monkeypatch.setattr(Path, "chmod", lambda path, mode: chmod(path, mode))

    with local_ipc.NativeStatusTransport().status_listener(endpoint, 0.1) as bound:
        assert bound is transport.connection
        assert operations.mock_calls == [
            call.bind(str(endpoint)),
            call.chmod(endpoint, 0o600),
            call.listen(4),
            call.settimeout(0.1),
        ]
