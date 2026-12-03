"""Native UNIX socket transport contract, independent of scheduler policy."""

import os
import socket
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest

from aitm_usage.ledger import LedgerError
from aitm_usage.local_ipc import NativeWakeTransport


@pytest.mark.skipif(
    sys.platform not in {"darwin", "linux"}, reason="native peer credentials"
)
def test_local_wake_transport_reads_bounded_bytes_and_preserves_replacement():
    with TemporaryDirectory(dir=Path("/tmp").resolve(), prefix="aitm-wake-") as raw:
        root = Path(raw)
        endpoint = root / "wake.sock"
        adapter = NativeWakeTransport()
        other = root / "other"
        other.write_bytes(b"untouched")
        endpoint.symlink_to(other)
        assert not adapter.send(root, b"must refuse")
        with pytest.raises(LedgerError, match="socket identity"):
            with adapter.listen(root, lambda: None):
                pytest.fail("symlink target was accepted")
        assert other.read_bytes() == b"untouched" and endpoint.is_symlink()
        endpoint.unlink()
        with adapter.listen(root, lambda: None) as listener:
            assert adapter.send(root, b"exact wake bytes\n")
            assert listener.receive() == b"exact wake bytes\n"
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as oversized:
                oversized.connect(str(endpoint))
                oversized.sendall(b"x" * 2049)
                oversized.shutdown(socket.SHUT_WR)
                assert listener.receive() is None
            endpoint.unlink()
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as replacement:
                replacement.bind(str(endpoint))
                endpoint.chmod(0o600)
                observed = endpoint.lstat()
                assert listener.receive() is None
        assert os.path.samestat(observed, endpoint.lstat())
