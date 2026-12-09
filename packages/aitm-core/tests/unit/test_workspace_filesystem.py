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


@pytest.mark.parametrize("existing", [True, False])
def test_materialize_preserves_existing_bytes_if_pinned_publish_races(
    existing, monkeypatch
):
    from contextlib import nullcontext
    from unittest.mock import Mock

    fs = PosixWorkspaceFilesystem()
    root = Path("/fake")
    monkeypatch.setattr(fs, "read", lambda *_: b"target" if existing else b"other")
    monkeypatch.setattr(
        fs, "_parent", lambda *_args, **_kwargs: nullcontext((3, "item"))
    )
    monkeypatch.setattr(fs, "_staged", lambda *_: nullcontext("staged"))
    compare = Mock()
    monkeypatch.setattr(fs, "_verify_parent", compare)
    link = Mock(side_effect=FileExistsError)
    monkeypatch.setattr(workspace_filesystem, "os", SimpleNamespace(link=link))
    if existing:
        fs.materialize(root, "item", b"target")
        compare.assert_not_called()
        link.assert_not_called()
    else:
        with pytest.raises(BindingConflict, match="Existing workspace bytes differ"):
            fs.materialize(root, "item", b"target")
        compare.assert_called_once_with(root, "item", 3)
        link.assert_called_once_with(
            "staged", "item", src_dir_fd=3, dst_dir_fd=3, follow_symlinks=False
        )


@pytest.mark.parametrize("present", [False, True])
def test_has_entry_observes_literal_leaf_without_following_it(present, monkeypatch):
    from contextlib import nullcontext
    from unittest.mock import Mock

    fs = PosixWorkspaceFilesystem()
    monkeypatch.setattr(fs, "_parent", lambda *_: nullcontext((3, "leaf")))
    stat = Mock(side_effect=None if present else FileNotFoundError)
    monkeypatch.setattr(workspace_filesystem, "os", SimpleNamespace(stat=stat))
    assert fs.has_entry(Path("/root"), "leaf") is present
    stat.assert_called_once_with("leaf", dir_fd=3, follow_symlinks=False)


@pytest.mark.parametrize(
    ("completed", "message"),
    [("a/b", "completion filename"), ("pending", "distinct pending")],
)
def test_claim_completion_refuses_unsafe_or_colliding_name(
    completed, message, monkeypatch
):
    from contextlib import nullcontext
    from unittest.mock import Mock

    fs = PosixWorkspaceFilesystem()
    monkeypatch.setattr(fs, "_parent", lambda *_: nullcontext((3, "pending")))
    claim = Mock()
    monkeypatch.setattr(fs, "_check_claim", claim)
    with pytest.raises(ValueError, match=message):
        fs.finish_claim(Path("/fake"), "pending", completed, b"claim")
    claim.assert_not_called()


def test_claim_retry_confirms_preexisting_completion_before_unlinking_pending(
    monkeypatch,
):
    from contextlib import nullcontext
    from unittest.mock import Mock, call

    fs = PosixWorkspaceFilesystem()
    root = Path("/fake")
    monkeypatch.setattr(fs, "_parent", lambda *_: nullcontext((3, "pending")))
    monkeypatch.setattr(fs, "_staged", lambda *_: nullcontext("staged"))
    order = Mock()
    order.link.side_effect = FileExistsError
    monkeypatch.setattr(fs, "_verify_parent", order.verify_parent)
    monkeypatch.setattr(fs, "_check_claim", order.check_claim)
    monkeypatch.setattr(workspace_filesystem, "os", order)
    fs.finish_claim(root, "pending", "finished", b"claim")
    assert order.mock_calls == [
        call.check_claim(3, "pending", b"claim"),
        call.verify_parent(root, "pending", 3),
        call.link(
            "staged", "finished", src_dir_fd=3, dst_dir_fd=3, follow_symlinks=False
        ),
        call.check_claim(3, "finished", b"claim"),
        call.fsync(3),
        call.check_claim(3, "pending", b"claim"),
        call.verify_parent(root, "pending", 3),
        call.unlink("pending", dir_fd=3),
        call.fsync(3),
    ]


@pytest.mark.parametrize("unreadable", [False, True])
def test_existing_claim_evidence_rejects_changed_or_unreadable_bytes(
    unreadable, monkeypatch
):
    from unittest.mock import Mock

    fs = PosixWorkspaceFilesystem()
    observed = (
        Mock(side_effect=workspace_filesystem.ChangedFile("pending"))
        if unreadable
        else Mock(return_value=SimpleNamespace(data=b"new"))
    )
    monkeypatch.setattr(fs, "_read_at", observed)
    with pytest.raises(BindingConflict, match="Existing claim bytes differ"):
        fs._check_claim(3, "pending", b"original")
    observed.assert_called_once_with(3, "pending", stable=True)


@pytest.mark.parametrize("reason", ["unstable bytes", "changed bytes"])
def test_replace_refuses_to_write_when_observed_bytes_are_no_longer_current(
    reason, monkeypatch
):
    from unittest.mock import Mock

    fs = PosixWorkspaceFilesystem()
    read = (
        Mock(side_effect=workspace_filesystem.ChangedFile("leaf"))
        if reason == "unstable bytes"
        else Mock(return_value=SimpleNamespace(data=b"new"))
    )
    monkeypatch.setattr(fs, "_read_at", read)
    replace = Mock()
    monkeypatch.setattr(workspace_filesystem, "os", SimpleNamespace(replace=replace))
    with pytest.raises(BindingConflict, match="Existing workspace bytes differ"):
        fs._replace(Path("/fake"), 3, "staged", "leaf", "leaf", b"old")
    replace.assert_not_called()


@pytest.mark.parametrize("unreadable", [False, True])
def test_parent_validation_rejects_unreadable_or_moved_parent(unreadable, monkeypatch):
    from contextlib import nullcontext
    from unittest.mock import Mock

    fs = PosixWorkspaceFilesystem()
    root = Path("/fake")
    monkeypatch.setattr(fs, "_parent", lambda *_: nullcontext((4, "leaf")))
    fstat = (
        Mock(side_effect=OSError("moved"))
        if unreadable
        else Mock(side_effect=lambda fd: fd)
    )
    monkeypatch.setattr(
        workspace_filesystem,
        "os",
        SimpleNamespace(
            fstat=fstat, path=SimpleNamespace(samestat=lambda a, b: a == b)
        ),
    )
    with pytest.raises(BindingConflict, match="Workspace parent changed"):
        fs._verify_parent(root, "leaf", 3)


@pytest.mark.parametrize("preimage_changed", [False, True])
def test_confirmed_loser_discard_checks_exact_preimage_without_publishing(
    preimage_changed, monkeypatch
):
    from contextlib import nullcontext
    from unittest.mock import Mock, call

    fs = PosixWorkspaceFilesystem()
    root = Path("/fake")
    monkeypatch.setattr(fs, "_parent", lambda *_: nullcontext((3, "pending")))
    order = Mock()
    monkeypatch.setattr(fs, "_check_claim", order.check_claim)
    monkeypatch.setattr(fs, "_verify_parent", order.verify_parent)
    monkeypatch.setattr(workspace_filesystem, "os", order)
    if preimage_changed:
        order.check_claim.side_effect = BindingConflict("changed stage")
        with pytest.raises(BindingConflict, match="changed stage"):
            fs.discard_claim(root, "pending", b"exact")
        assert order.mock_calls == [call.check_claim(3, "pending", b"exact")]
    else:
        fs.discard_claim(root, "pending", b"exact")
        assert order.mock_calls == [
            call.check_claim(3, "pending", b"exact"),
            call.verify_parent(root, "pending", 3),
            call.unlink("pending", dir_fd=3),
            call.fsync(3),
        ]
