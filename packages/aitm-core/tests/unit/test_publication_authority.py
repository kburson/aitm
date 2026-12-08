"""Preserve retained requests and publication recovery on exact ref witnesses."""

from contextlib import nullcontext
from types import SimpleNamespace

import pytest

from aitm_core.models.common import CommandResult, LocalOutcome, StoreAnchor
from aitm_core.models.events import EventActor
from aitm_core.models.operations import (
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    RelatedWriteSet,
)
from aitm_core.store import publication
from aitm_core.store.backend import Snapshot
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.fetch import Freshness


@pytest.fixture
def selection():
    anchor = StoreAnchor(
        store_uuid="fixture",
        root_commit="1" * 40,
        code_default_ref="refs/heads/trunk",
        planning_ref="refs/heads/planning",
        planning_remote="fixture-remote",
    )
    local = Snapshot(anchor.planning_ref, "2" * 40, "3" * 40)
    shared = Snapshot(anchor.planning_ref, "4" * 40, "5" * 40)
    repo = SimpleNamespace(
        ref=anchor.planning_ref,
        tip=lambda: local,
        read_tree=lambda revision: shared if revision == shared.revision else local,
    )
    install = SimpleNamespace(
        repository=repo, store=anchor, policy_ref=lambda _: anchor.code_default_ref
    )
    operation = Operation(
        operation_id="retained-operation",
        category=OperationCategory.NORMAL,
        policy_digest="a" * 64,
        owner=OperationOwner(actor=EventActor(kind="tool", harness="fixture")),
        change=RelatedWriteSet(read_set=()),
        intent=FinalizationIntent(
            kind="ordinary.operation",
            version=1,
            related_preconditions=(),
            payload=b"body",
        ),
    )
    publisher = publication.Publisher(install)
    return publisher, operation, local, shared


def test_local_only_publication_retains_no_transport_request(selection):
    publisher, operation, _, _ = selection
    publisher.remote = None
    publisher.retain_request(operation)
    result = publisher.publish(operation.operation_id)
    assert result.status == publication.PublicationStatus.NOT_APPLICABLE
    assert result.recovery_ref is None


@pytest.mark.parametrize(
    "case", ["unknown retained ref", "different operation", "mismatched record"]
)
def test_publication_rejects_conflicting_retained_request_or_commit_evidence(
    selection, case, monkeypatch
):
    publisher, operation, local, _ = selection
    if case == "unknown retained ref":
        publisher.repository.write_blob = lambda raw: (
            (operation.model_dump_json().encode() == raw) and "e" * 40
        )
        publisher.repository.retain_ref_at_object = lambda *_: False
        with pytest.raises(
            publication.ReplayConflict, match="retained publication identity disagrees"
        ):
            publisher.retain_request(operation)
    elif case == "different operation":

        def read(ref):
            assert ref.name == publisher._request_ref("different")
            return operation.model_dump_json().encode()

        monkeypatch.setattr(
            publication, "GitRefAdapter", lambda _: SimpleNamespace(read_blob=read)
        )
        with pytest.raises(publication.ReplayConflict, match="names another operation"):
            publisher.request("different")
    else:
        publisher._committed_record = lambda *_: SimpleNamespace(
            command=CommandResult(
                operation_id=operation.operation_id, local=LocalOutcome.COMPLETED
            ),
            request_digest="mismatched-fingerprint",
        )
        with pytest.raises(publication.ReplayConflict, match="incompatible evidence"):
            publisher.record(local, operation)


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("unqualified commit", "unqualified operation"),
        ("unauthorized record", "does not match its local commit"),
        ("policy changed", "committed policy changed"),
        ("qualification stale", "requires fresh guard qualification"),
        ("workflow changed", "graduation workflow changed"),
        ("graduation already replaced", "another exact graduation"),
        ("destination unpinned", "omits a write precondition"),
        ("already published", None),
    ],
)
def test_publication_replay_requires_the_retained_operation_and_pinned_write_basis(
    selection, case, reason, monkeypatch
):
    from aitm_core import graduation
    from aitm_core.ext import registry

    publisher, operation, local, shared = selection
    repo = publisher.repository
    repo.retain_ref_at_object = lambda *_: True
    repo.replay_revisions = lambda *_: (local.revision,)
    repo.parent = lambda _: "prior-local"
    repo.commit_subject = lambda _: (
        "unexpected commit"
        if case == "unqualified commit"
        else f"AITM operation {operation.operation_id}"
    )
    recognized = SimpleNamespace(
        base="prior-local",
        authorization=SimpleNamespace(allowed=case != "unauthorized record"),
    )
    publisher.request = lambda _: operation

    def record(snapshot, requested):
        assert requested is operation
        if snapshot == local or case == "already published":
            return recognized
        return None

    publisher.record = record
    selected = SimpleNamespace(
        source=SimpleNamespace(digest=operation.policy_digest),
        workflow=SimpleNamespace(digest="current-workflow"),
    )
    monkeypatch.setattr(registry, "load_extensions", lambda *_: object())
    if case == "policy changed":
        selected.source.digest = "new-policy"
    elif case == "qualification stale":
        operation = operation.model_copy(update={"guards": ("earlier qualification",)})
    elif case in {"workflow changed", "graduation already replaced"}:
        operation = operation.model_copy(
            update={
                "intent": operation.intent.model_copy(update={"kind": "core.graduated"})
            }
        )
        observed_workflow = (
            "prior-workflow" if case == "workflow changed" else "current-workflow"
        )
        monkeypatch.setattr(
            graduation,
            "GraduatedRecord",
            SimpleNamespace(
                model_validate_json=lambda _: SimpleNamespace(
                    workflow_digest=observed_workflow
                ),
            ),
        )
        monkeypatch.setattr(
            graduation,
            "graduation_replay_conflict",
            lambda *_: "another exact graduation",
        )
    elif case == "destination unpinned":
        operation = operation.model_copy(
            update={
                "change": SimpleNamespace(
                    read_set=(),
                    writes=(SimpleNamespace(path="unobserved.md"),),
                    events=(),
                )
            }
        )
    if reason is None:
        replayed, recovery = publisher._replay(object(), local, shared, selected)
        assert replayed == shared
        assert recovery.endswith(local.revision)
    else:
        with pytest.raises(publication.ReplayConflict, match=reason):
            publisher._replay(object(), local, shared, selected)


@pytest.mark.parametrize(
    ("case", "status", "reason"),
    [
        (
            "stale shared observation",
            publication.PublicationStatus.PENDING,
            "fresh validated shared planning tip",
        ),
        (
            "code source absent",
            publication.PublicationStatus.PENDING,
            "has not verified publication",
        ),
        (
            "local record absent",
            publication.PublicationStatus.CONFLICT,
            "no matching local operation",
        ),
        (
            "local compare-and-swap failed",
            publication.PublicationStatus.CONFLICT,
            "planning moved during publication replay",
        ),
        (
            "local recovery unavailable",
            publication.PublicationStatus.CONFLICT,
            "no matching local operation",
        ),
        (
            "review port unavailable",
            publication.PublicationStatus.PENDING,
            "preflight read failed",
        ),
    ],
)
def test_publication_reports_pending_or_conflict_without_pushing_unqualified_replay(
    selection, case, status, reason, monkeypatch
):
    publisher, operation, local, shared = selection
    repo = publisher.repository
    repo.is_ancestor = lambda *_: False
    repo.compare_and_swap = lambda *_: False
    repo.retain_ref_at_object = lambda *_: case != "local recovery unavailable"
    trusted = SimpleNamespace(source=SimpleNamespace(digest=operation.policy_digest))
    views = SimpleNamespace(
        code_freshness=Freshness.STALE
        if case == "stale shared observation"
        else Freshness.FRESH,
        shared=SimpleNamespace(
            status=ContinuityStatus.VERIFIED, valid_tip=shared.revision
        ),
        local=SimpleNamespace(
            observed_commit=None if case == "code source absent" else "0" * 40
        ),
    )

    def preflight(*_, **__):
        if case == "review port unavailable":
            raise OSError("preflight read failed")
        return SimpleNamespace(
            outcome=LocalOutcome.COMPLETED, policy=trusted, views=views, reason=None
        )

    record = SimpleNamespace(
        command=CommandResult(
            operation_id=operation.operation_id, local=LocalOutcome.COMPLETED
        )
    )
    publisher._committed_record = lambda *_: record
    publisher.request = lambda _: operation
    publisher.record = lambda snap, _: (
        record
        if snap == local
        and case
        not in {
            "local record absent",
            "local recovery unavailable",
        }
        else None
    )
    publisher._replay = lambda *_: (shared, "refs/aitm/recovery/replayed")
    publisher._push = lambda *_: pytest.fail("unqualified history reached remote push")
    monkeypatch.setattr(publication, "preflight_policy", preflight)
    monkeypatch.setattr(
        publication,
        "backend",
        lambda *_, **__: SimpleNamespace(
            _gate=lambda *_: nullcontext(lambda *_: None),
        ),
    )
    result = publisher.publish(operation.operation_id)
    assert result.status == status and reason in result.reason
    assert result.local_completed
    if case in {"local compare-and-swap failed", "local record absent"}:
        assert result.recovery_ref and result.recovery_ref.startswith(
            "refs/aitm/recovery/"
        )
    else:
        assert result.recovery_ref is None
