from pathlib import Path
from types import SimpleNamespace

import pytest

from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.binding import StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.services import ServicePorts
from aitm_core.store import sync
from tests.unit.test_sync_recovery import (
    OLD,
)
from tests.unit.test_sync_recovery import (
    publication as publication,
)
from tests.unit.test_sync_recovery import (
    reconciliation as reconciliation,
)
from tests.unit.test_sync_recovery import (
    selected_workspace as selected_workspace,
)


def test_registered_write_fence_preserves_ordinary_sync_without_reading_git():
    binding = SimpleNamespace(
        purpose=BindingPurpose.IMPLEMENTATION, scope=StoryRef(story=16)
    )
    assert (
        sync._registered_write_denial(None, binding, None, {"ordinary": b"new"}) is None
    )


def test_registered_write_fence_refuses_replacing_or_removing_exact_artifact(
    monkeypatch,
):
    path = ".aitm/stories/000/16/attachments/artifact.md"
    old = b"registered"
    snapshot = SimpleNamespace(tree="tree")
    binding = SimpleNamespace(
        purpose=BindingPurpose.DELIVERABLE, scope=StoryRef(story=16)
    )
    record = SimpleNamespace(
        attempt="active", path=path, raw_digest=sync.digest(old), deliverable_id="id"
    )
    state = SimpleNamespace(
        domains={
            "lifecycle": SimpleNamespace(kind="spike", deliverables={"id": record}),
            "evidence": SimpleNamespace(
                deliverable_registration_events={"id": ("event",)}
            ),
        }
    )
    repo = SimpleNamespace(
        ref="refs/heads/records",
        root=Path("/unused"),
        read_blobs=lambda _, names: {name: old for name in names},
        has_regular_blob=lambda *_: True,
    )
    workspace = SimpleNamespace(
        repo=repo,
        installation=SimpleNamespace(store=SimpleNamespace(store_uuid="anchor")),
    )
    monkeypatch.setattr(sync, "fold", lambda *_: state)
    monkeypatch.setattr(
        sync,
        "current_attempt",
        lambda _: SimpleNamespace(
            started=SimpleNamespace(attempt="active"),
            closed=False,
        ),
    )
    monkeypatch.setattr(sync, "qualify_deliverable_holder", lambda *_args, **_kw: True)
    assert (
        sync._registered_write_denial(workspace, binding, snapshot, {path: old}) is None
    )
    assert (
        sync._registered_write_denial(
            workspace, binding, snapshot, {"unrelated": b"ok"}
        )
        is None
    )
    for proposed in (b"replacement", None):
        assert sync._registered_write_denial(
            workspace, binding, snapshot, {path: proposed}
        ) == (
            LocalOutcome.REFUSED,
            "deliverable-registration-immutable",
        )


REGISTERED_ARTIFACT = ".aitm/stories/000/16/attachments/report.txt"


@pytest.fixture
def registered_recovery(reconciliation, publication, monkeypatch):
    from unittest.mock import Mock

    workspace, binding, receipts = reconciliation
    binding.purpose = BindingPurpose.DELIVERABLE
    binding.session = "author"
    binding.paths = (SimpleNamespace(path=REGISTERED_ARTIFACT),)
    retained = b"immutable research"
    event_path = sync.story_event_path(16)
    record = SimpleNamespace(
        attempt="active",
        path=REGISTERED_ARTIFACT,
        raw_digest=sync.digest(retained),
        deliverable_id="artifact",
    )
    state = SimpleNamespace(
        domains={
            "lifecycle": SimpleNamespace(
                kind="spike", deliverables={"artifact": record}
            ),
            "evidence": SimpleNamespace(
                deliverable_registration_events={"artifact": ("registration",)}
            ),
        }
    )
    workspace.installation.store = SimpleNamespace(store_uuid="anchor")
    sync.preflight_policy.return_value.policy.source.digest = "a" * 64
    workspace.repo.ref = "refs/heads/records"
    workspace.repo.tip = Mock(return_value=workspace.repo.read_tree("shared"))
    workspace.repo.has_regular_blob = lambda _, path: path == REGISTERED_ARTIFACT
    workspace.repo.read_blobs = lambda _, paths: {
        name: b"retained registration story log" if name == event_path else retained
        for name in paths
    }
    workspace.filesystem.read = Mock(return_value=b"changed research")
    monkeypatch.setattr(sync, "fold", lambda *_: state)
    monkeypatch.setattr(
        sync,
        "current_attempt",
        lambda _: SimpleNamespace(
            started=SimpleNamespace(attempt="active"),
            closed=False,
        ),
    )
    monkeypatch.setattr(
        sync, "qualify_deliverable_holder", lambda *_args, **_kwargs: True
    )
    original = publication.request.return_value
    original.change.writes[0].path = REGISTERED_ARTIFACT
    original.change.writes[0].content = b"changed research"
    receipts.content[sync._receipt(workspace, binding)] = OLD
    return workspace, binding, receipts


def test_pending_authored_publication_cannot_replace_current_registration(
    registered_recovery,
    publication,
):
    workspace, binding, receipts = registered_recovery
    before = workspace.repo.tip()
    publication.record.return_value = None
    authority = sync.preflight_policy(workspace.installation)
    result = sync._retry_pending(workspace, binding, ServicePorts(), authority)
    assert result.command.operation_id == "saved"
    assert result.command.local == LocalOutcome.REFUSED
    assert result.command.evidence == ("deliverable-registration-immutable",)
    publication.publish.assert_not_called()
    assert workspace.repo.tip() == before
    assert receipts.content[sync._receipt(workspace, binding)] == OLD


def test_explicit_authored_resolution_passes_registered_artifact_fence(
    registered_recovery,
    monkeypatch,
):
    workspace, binding, receipts = registered_recovery
    before = workspace.repo.tip()

    def reconcile(installation, original_id, resolution, *, ports, categories):
        assert installation is workspace.installation and original_id == "saved"
        assert resolution.expected_shared == before.revision
        submitted = resolution.replacement
        rejected = ports.write_authorization(submitted.owner, submitted.change)
        assert not rejected.allowed
        assert rejected.reason == "deliverable-registration-immutable"
        return SimpleNamespace(
            command=CommandResult(
                operation_id=submitted.operation_id,
                local=LocalOutcome.REFUSED,
                evidence=(rejected.reason,),
            )
        )

    monkeypatch.setattr(sync, "reconcile", reconcile)
    result = sync._reconcile_sync(
        workspace,
        binding,
        "saved",
        "retained",
        "shared",
        sync.PathSelection((REGISTERED_ARTIFACT,)),
        True,
        ports=ServicePorts(),
    )
    assert result.command.local == LocalOutcome.REFUSED
    assert result.command.evidence == ("deliverable-registration-immutable",)
    assert workspace.repo.tip() == before
    assert receipts.content[sync._receipt(workspace, binding)] == OLD
