"""Exercise the native filesystem adapter with real directory entries."""

import os
import stat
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

    pending = "claims/scope/pending.json"
    completed = "claims/scope/completed.json"
    filesystem.stage_claim(root, pending, payload)
    assert filesystem.read(root, pending) == payload
    assert (root / pending).stat().st_mode & 0o777 == 0o600

    # A completion from another operation wins without removing the pending claim.
    filesystem.materialize(root, completed, b"other")
    with pytest.raises(BindingConflict, match="differ"):
        filesystem.finish_claim(root, pending, "completed.json", payload)
    assert (root / completed).read_bytes() == b"other"
    assert (root / pending).read_bytes() == payload
    (root / completed).unlink()

    with pytest.raises(BindingConflict, match="differ"):
        filesystem.finish_claim(root, pending, "completed.json", b"changed")
    assert filesystem.read(root, completed) is None

    # Replace the pending entry after observation at the publication boundary.
    replacement = root / "replacement"
    replacement.write_bytes(b"changed pending")
    link = os.link

    def switch_pending(source, target_name, **kwargs):
        if target_name == "completed.json":
            replacement.replace(root / pending)
        return link(source, target_name, **kwargs)

    with monkeypatch.context() as context:
        context.setattr(os, "link", switch_pending)
        with pytest.raises(BindingConflict, match="differ"):
            filesystem.finish_claim(root, pending, "completed.json", payload)
    assert (root / pending).read_bytes() == b"changed pending"
    assert (root / completed).read_bytes() == payload
    (root / pending).unlink()
    filesystem.stage_claim(root, pending, payload)
    filesystem.finish_claim(root, pending, "completed.json", payload)
    assert filesystem.read(root, pending) is None
    (root / completed).unlink()
    filesystem.stage_claim(root, pending, payload)

    # Interrupt cleanup after publishing the completed name, then retry.
    unlink = os.unlink

    def interrupted_unlink(name, **kwargs):
        if name == "pending.json":
            raise OSError("cleanup interrupted")
        unlink(name, **kwargs)

    with monkeypatch.context() as context:
        context.setattr(os, "unlink", interrupted_unlink)
        with pytest.raises(OSError, match="cleanup interrupted"):
            filesystem.finish_claim(root, pending, "completed.json", payload)
    assert (root / pending).read_bytes() == (root / completed).read_bytes() == payload
    filesystem.finish_claim(root, pending, "completed.json", payload)
    assert filesystem.read(root, pending) is None
    assert (root / completed).read_bytes() == payload

    filesystem.stage_claim(root, pending, payload)
    filesystem.finish_claim(root, pending, "fresh.json", payload)
    assert filesystem.read(root, pending) is None
    assert filesystem.read(root, "claims/scope/fresh.json") == payload

    (root / "binding.json").write_bytes(payload)
    assert filesystem.list_binding_records(root) == ("binding.json",)

    binding_state = root / "binding-state"
    observed_syncs = []

    def sync_binding(descriptor):
        observed_syncs.append(stat.S_IFMT(os.fstat(descriptor).st_mode))
        fsync(descriptor)

    with monkeypatch.context() as context:
        context.setattr(os, "fsync", sync_binding)
        filesystem.replace_binding(binding_state, "binding.json", payload)
        filesystem.replace_binding(binding_state, "binding.json", b"successor\n")
    assert observed_syncs == [stat.S_IFREG, stat.S_IFDIR] * 2
    assert filesystem.list_binding_records(binding_state) == ("binding.json",)
    assert filesystem.read_stable(binding_state, "binding.json") == (
        b"successor\n",
        False,
    )
    assert (binding_state / "binding.json").stat().st_mode & 0o777 == 0o600
    alias = root / "binding-alias"
    alias.symlink_to(binding_state, target_is_directory=True)
    with pytest.raises(OSError):
        filesystem.replace_binding(alias, "binding.json", b"unexpected")
    assert filesystem.read(binding_state, "binding.json") == b"successor\n"
