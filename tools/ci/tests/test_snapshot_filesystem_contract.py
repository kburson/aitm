"""Real filesystem witnesses with in-memory snapshot and authority inputs."""

import os
from pathlib import Path
from types import SimpleNamespace

import pytest
from file_check_filesystem import FileCheckFilesystem
from tia.filesystem import Refusal, SnapshotFilesystem, SnapshotUncertain

from tools.story_dashboard.filesystem import DashboardFilesystem


def test_tia_snapshot_preserves_exact_bytes_and_refuses_root_replacement(tmp_path):
    body = b"raw\0\xff\n"
    blobs = {b"directory/tool": body, b"links/tool": b"../directory/tool"}
    source = SimpleNamespace(
        entries=[
            SimpleNamespace(path=b"directory/tool", mode="100755"),
            SimpleNamespace(path=b"links/tool", mode="120000"),
        ],
        read_content=blobs.__getitem__,
    )
    target = tmp_path / "target"
    adapter = SnapshotFilesystem()
    copy = adapter.freeze(source, target)
    assert adapter.read_verified(copy, ("directory/tool",)) == {"directory/tool": body}
    with pytest.raises(Refusal, match="regular"):
        adapter.read_verified(copy, ("links/tool",))
    with pytest.raises(Refusal, match="regular"):
        adapter.read_verified(copy, ("directory/absent",))
    with adapter.checked_tree(target) as tree:
        assert (
            tree.read(b"directory/tool").data,
            tree.read(b"directory/tool").mode,
        ) == (body, "100755")
        assert tree.read(b"links/tool").data == b"../directory/tool"
    assert (target / "links/tool").read_bytes() == body
    materialized = target / "directory/tool"
    materialized.write_bytes(b"changed")
    with pytest.raises(Refusal, match="changed"):
        adapter.read_verified(copy, ("directory/tool",))
    with pytest.raises(Refusal, match="changed"):
        copy.verify()
    materialized.write_bytes(body)
    materialized.chmod(0o644)
    with pytest.raises(Refusal, match="changed"):
        adapter.read_verified(copy, ("directory/tool",))
    materialized.unlink()
    (target / "substitute").write_bytes(body)
    materialized.symlink_to("../substitute")
    with pytest.raises(Refusal, match="changed"):
        adapter.read_verified(copy, ("directory/tool",))
    materialized.unlink()
    (target / "substitute").unlink()
    materialized.write_bytes(body)
    materialized.chmod(0o755)
    (target / "extra").touch()
    with pytest.raises(Refusal, match="changed"):
        copy.verify()
    (target / "extra").unlink()
    target.rename(tmp_path / "retired")
    adapter.freeze(source, target)
    with pytest.raises(Refusal, match="root changed"):
        adapter.read_verified(copy, ("directory/tool",))
    with pytest.raises(Refusal, match="changed"):
        copy.verify()
    with adapter.checked_tree(target) as tree:
        target.rename(tmp_path / "retired-again")
        adapter.freeze(source, target)
        with pytest.raises(SnapshotUncertain, match="observation_drift"):
            tree.check_root()
    blobs[b"links/tool"] = b"../../outside"
    with pytest.raises(Refusal, match="escapes"):
        adapter.freeze(source, tmp_path / "partial")
    assert not (tmp_path / "partial").exists()


def test_dashboard_stages_exact_files_and_refuses_alias_and_partial_output(tmp_path):
    out = tmp_path / "output"
    adapter = DashboardFilesystem()
    adapter.publish(
        out, {"snapshot.json": b"body", "validation.json": b"proof"}, Path.resolve
    )
    assert (out / "snapshot.json").read_bytes() == b"body"
    assert (out / "validation.json").read_bytes() == b"proof"

    source = out / "snapshot.json"
    same_file = out / "same-file.html"
    same_file.hardlink_to(source)
    with pytest.raises(ValueError, match="cannot replace"):
        adapter.render_paths(source, same_file, Path.resolve)
    same_file.unlink()
    same_file.symlink_to(source)
    with pytest.raises(ValueError, match="regular"):
        adapter.render_paths(source, same_file, Path.resolve)
    same_file.unlink()

    original_stage = adapter._stage

    def fail_second(fd, data):
        if data == b"new proof":
            raise OSError("staging failed")
        return original_stage(fd, data)

    adapter._stage = fail_second
    with pytest.raises(OSError, match="staging failed"):
        adapter.publish(
            out,
            {"snapshot.json": b"new", "validation.json": b"new proof"},
            Path.resolve,
        )
    assert (out / "snapshot.json").read_bytes() == b"body"
    assert (out / "validation.json").read_bytes() == b"proof"
    assert len(list(out.iterdir())) == 2

    other = tmp_path / "other"
    other.write_bytes(b"keep")
    validation = out / "validation.json"
    validation.unlink()
    validation.symlink_to(other)
    with pytest.raises(ValueError, match="regular"):
        adapter.publish(
            out, {"snapshot.json": b"new", "validation.json": b"proof"}, Path.resolve
        )
    assert (out / "snapshot.json").read_bytes() == b"body"
    assert other.read_bytes() == b"keep"


def test_dashboard_refuses_directory_replaced_after_staging(tmp_path):
    out = tmp_path / "output"
    moved = tmp_path / "moved"
    adapter = DashboardFilesystem()
    original_stage = adapter._stage

    def replace_after_stage(fd, data):
        name = original_stage(fd, data)
        out.rename(moved)
        out.mkdir()
        return name

    adapter._stage = replace_after_stage
    with pytest.raises(ValueError, match="directory changed"):
        adapter.publish(out, {"snapshot.json": b"new"}, Path.resolve)
    assert list(moved.iterdir()) == list(out.iterdir()) == []


def test_dashboard_keeps_rename_bound_to_pinned_directory(tmp_path, monkeypatch):
    adapter = DashboardFilesystem()
    out = tmp_path / "output"
    moved = tmp_path / "moved"
    adapter.publish(out, {"snapshot.json": b"prior"}, Path.resolve)
    replace = os.replace
    moved_after_replace = False

    def move_after_rename(source, target, **kwargs):
        nonlocal moved_after_replace
        replace(source, target, **kwargs)
        if not moved_after_replace:
            moved_after_replace = True
            out.rename(moved)
            out.mkdir()
            (out / "snapshot.json").write_bytes(b"replacement")

    monkeypatch.setattr(os, "replace", move_after_rename)
    with pytest.raises(ValueError, match="directory changed"):
        adapter.publish(out, {"snapshot.json": b"new"}, Path.resolve)
    assert {item.name: item.read_bytes() for item in moved.iterdir()} == {
        "snapshot.json": b"prior"
    }
    assert {item.name: item.read_bytes() for item in out.iterdir()} == {
        "snapshot.json": b"replacement"
    }


def test_dashboard_restores_previous_set_if_second_rename_fails(tmp_path, monkeypatch):
    adapter = DashboardFilesystem()
    out = tmp_path / "output"
    original = {"snapshot.json": b"old body", "validation.json": b"old proof"}
    adapter.publish(out, original, Path.resolve)
    replace = os.replace

    def refuse_validation(source, target, **kwargs):
        if target == "validation.json":
            raise OSError("replacement failed")
        return replace(source, target, **kwargs)

    monkeypatch.setattr(os, "replace", refuse_validation)
    with pytest.raises(OSError, match="replacement failed"):
        adapter.publish(
            out, {"snapshot.json": b"new", "validation.json": b"proof"}, Path.resolve
        )
    assert {item.name: item.read_bytes() for item in out.iterdir()} == original


def test_file_check_sandbox_copies_only_regular_confined_sources(tmp_path):
    root = tmp_path / "source"
    root.mkdir()
    (root / "doc.md").write_bytes(b"exact\r\n")
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "doc.md").write_bytes(b"outside")
    (root / "alias").symlink_to(outside)
    fs = FileCheckFilesystem()
    with fs.markdown_workspace(root, [Path("doc.md")]) as workspace:
        assert (workspace / "doc.md").read_bytes() == b"exact\r\n"
        assert workspace != root
    assert not workspace.exists()
    with pytest.raises(OSError):
        with fs.markdown_workspace(root, [Path("alias/doc.md")]):
            pytest.fail("sandbox published a file through an aliased directory")
    with pytest.raises(OSError):
        fs.read_regular(root, Path("../outside/doc.md"))
