"""Prove setup's selected read and provision operations on disposable paths."""

import os
import stat
import sys

import pytest

from aitm_core.store.state_filesystem import STATE_FILESYSTEM

pytestmark = pytest.mark.skipif(sys.platform != "linux", reason="native Linux modes")


def test_setup_reads_exact_bytes_with_distinct_receipt_and_ignore_symlink_behavior(
    tmp_path,
):
    actual = tmp_path / "actual"
    actual.write_bytes(b"anchored\x00fixture\r\n")
    linked = tmp_path / "linked"
    linked.symlink_to(actual)
    missing = tmp_path / "missing"
    dangling = tmp_path / "dangling"
    dangling.symlink_to(missing)
    pipe = tmp_path / "pipe"
    os.mkfifo(pipe)

    assert STATE_FILESYSTEM.read(linked) == b"anchored\x00fixture\r\n"
    with pytest.raises(FileNotFoundError):
        STATE_FILESYSTEM.read(dangling)
    with pytest.raises(IsADirectoryError):
        STATE_FILESYSTEM.read(tmp_path)
    assert (
        STATE_FILESYSTEM.read_regular_nonsymlink(actual) == b"anchored\x00fixture\r\n"
    )
    for refused in (linked, dangling, missing, pipe, tmp_path):
        assert STATE_FILESYSTEM.read_regular_nonsymlink(refused) is None


def test_setup_provision_preserves_modes_on_retry_and_requires_existing_parent(
    tmp_path,
):
    state = tmp_path / "state"
    stage = state / "replacement"
    old_umask = os.umask(0o027)
    try:
        with pytest.raises(FileNotFoundError):
            STATE_FILESYSTEM.ensure_directory(stage)
        STATE_FILESYSTEM.ensure_directory(state, mode=0o700)
        assert stat.S_IMODE(state.stat().st_mode) == 0o700
        stage.write_bytes(b"obstruction")
        with pytest.raises(FileExistsError):
            STATE_FILESYSTEM.ensure_directory(stage)
        assert stage.read_bytes() == b"obstruction"
        stage.unlink()
        STATE_FILESYSTEM.ensure_directory(stage)
        assert stat.S_IMODE(stage.stat().st_mode) == 0o750
        stage.chmod(0o711)
        STATE_FILESYSTEM.ensure_directory(stage)
        assert stat.S_IMODE(stage.stat().st_mode) == 0o711
        linked = state / "linked"
        linked.symlink_to(stage, target_is_directory=True)
        STATE_FILESYSTEM.ensure_directory(linked)
        assert linked.is_symlink()
    finally:
        os.umask(old_umask)
