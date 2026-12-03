"""Exercise the Core state filesystem without a Git or workflow fixture."""

import errno
import os
import subprocess
import sys

import pytest

from aitm_core.store.state_filesystem import PosixStateFilesystem

pytestmark = pytest.mark.skipif(
    sys.platform not in {"darwin", "linux"}, reason="POSIX state filesystem"
)


COMPETITOR = """
import fcntl
import sys

with open(sys.argv[1], 'a+b') as lock:
    try:
        fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print('blocked')
    else:
        print('acquired')
"""


def test_advisory_lock_refuses_competing_process_and_releases_on_failure(tmp_path):
    filesystem = PosixStateFilesystem()
    path = tmp_path / "clone-state" / "ref-mutation.lock"

    def compete():
        return subprocess.run(
            [sys.executable, "-c", COMPETITOR, str(path)],
            capture_output=True,
            timeout=5,
            check=True,
        ).stdout

    with pytest.raises(ValueError, match="leave guarded scope"):
        with filesystem.lock(path):
            assert compete() == b"blocked\n"
            raise ValueError("leave guarded scope")
    assert compete() == b"acquired\n"
    assert filesystem.exists(path)


def test_durable_state_writes_preserve_exact_bytes_and_surface_fsync_failure(
    tmp_path, monkeypatch
):
    filesystem = PosixStateFilesystem()
    journal = tmp_path / "state" / "journal"
    filesystem.append(journal, b"one\x00\r\n")
    filesystem.append(journal, b"two\xff\n")
    assert filesystem.read(journal) == b"one\x00\r\ntwo\xff\n"

    receipt = journal.with_name("receipt")
    filesystem.replace(receipt, b"confirmed\x00\n")

    def fail(_descriptor):
        raise OSError(errno.EIO, "injected fsync failure")

    with monkeypatch.context() as fault:
        fault.setattr(os, "fsync", fail)
        with pytest.raises(OSError, match="injected fsync failure"):
            filesystem.replace(receipt, b"unconfirmed")
        with pytest.raises(OSError, match="injected fsync failure"):
            filesystem.append(journal, b"pending\n")
    assert filesystem.read(receipt) == b"confirmed\x00\n"
    assert filesystem.read(journal) == b"one\x00\r\ntwo\xff\npending\n"
    assert set(journal.parent.iterdir()) == {journal, receipt}

    proposal = journal.with_name("proposal")
    filesystem.create(proposal, b"exact\n")
    filesystem.create(proposal, b"exact\n")
    assert filesystem.read(proposal) == b"exact\n"
    directory = journal.with_name("directory")
    directory.mkdir()
    symlink = journal.with_name("symlink")
    symlink.symlink_to(proposal)
    dangling = journal.with_name("dangling")
    dangling.symlink_to(journal.with_name("absent"))
    entries = set(journal.parent.iterdir())
    for foreign in (receipt, directory, symlink, dangling):
        original = foreign.lstat()
        with pytest.raises(FileExistsError):
            filesystem.create(foreign, b"exact\n")
        assert os.path.samestat(foreign.lstat(), original)
    assert filesystem.read(receipt) == b"confirmed\x00\n"
    assert filesystem.read(proposal) == b"exact\n"
    assert symlink.readlink() == proposal and dangling.is_symlink()
    assert set(journal.parent.iterdir()) == entries
