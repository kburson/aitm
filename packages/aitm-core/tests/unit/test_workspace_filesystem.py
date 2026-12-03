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
