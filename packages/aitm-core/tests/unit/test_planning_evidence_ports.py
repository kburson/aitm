"""Unit tests for planning evidence decisions through an injected read and publish port."""

import json
from dataclasses import replace
from unittest.mock import Mock

import pytest

from aitm_core import planning_evidence as planning
from aitm_core.documents import canonicalize
from aitm_core.events import StoryState, UnavailableReducer
from aitm_core.jit import Baseline, Coverage
from aitm_core.models.attempts import (
    AttemptRecord,
    AttemptStarted,
    AttemptState,
    SourceSnapshot,
)
from aitm_core.models.binding import StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.events import EventActor
from aitm_core.models.lifecycle import DocumentAcceptance, Estimate, LifecycleState
from aitm_core.models.operations import OperationOwner, story_event_path
from aitm_core.store.backend import OperationResult, Snapshot

STORY = 36
EVENTS = story_event_path(STORY)
DOC = ".aitm/stories/000/36/design/design.md"
PLAN = ".aitm/stories/000/36/plan/pickup.md"
SOURCE = SourceSnapshot(commit="1" * 40, tree="2" * 40)
POLICY = "a" * 64
RAW = b"---\nschema: aitm.doc/v1\nstory: 36\nrole: design\n---\n# Accepted\n"
PLAN_RAW = RAW.replace(b"role: design", b"role: plan")
AT = "2026-11-28T08:00:00Z"


@pytest.fixture
def planning_port(monkeypatch):
    blobs = {EVENTS: b"accepted event history\n", DOC: RAW, PLAN: PLAN_RAW}
    backend = Mock()
    backend.read.side_effect = lambda _snapshot, paths: {
        path: blobs.get(path) for path in paths
    }
    document = canonicalize(RAW, DocumentSchema())
    accepted = DocumentAcceptance(
        role="design",
        path=DOC,
        canonical_version="aitm.authored-content/v1",
        canonical_digest=document.canonical_sha256,
        raw_digest=document.raw_sha256,
        review_refs=("r1",),
        levels=("sar",),
        policy_digest=POLICY,
        source_planning_sha=SOURCE.commit,
        plan_generation=1,
    )
    plan_id = canonicalize(PLAN_RAW, DocumentSchema())
    plan = accepted.model_copy(
        update={
            "role": "plan",
            "path": PLAN,
            "canonical_digest": plan_id.canonical_sha256,
            "raw_digest": plan_id.raw_sha256,
        }
    )
    lifecycle = LifecycleState.model_construct(
        story_id=STORY,
        kind="story",
        accepted_documents={"design": accepted, "plan": plan},
    )
    state = StoryState(story_id=STORY, domains={"lifecycle": lifecycle})
    fold = Mock(return_value=state)
    monkeypatch.setattr(planning, "fold", fold)
    snapshot = Snapshot("planning", SOURCE.commit, SOURCE.tree)
    publication = OperationResult(
        CommandResult(operation_id="test-operation", local=LocalOutcome.COMPLETED),
        snapshot,
    )
    publish = Mock(return_value=publication)
    context = planning.PlanningContext(
        backend=backend,
        snapshot=snapshot,
        owner=OperationOwner(
            actor=EventActor(kind="agent"), binding="bound", generation=1
        ),
        policy_digest=POLICY,
        operation_id="test-operation",
        at=AT,
        publish=publish,
        scope=StoryRef(story=STORY),
        source=SOURCE,
    )
    return context, state, blobs, fold


def estimate(phase, hours=2):
    return Estimate(phase=phase, agent_hours=hours, size="small", priority="P0")


@pytest.mark.parametrize("phase", ["plan", "refine"])
def test_estimate_publication_binds_accepted_design_only_for_refinement(
    planning_port, phase
):
    context, _, _, _ = planning_port
    result = planning.run_estimate(
        context, estimate(phase), source="operator", rationale="evidence"
    )

    assert result.command.local is LocalOutcome.COMPLETED
    operation, snapshot = context.publish.call_args.args
    assert snapshot == context.snapshot
    assert operation.intent.kind == "estimate.record"
    expected = [EVENTS, DOC] if phase == "refine" else [EVENTS]
    assert [entry.path for entry in operation.change.read_set] == expected
    (record,) = operation.change.events[0].records
    event = json.loads(record)
    assert event["type"] == "core.estimate.set"
    assert event["data"]["phase"] == phase
    assert event["data"]["source"] == "operator"
    assert event["data"]["rationale"] == "evidence"


@pytest.mark.parametrize(
    ("mode", "local", "message"),
    [
        ("missing-history", LocalOutcome.REFUSED, "No story history."),
        ("wrong-story", LocalOutcome.REFUSED, "No current story lifecycle."),
        ("missing-design", LocalOutcome.REFUSED, "No current accepted document."),
        ("wrong-policy", LocalOutcome.REFUSED, "No current accepted document."),
        ("foreign-design", LocalOutcome.INTEGRITY_ERROR, "belongs to another story"),
        ("missing-file", LocalOutcome.REFUSED, "Accepted document is unavailable."),
        ("changed-file", LocalOutcome.REFUSED, "Accepted document content changed."),
        ("over-limit", LocalOutcome.REFUSED, "exceeds four agent-hours"),
        ("unavailable-domain", LocalOutcome.UNAVAILABLE, "unavailable test reducer"),
    ],
)
def test_estimate_refusal_preserves_the_pinned_snapshot_and_never_publishes(
    planning_port, mode, local, message
):
    context, state, blobs, fold = planning_port
    if mode == "missing-history":
        blobs.pop(EVENTS)
    elif mode == "wrong-story":
        fold.return_value = replace(state, story_id=STORY + 1)
    elif mode == "missing-design":
        state.domains["lifecycle"].accepted_documents.pop("design")
    elif mode == "wrong-policy":
        context = replace(context, policy_digest="b" * 64)
    elif mode == "foreign-design":
        documents = state.domains["lifecycle"].accepted_documents
        documents["design"] = documents["design"].model_copy(
            update={"path": DOC.replace("/36/", "/37/")}
        )
    elif mode == "missing-file":
        blobs.pop(DOC)
    elif mode == "changed-file":
        blobs[DOC] = RAW.replace(b"Accepted", b"Revised")
    elif mode == "unavailable-domain":
        fold.side_effect = UnavailableReducer("unavailable test reducer")

    selected = estimate("refine", hours=8 if mode == "over-limit" else 2)
    result = planning.run_estimate(
        context, selected, source="operator", rationale="evidence"
    )

    assert result.command.local is local
    assert result.snapshot == context.snapshot
    assert message in result.reason
    context.publish.assert_not_called()


def coverage(planning_port):
    context, state, _, _ = planning_port
    accepted = state.domains["lifecycle"].accepted_documents["plan"]
    return Coverage(
        baseline=Baseline(kind="source", snapshot=context.source),
        plan_digest=accepted.canonical_digest,
        plan_generation=1,
        attempt="a1",
        attempt_generation=1,
        paths=("src",),
    )


@pytest.mark.parametrize(
    "mode",
    ["baseline-mismatch", "stale-attempt", "no-current-attempt", "plan-mismatch"],
)
def test_jit_records_only_evidence_for_the_current_baseline_and_plan(
    planning_port, mode
):
    context, state, _, _ = planning_port
    selected = coverage(planning_port)
    if mode == "baseline-mismatch":
        context = replace(
            context, source=SourceSnapshot(commit="3" * 40, tree="4" * 40)
        )
    elif mode == "stale-attempt":
        state.domains["attempts"] = current_attempt_state(generation=2)
    elif mode == "plan-mismatch":
        selected = selected.model_copy(update={"plan_digest": "8" * 64})
    result = planning.record_jit(context, selected)
    if mode == "no-current-attempt":
        assert result.command.local is LocalOutcome.COMPLETED
        operation, _ = context.publish.call_args.args
        assert operation.intent.kind == "jit.record"
    else:
        assert result.command.local is LocalOutcome.REFUSED
        context.publish.assert_not_called()
        if mode == "stale-attempt":
            assert "stale attempt or generation" in result.reason
        elif mode == "baseline-mismatch":
            assert "baseline disagrees" in result.reason
        else:
            assert "plan" in result.reason.casefold()


def test_attempt_reconciliation_requires_current_binding_and_generation(
    planning_port, monkeypatch
):
    context, state, _, _ = planning_port
    first = planning.reconcile_attempt(context, attempt="a1", generation=1)
    assert first.command.local is LocalOutcome.REFUSED
    assert first.reason == "No current bound attempt."
    state.domains["attempts"] = current_attempt_state(generation=1)
    result = planning.reconcile_attempt(context, attempt="a1", generation=2)
    assert result.command.local is LocalOutcome.REFUSED
    assert "generation" in result.reason
    context.publish.assert_not_called()


def current_attempt_state(generation):
    started = AttemptStarted(
        attempt="a1",
        generation=generation,
        allowance_millis=100,
        plan_generation=None,
        source=None,
        binding=None,
        provisional=True,
    )
    record = AttemptRecord(
        started=started, generation=generation, binding=None, allowance_millis=100
    )
    return AttemptState(story_id=STORY, current_attempt="a1", attempts={"a1": record})
