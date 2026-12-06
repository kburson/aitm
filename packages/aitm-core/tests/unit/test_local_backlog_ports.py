"""Verify local graduation resume and projection through injected service ports."""

from contextlib import nullcontext
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.graduation import ordinary_finalization
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.config import BacklogIssuer
from aitm_core.models.events import EventActor
from aitm_core.models.identity import (
    FrozenFinalization,
    PlanEntrySource,
    SourceDescription,
)
from aitm_core.models.operations import OperationOwner, story_event_path
from aitm_core.providers import local
from aitm_core.providers.backlog import (
    ActionKey,
    ActionResult,
    GraduationIntent,
    IssueRef,
    PublishedStory,
)
from aitm_core.store.backend import Snapshot

POLICY = "a" * 64
SNAPSHOT = Snapshot("planning", "b" * 40, "c" * 40)
ISSUER = BacklogIssuer(
    backlog="local", backlog_repository="repo/project", numbering_namespace="local"
)
OTHER = ISSUER.model_copy(update={"numbering_namespace": "foreign"})
SOURCE = PlanEntrySource(
    parent=31,
    entry_key="worker",
    design_digest=POLICY,
    plan_digest=POLICY,
    entry_digest=POLICY,
    descriptor=SourceDescription(title="Worker", scope="Worker scope"),
)
INTENT = GraduationIntent(
    operation_id="graduate-1", issuer=ISSUER, shared=False, source=SOURCE
)
ISSUE = IssueRef(issuer=ISSUER, number=32)
KEY = ActionKey(operation_id=INTENT.operation_id, action_id="project-backlog")
PUBLICATION = PublishedStory(issue=ISSUE, planning_commit=SNAPSHOT.revision)


@pytest.fixture
def backdrop(monkeypatch):
    repo = Mock(oid_length=40)
    repo.resolve_retained_ref.return_value = None
    repo._run.return_value = SimpleNamespace(returncode=0)
    repo.tip.return_value = SNAPSHOT
    repo.record_origin.return_value = SNAPSHOT
    repo.read_blobs.side_effect = lambda _tree, paths: dict.fromkeys(paths)
    service = Mock()
    service.owner = OperationOwner(actor=EventActor(kind="agent"))
    service.installation = SimpleNamespace(
        repository=repo,
        issuer=ISSUER,
        store=SimpleNamespace(store_uuid="local", planning_remote=None),
    )
    service.snapshot.return_value = SNAPSHOT
    service.policy.return_value = SimpleNamespace(
        policy=SimpleNamespace(source=SimpleNamespace(digest=POLICY))
    )
    service.commit.return_value = SimpleNamespace(
        command=CommandResult(
            operation_id="commit",
            local=LocalOutcome.COMPLETED,
            publication=PublicationOutcome.NOT_APPLICABLE,
        ),
        snapshot=SNAPSHOT,
    )
    completed = Mock(return_value=None)
    monkeypatch.setattr(local, "completed_record", completed)
    workspace = Mock()
    workspace.lock.side_effect = nullcontext
    monkeypatch.setattr(local, "Workspace", Mock(return_value=workspace))
    monkeypatch.setattr(local, "_entries", Mock(return_value=[]))
    monkeypatch.setattr(local, "_check_finalization", Mock())
    provider = local.LocalBacklog(service)
    return SimpleNamespace(
        provider=provider,
        service=service,
        repo=repo,
        complete=completed,
        workspace=workspace,
    )


@pytest.mark.parametrize(
    ("mode", "message"),
    [
        ("wrong-authority", "no matching prepared local authority"),
        ("retained-conflict", "already bound to another intent"),
        ("permanent-conflict", "another frozen intent"),
        ("external-reservation", "external identity reservation"),
        ("missing-receipt", "lacks its durable semantic receipt"),
        ("lock-conflict", "workspace lock raced"),
    ],
)
def test_local_graduation_refuses_conflicting_authority(backdrop, mode, message):
    intent, provider = INTENT, backdrop.provider
    if mode == "wrong-authority":
        intent = intent.model_copy(update={"issuer": OTHER})
    elif mode == "retained-conflict":
        backdrop.repo.resolve_retained_ref.return_value = "d" * 40
        backdrop.repo.read_blob_object.return_value = INTENT.model_copy(
            update={"kind": "defect"}
        ).model_dump_json()
    elif mode == "permanent-conflict":
        backdrop.complete.return_value = SimpleNamespace(
            intent=INTENT.model_copy(update={"kind": "defect"})
        )
    elif mode == "external-reservation":
        backdrop.repo.read_blobs.side_effect = lambda _tree, paths: dict.fromkeys(
            paths, b"reserved"
        )
    elif mode == "lock-conflict":
        backdrop.workspace.lock.side_effect = local.BindingConflict(
            "workspace lock raced"
        )

    with pytest.raises(local.GraduationConflict, match=message):
        provider.graduate_local(intent, ordinary_finalization())

    if mode == "missing-receipt":
        backdrop.service.commit.assert_called_once()
    else:
        backdrop.service.commit.assert_not_called()


@pytest.mark.parametrize(
    "mode", ["changed-tip", "late-match", "late-conflict", "shared-stage"]
)
def test_local_graduation_retains_pending_or_proves_exact_late_finalization(
    backdrop, monkeypatch, mode
):
    provider, service = backdrop.provider, backdrop.service
    intent = INTENT
    if mode == "changed-tip":
        backdrop.repo.tip.return_value = Snapshot("planning", "f" * 40, "c" * 40)
    else:
        record_intent = (
            INTENT.model_copy(update={"kind": "defect"})
            if mode == "late-conflict"
            else INTENT
        )
        backdrop.complete.side_effect = [
            None,
            None,
            None,
            SimpleNamespace(intent=record_intent, issue=ISSUE),
        ]
        service.commit.return_value.command = CommandResult(
            operation_id="pending",
            local=LocalOutcome.UNAVAILABLE,
        )
    if mode == "shared-stage":
        intent = INTENT.model_copy(update={"shared": True})
        service.installation.store.planning_remote = "origin"
        backdrop.complete.side_effect = [None, None, None, None]
        monkeypatch.setattr(
            local,
            "stage_shared_graduation",
            Mock(return_value=service.commit.return_value),
        )

    result = provider.graduate_local(intent, ordinary_finalization())

    if mode == "late-match":
        assert result.command.local is LocalOutcome.COMPLETED and result.issue == ISSUE
    else:
        assert result.command.local is LocalOutcome.UNAVAILABLE and result.issue is None
    if mode == "changed-tip":
        assert "different pending operation" in result.command.evidence[0]
        service.commit.assert_not_called()
    elif mode == "shared-stage":
        assert result.command.publication is PublicationOutcome.PENDING
        assert local.stage_shared_graduation.call_count == 3
        service.commit.assert_not_called()
    elif mode == "late-conflict":
        assert "another frozen intent" in result.command.evidence[0]


@pytest.mark.parametrize("retained", [False, True])
def test_resume_maps_unavailable_policy_only_when_it_has_a_retained_intent(
    backdrop, retained
):
    service = backdrop.service
    service.policy.side_effect = local.GraduationConflict("policy cannot be verified")
    if retained:
        backdrop.repo.resolve_retained_ref.return_value = "d" * 40
        backdrop.repo.read_blob_object.return_value = INTENT.model_dump_json()
        result = backdrop.provider.resume(INTENT.operation_id)
        assert result.command.local is LocalOutcome.UNAVAILABLE
        assert result.command.evidence == ("policy cannot be verified",)
    else:
        with pytest.raises(local.GraduationConflict, match="policy cannot be verified"):
            backdrop.provider.resume(INTENT.operation_id)


def test_resume_replays_retained_exact_finalization_or_returns_none(
    backdrop, monkeypatch
):
    recipe = FrozenFinalization.from_intent(ordinary_finalization())
    intent = INTENT.model_copy(update={"finalization": recipe})
    graduate = Mock()
    monkeypatch.setattr(local.LocalBacklog, "graduate", graduate)
    assert backdrop.provider.resume("missing", source_handle=True) is None
    backdrop.repo.resolve_retained_ref.return_value = "d" * 40
    backdrop.repo.read_blob_object.return_value = intent.model_dump_json()
    assert backdrop.provider.resume(INTENT.operation_id) is graduate.return_value
    graduate.assert_called_once_with(intent, recipe.to_intent())


@pytest.mark.parametrize(
    "mode",
    [
        "unsupported",
        "stale",
        "future-record",
        "unmatched",
        "conflicting-receipt",
        "replay",
        "commit-refused",
    ],
)
def test_projection_requires_authoritative_origin_and_matching_action(
    backdrop, monkeypatch, mode
):
    record = SimpleNamespace(issue=ISSUE, intent=INTENT)
    records = Mock(return_value=() if mode == "unmatched" else (record,))
    monkeypatch.setattr(local.LocalBacklog, "_records", records)
    provider, repo, service = backdrop.provider, backdrop.repo, backdrop.service
    if mode == "stale":
        repo._run.return_value = SimpleNamespace(returncode=1)
    elif mode == "future-record":
        repo._run.side_effect = [
            SimpleNamespace(returncode=0),
            SimpleNamespace(returncode=1),
        ]
    elif mode in {"conflicting-receipt", "replay"}:
        prior = ActionResult(
            publication=PUBLICATION,
            action=KEY
            if mode == "replay"
            else KEY.model_copy(update={"operation_id": "different"}),
            status="completed",
            evidence=("retained",),
        )
        raw = local.ProjectionRecord(result=prior).model_dump_json().encode()
        path = provider._projection_path(SOURCE)
        repo.read_blobs.side_effect = lambda _tree, paths: {
            key: raw if key == path else None for key in paths
        }
    elif mode == "commit-refused":
        service.commit.return_value.command = CommandResult(
            operation_id="projection", local=LocalOutcome.REFUSED
        )
    action = (
        KEY.model_copy(update={"action_id": "different"})
        if mode == "unsupported"
        else KEY
    )

    if mode == "conflicting-receipt":
        with pytest.raises(local.GraduationConflict, match="another action"):
            provider.project_latest(PUBLICATION, action)
    else:
        result = provider.project_latest(PUBLICATION, action)
        status = {"unsupported": "unsupported", "replay": "completed"}.get(
            mode, "pending"
        )
        assert result.status == status
        if mode == "replay":
            assert result.evidence == ("retained",)
    if mode in {"unsupported", "stale"}:
        records.assert_not_called()
    if mode == "commit-refused":
        service.commit.assert_called_once()
        operation, snapshot = service.commit.call_args.args
        assert snapshot == SNAPSHOT
        assert story_event_path(ISSUE.number) in {
            entry.path for entry in operation.change.read_set
        }
    else:
        service.commit.assert_not_called()
