"""Sync policy against selected filesystem and publication ports."""

from contextlib import nullcontext
from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.binding import StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.services import ServicePorts
from aitm_core.store import sync
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.objects import GitCommandError
from aitm_core.store.publication import PublicationResult, PublicationStatus
from aitm_core.store.workspace import BindingConflict, Workspace

OLD = b'{"operation": "saved", "recovery": "refs/aitm/recovery/old"}\n'
NEW = b'{"operation": "saved", "recovery": "refs/aitm/recovery/new"}\n'
DRAFT = ".aitm/stories/000/16/draft.md"


class Receipts:
    def __init__(self):
        self.content = {}
        self.events = []

    def read(self, path):
        self.events.append(("read", path))
        try:
            return self.content[path]
        except KeyError:
            raise FileNotFoundError(path) from None

    def replace(self, path, content):
        self.events.append(("replace", path))
        self.content[path] = content

    def create_directory(self, path):
        self.events.append(("directory", path))

    def remove(self, path, *, missing_ok=False):
        self.events.append(("remove", path, missing_ok))
        if not missing_ok and path not in self.content:
            raise FileNotFoundError(path)
        self.content.pop(path, None)


@pytest.fixture
def selected_workspace(tmp_path):
    receipts = Receipts()
    repository = SimpleNamespace(common_directory=Mock(return_value=tmp_path))
    installation = SimpleNamespace(repository=repository)
    working = SimpleNamespace(materialize=Mock())
    workspace = Workspace(installation, filesystem=working, sync_receipts=receipts)
    binding = SimpleNamespace(identity="binding", generation=2, paths=())
    return workspace, binding, receipts


def test_conflict_receipt_keeps_exact_bytes_and_commits_after_bodies(
    selected_workspace,
):
    workspace, binding, receipts = selected_workspace
    local = b"local\x00\r\n"
    relative = "notes/idea.md"

    def body(root, path, content):
        assert path == f"local/{relative}" and content == local
        assert receipts.events == [("directory", root)]

    workspace.filesystem.materialize.side_effect = body
    root = sync._recovery(workspace, binding, {relative: (local, None)}, "saved")
    assert root == workspace.state / "sync-recovery" / "binding" / "saved"
    assert receipts.events == [("directory", root), ("replace", root / "receipt.json")]
    content = sha256(local).hexdigest().encode()
    assert receipts.content[root / "receipt.json"] == (
        b'{"binding": "binding", "generation": 2, "paths": {"notes/idea.md": '
        b'{"local": "' + content + b'", "shared": null}}}\n'
    )


@pytest.fixture
def publication(monkeypatch):
    publisher = Mock()
    monkeypatch.setattr(sync, "Publisher", Mock(return_value=publisher))
    publisher.request.return_value = SimpleNamespace(
        owner=SimpleNamespace(binding="binding", generation=2),
        change=SimpleNamespace(writes=(SimpleNamespace(path="notes/idea.md"),)),
    )
    return publisher


def test_retry_updates_only_changed_legacy_receipt(selected_workspace, publication):
    workspace, binding, receipts = selected_workspace
    pending = sync._receipt(workspace, binding)
    assert sync._retry_pending(workspace, binding, ServicePorts()) is None
    publication.request.assert_not_called()
    receipts.content[pending] = OLD

    publication.publish.return_value = PublicationResult(
        "saved", PublicationStatus.PENDING, recovery_ref="refs/aitm/recovery/old"
    )
    result = sync._retry_pending(workspace, binding, ServicePorts())
    assert result.command.publication == PublicationOutcome.PENDING
    assert result.command.local == LocalOutcome.CONFLICT
    assert receipts.content[pending] == OLD
    assert all(event[0] == "read" for event in receipts.events)

    publication.publish.return_value = PublicationResult(
        "saved",
        PublicationStatus.PENDING,
        recovery_ref="refs/aitm/recovery/new",
        local_completed=True,
    )
    result = sync._retry_pending(workspace, binding, ServicePorts())
    assert result.command.publication == PublicationOutcome.PENDING
    assert result.command.local == LocalOutcome.COMPLETED
    assert result.command.recovery == "refs/aitm/recovery/new"
    assert receipts.content[pending] == NEW

    publication.request.return_value.owner.generation = 1
    publication.publish.reset_mock()
    with pytest.raises(BindingConflict, match="stale binding"):
        sync._retry_pending(workspace, binding, ServicePorts())
    publication.publish.assert_not_called()
    assert receipts.content[pending] == NEW


def test_retry_keeps_receipt_until_the_verified_binding_pin_succeeds(
    selected_workspace, publication, monkeypatch
):
    workspace, binding, receipts = selected_workspace
    pending = sync._receipt(workspace, binding)
    receipts.content[pending] = OLD
    publication.publish.return_value = PublicationResult(
        "saved", PublicationStatus.PUBLISHED
    )

    updated = object()

    def pin(owner, current, paths):
        assert owner is workspace and current is binding
        assert tuple(paths) == ("notes/idea.md",)
        assert receipts.content[pending] == OLD
        if pin_spy.call_count == 1:
            raise OSError("binding pin interrupted")
        return updated

    pin_spy = Mock(side_effect=pin)
    monkeypatch.setattr(sync, "_pin", pin_spy)
    with pytest.raises(OSError, match="binding pin interrupted"):
        sync._retry_pending(workspace, binding, ServicePorts())
    assert receipts.content[pending] == OLD
    result = sync._retry_pending(workspace, binding, ServicePorts())
    assert result.binding is updated and result.changed == ("notes/idea.md",)
    assert result.command.publication == PublicationOutcome.VERIFIED
    assert not receipts.content
    assert receipts.events[-1] == ("remove", pending, False)


@pytest.fixture
def reconciliation(selected_workspace, publication, monkeypatch):
    workspace, binding, receipts = selected_workspace
    binding.scope = StoryRef(story=16)
    binding.purpose = BindingPurpose.IMPLEMENTATION
    binding.paths = (SimpleNamespace(path=DRAFT),)
    binding.worktree = str(workspace.state)
    original = publication.request.return_value
    original.intent = SimpleNamespace(kind="workspace-sync")
    original.change.writes[0].path = DRAFT
    publication._recovery_ref.return_value = "refs/aitm/recovery/old"
    publication.record.return_value = object()

    kept = SimpleNamespace(revision="retained", tree="kept-tree")
    shared = SimpleNamespace(revision="shared", tree="shared-tree")
    workspace.repo._git = Mock(
        side_effect=AssertionError("recovery bypassed Git owner")
    )
    workspace.repo.read_exact_ref = Mock(return_value=kept.revision)
    workspace.repo.read_tree = {
        kept.revision: kept,
        shared.revision: shared,
    }.__getitem__
    workspace.repo.read_blobs = lambda tree, paths: {
        path: tree.encode() for path in paths
    }

    monkeypatch.setattr(workspace, "lock", nullcontext)
    monkeypatch.setattr(sync, "_verify", lambda owner, current: current)
    authority = SimpleNamespace(
        outcome=LocalOutcome.COMPLETED,
        policy=SimpleNamespace(source=SimpleNamespace(digest="policy")),
        views=SimpleNamespace(
            shared=SimpleNamespace(
                status=ContinuityStatus.VERIFIED, valid_tip=shared.revision
            )
        ),
    )
    monkeypatch.setattr(sync, "preflight_policy", Mock(return_value=authority))
    monkeypatch.setattr(sync, "uuid4", lambda: SimpleNamespace(hex="next-operation"))
    return workspace, binding, receipts


def test_reconcile_preview_uses_legacy_receipt_before_export(reconciliation):
    workspace, binding, receipts = reconciliation
    pending = sync._receipt(workspace, binding)
    legacy = OLD.replace(b"/old", b"/alias")
    receipts.content[pending] = legacy
    preview = sync._reconcile_sync(
        workspace,
        binding,
        "saved",
        None,
        None,
        sync.PathSelection(),
        False,
        ports=ServicePorts(),
    )
    assert preview.command.local == LocalOutcome.CONFLICT
    assert workspace.repo.read_exact_ref.call_args_list == [
        call("refs/aitm/recovery/alias"),
        call("refs/aitm/recovery/old"),
    ]
    workspace.repo._git.assert_not_called()
    assert receipts.events[0] == ("read", pending)
    assert receipts.content[pending] == legacy
    exported = workspace.state / "sync-recovery" / "binding" / "next-operation"
    assert preview.command.recovery == str(exported)
    assert receipts.events[-1] == ("replace", exported / "receipt.json")


@pytest.mark.parametrize("retained", [None, "retained"], ids=["receipt", "explicit"])
def test_reconcile_ref_read_failure_keeps_receipt_and_stops_export(
    reconciliation, retained
):
    workspace, binding, receipts = reconciliation
    pending = sync._receipt(workspace, binding)
    receipts.content[pending] = OLD
    failure = GitCommandError("show-ref", b"missing retained ref")
    workspace.repo.read_exact_ref.side_effect = failure

    with pytest.raises(GitCommandError) as raised:
        sync._reconcile_sync(
            workspace,
            binding,
            "saved",
            retained,
            "shared",
            sync.PathSelection(),
            False,
            ports=ServicePorts(),
        )

    assert raised.value is failure
    assert receipts.content[pending] == OLD
    assert receipts.events == ([("read", pending)] if retained is None else [])
    workspace.repo.read_exact_ref.assert_called_once_with("refs/aitm/recovery/old")
    workspace.filesystem.materialize.assert_not_called()


@pytest.mark.parametrize(
    "status", [PublicationOutcome.PENDING, PublicationOutcome.VERIFIED]
)
def test_reconcile_resolution_preserves_or_retires_its_selected_receipt(
    reconciliation, monkeypatch, status
):
    workspace, binding, receipts = reconciliation
    pending = sync._receipt(workspace, binding)
    workspace.filesystem.read = Mock(return_value=b"resolved\n")
    replacement = object()
    monkeypatch.setattr(sync, "_operation", Mock(return_value=replacement))
    command = CommandResult(
        operation_id="next-operation",
        local=LocalOutcome.COMPLETED,
        publication=status,
        recovery="refs/aitm/recovery/new",
    )
    reconcile = Mock(return_value=SimpleNamespace(command=command))
    monkeypatch.setattr(sync, "reconcile", reconcile)
    updated = object()
    pin = Mock(return_value=updated)
    monkeypatch.setattr(sync, "_pin", pin)

    result = sync._reconcile_sync(
        workspace,
        binding,
        "saved",
        "retained",
        "shared",
        sync.PathSelection((DRAFT,)),
        True,
        ports=ServicePorts(),
    )

    assert result.command == command
    assert reconcile.call_args.args[:2] == (workspace.installation, "saved")
    assert reconcile.call_args.args[2].replacement is replacement
    if status == PublicationOutcome.PENDING:
        assert result.binding is binding
        assert receipts.content[pending] == (
            b'{"operation": "next-operation", "recovery": "refs/aitm/recovery/new"}\n'
        )
        assert receipts.events == [("replace", pending)]
        pin.assert_not_called()
    else:
        assert result.binding is updated and not receipts.content
        assert receipts.events == [("remove", pending, True)]
        pin.assert_called_once_with(workspace, binding, {DRAFT})
