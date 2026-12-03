"""Native filesystem contract for executable hooks and private cache receipts."""

import os
import stat

import pytest

from aitm_core.store.managed_files import (
    FileChanged,
    PosixManagedFiles,
    PublicationUnconfirmed,
)
from aitm_core.verification.cache_filesystem import PosixCacheFilesystem


def test_hook_preserves_original_mode_and_refuses_a_replaced_endpoint(tmp_path):
    files = PosixManagedFiles()
    directory = tmp_path / "native\\hooks\r\n"
    directory.mkdir()
    configured = tmp_path / "configured-hooks"
    configured.symlink_to(directory, target_is_directory=True)
    selected = files.configured_hooks_directory(configured)
    assert selected == directory.resolve()
    with pytest.raises(ValueError, match="relative file path"):
        files.snapshot(selected / ".." / "outside")
    target = selected / "pre-push"
    backup = target.with_name(".pre-push.aitm-original")
    files.publish(target, b"original\n", 0o700, observed=None)
    previous = files.snapshot(target)
    assert previous.executable and previous.mode == 0o700
    linked = files.backup(target, backup, observed=previous)
    assert target.samefile(backup)
    previous_umask = os.umask(0o077)
    try:
        files.publish(target, b"wrapper\n", 0o755, observed=linked)
    finally:
        os.umask(previous_umask)
    assert (backup.read_bytes(), stat.S_IMODE(backup.stat().st_mode)) == (
        b"original\n",
        0o700,
    )
    assert stat.S_IMODE(target.stat().st_mode) == 0o755

    expected = files.snapshot(target)
    target.unlink()
    foreign = tmp_path / "foreign"
    foreign.write_bytes(b"untouched")
    target.symlink_to(foreign)
    with pytest.raises((FileChanged, OSError)):
        files.publish(target, b"must not replace\n", 0o755, observed=expected)
    assert foreign.read_bytes() == b"untouched" and target.is_symlink()


def test_receipt_publication_syncs_bytes_and_directory_before_return(
    tmp_path, monkeypatch
):
    files = PosixCacheFilesystem()
    receipt = tmp_path / "native\\cache\r\n" / "receipt.json"
    calls = []
    sync = os.fsync

    def trace(descriptor):
        state = os.fstat(descriptor)
        calls.append("directory" if stat.S_ISDIR(state.st_mode) else "file")
        sync(descriptor)

    monkeypatch.setattr(os, "fsync", trace)
    raw = b'{"receipt":true}\n'
    files.publish_receipt(receipt, raw)
    assert files.read_receipt(receipt) == raw
    assert calls == ["file", "directory"]
    assert stat.S_IMODE(receipt.stat().st_mode) == 0o600

    def fail_before_publication(descriptor):
        if not stat.S_ISDIR(os.fstat(descriptor).st_mode):
            raise OSError("staging file sync failed")
        sync(descriptor)

    monkeypatch.setattr(os, "fsync", fail_before_publication)
    with pytest.raises(OSError, match="staging file sync failed"):
        files.publish_receipt(receipt, b"unpublished")
    assert files.read_receipt(receipt) == raw
    assert tuple(receipt.parent.iterdir()) == (receipt,)

    def fail_after_publication(descriptor):
        if stat.S_ISDIR(os.fstat(descriptor).st_mode):
            raise OSError("directory sync failed")
        sync(descriptor)

    monkeypatch.setattr(os, "fsync", fail_after_publication)
    with pytest.raises(PublicationUnconfirmed):
        files.publish_receipt(receipt, b"published bytes")
    assert files.read_receipt(receipt) == b"published bytes"
    assert tuple(receipt.parent.iterdir()) == (receipt,)
