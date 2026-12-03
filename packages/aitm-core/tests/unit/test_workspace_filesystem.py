"""Check fail-closed host selection without native filesystem access."""

from pathlib import Path
from types import SimpleNamespace

import pytest

from aitm_core.store import workspace_filesystem
from aitm_core.store.workspace_filesystem import (
    BindingConflict,
    PosixWorkspaceFilesystem,
)


def test_unqualified_host_has_no_path_fallback(monkeypatch):
    monkeypatch.setattr(workspace_filesystem, "sys", SimpleNamespace(platform="win32"))
    monkeypatch.setattr(workspace_filesystem, "os", SimpleNamespace())
    filesystem = PosixWorkspaceFilesystem()
    root = Path("workspace")
    with pytest.raises(BindingConflict, match="Cannot read"):
        filesystem.read(root, "authored/item")
    with pytest.raises(BindingConflict, match="Cannot read"):
        filesystem.materialize(root, "authored/item", b"new")
    with pytest.raises(BindingConflict, match="Cannot inspect"):
        filesystem.list_files(root, "authored")


def test_materialize_checks_parent_after_observing_replacement_bytes(monkeypatch):
    from contextlib import nullcontext
    from io import BytesIO

    class Output(BytesIO):
        def fileno(self):
            return 4

    order = []
    filesystem = PosixWorkspaceFilesystem()
    monkeypatch.setattr(filesystem, "_parent", lambda *a, **k: nullcontext((3, "item")))
    monkeypatch.setattr(filesystem, "read", lambda *_: b"expected")

    def observe(*args, stable):
        assert stable
        order.append("observe")
        return workspace_filesystem.FileContents(
            b"expected", workspace_filesystem.FileInfo(0o100644, 1)
        )

    monkeypatch.setattr(filesystem, "_read_at", observe)
    monkeypatch.setattr(filesystem, "_verify_parent", lambda *_: order.append("parent"))
    monkeypatch.setattr(
        workspace_filesystem,
        "os",
        SimpleNamespace(
            O_WRONLY=1,
            O_CREAT=2,
            O_EXCL=4,
            O_NOFOLLOW=8,
            open=lambda *a, **k: 4,
            fdopen=lambda *a: Output(),
            fsync=lambda *a: None,
            unlink=lambda *a, **k: None,
            replace=lambda *a, **k: order.append("replace"),
        ),
    )
    filesystem.materialize(
        Path("workspace"), "authored/item", b"next", observed=b"expected"
    )
    assert order == ["observe", "parent", "replace"]
