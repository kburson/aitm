"""Exercise the native filesystem adapter with real directory entries."""

import os
import sys

import pytest

from aitm_core.store.workspace_filesystem import (
    BindingConflict,
    PosixWorkspaceFilesystem,
)


@pytest.mark.skipif(
    sys.platform not in {"darwin", "linux"}, reason="POSIX workspace IO"
)
def test_confined_reads_and_publication(tmp_path, monkeypatch):
    filesystem = PosixWorkspaceFilesystem()
    root = tmp_path / "workspace"
    root.mkdir()
    payload = b"bytes\x00\xff\r\n"
    path = "authored/item"
    filesystem.materialize(root, path, payload)
    assert filesystem.read(root, path) == payload
    assert filesystem.read(root, "authored/missing") is None

    outside = tmp_path / "outside"
    outside.mkdir()
    target = outside / "item"
    target.write_bytes(b"outside")
    (root / "final").symlink_to(target)
    (root / "parent").symlink_to(outside, target_is_directory=True)
    for unsafe in ("final", "parent/item"):
        with pytest.raises(BindingConflict):
            filesystem.read(root, unsafe)
        with pytest.raises(BindingConflict):
            filesystem.materialize(root, unsafe, payload, observed=b"outside")
    assert target.read_bytes() == b"outside"
    assert filesystem.list_files(root, "authored") == (path,)
    with pytest.raises(BindingConflict):
        filesystem.list_files(root, "parent")

    winner = root / "authored" / "winner"
    fsync = os.fsync

    def concurrent_create(descriptor):
        fsync(descriptor)
        with winner.open("xb") as stream:
            stream.write(b"winner")

    with monkeypatch.context() as context:
        context.setattr(os, "fsync", concurrent_create)
        with pytest.raises(BindingConflict, match="bytes differ"):
            filesystem.materialize(root, "authored/winner", payload)
    assert winner.read_bytes() == b"winner"

    def concurrent_update(descriptor):
        fsync(descriptor)
        winner.write_bytes(b"new winner")

    with monkeypatch.context() as context:
        context.setattr(os, "fsync", concurrent_update)
        with pytest.raises(BindingConflict, match="bytes differ"):
            filesystem.materialize(root, "authored/winner", payload, observed=b"winner")
    assert winner.read_bytes() == b"new winner"
    filesystem.materialize(root, "authored/winner", payload, observed=b"new winner")
    assert winner.read_bytes() == payload
    assert not tuple((root / "authored").glob(".aitm-bind-*"))

    def switch_parent(descriptor):
        fsync(descriptor)
        (root / "authored").rename(root / "moved")
        (root / "authored").symlink_to(outside, target_is_directory=True)

    with monkeypatch.context() as context:
        context.setattr(os, "fsync", switch_parent)
        with pytest.raises(BindingConflict, match="parent changed"):
            filesystem.materialize(root, path, b"new bytes", observed=payload)
    assert target.read_bytes() == b"outside"
    assert (root / "moved" / "item").read_bytes() == payload
    assert not tuple((root / "moved").glob(".aitm-bind-*"))
