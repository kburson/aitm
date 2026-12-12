"""Closeout retains exact authored facts without fabricating a measured duration."""

import pytest

from aitm_core.models.lifecycle import SigningAgent, WorkflowObservation
from aitm_core.outcomes import CloseOutcomeInput, build_close_outcome
from aitm_core.signoff import RetroInput


def test_close_outcome_keeps_missing_engagement_unknown():
    destination = WorkflowObservation(
        workflow_id="project",
        revision="c" * 64,
        state_id="closed",
        label="Done",
        terminal=True,
    )
    outcome = build_close_outcome(
        CloseOutcomeInput(destination, "delivered", None, False, ("proof:exact",))
    )
    assert outcome.actual_agent_hours is None
    assert outcome.qualification == "unknown"
    assert outcome.proof_refs == ("proof:exact",)


@pytest.mark.parametrize(
    "path",
    [
        ".aitm/stories/000/17/retro/wrong.md",
        ".aitm/stories/000/16/plan/incorrect.md",
        "../retro.md",
    ],
)
def test_closeout_refuses_a_retrospective_outside_the_story(path):
    with pytest.raises(ValueError):
        RetroInput(
            story=16,
            path=path,
            content=b"# Retrospective\n\nLesson.\n",
            confidence=4,
            by=SigningAgent(kind="agent", session="writer"),
        )


@pytest.mark.parametrize(
    ("mode", "explicit", "expected"),
    [
        ("enforce", False, None),
        ("enforce", True, None),
        ("advisory", False, None),
        ("advisory", True, "unverified"),
    ],
)
def test_missing_delivery_needs_explicit_advisory_disposition(mode, explicit, expected):
    from aitm_core.evidence import CloseEvidence, EvidenceRequirement
    from aitm_core.signoff import _disposition

    assert (
        _disposition(
            CloseEvidence(requirement=EvidenceRequirement.DELIVERY), mode, explicit
        )
        == expected
    )


def test_existing_close_receipt_without_action_intents_keeps_its_bytes():
    import rfc8785

    from aitm_core.signoff import CloseReceipt

    original = rfc8785.dumps(
        {
            "schema": "aitm.close-receipt/v1",
            "operation": "closeout-before-actions",
            "story": 16,
            "attempt": "attempt-16",
            "generation": 1,
            "policy": "a" * 64,
            "workflow": {
                "workflow_id": "project",
                "revision": "c" * 64,
                "state_id": "closed",
                "label": "Done",
                "terminal": True,
                "capability": None,
            },
            "disposition": "delivered",
            "retro": ".aitm/stories/000/16/retro/signed.md",
            "retro_digest": "b" * 64,
            "confidence": 4,
            "author": {
                "kind": "agent",
                "session": "writer",
                "harness": None,
                "on_behalf_of": None,
            },
            "delivery_digest": "d" * 64,
            "proof_refs": ["proof:original"],
            "expansion_origin": None,
        }
    )
    restored = CloseReceipt.model_validate_json(original)
    assert restored.pending_actions == ()
    assert restored.content == original


def test_closeout_guard_requires_registered_and_passing_extension_ports():
    from types import SimpleNamespace as NS
    from unittest.mock import Mock

    from aitm_core import signoff
    from aitm_core.evidence import CloseEvidence
    from aitm_core.machine.guards import GuardDecision
    from aitm_core.models.operations import ReadExpectation
    from aitm_core.store.backend import Snapshot

    read = ReadExpectation(path=".aitm/stories/000/16/events.jsonl", digest="a" * 64)
    profile = NS(
        states=(
            NS(id="review", on_exit=()),
            NS(id="closed", on_enter=("fixture.closeout",)),
        )
    )
    edge = NS(
        source="review",
        target="closed",
        guards=(signoff.HOSTED_DELIVERY.delivered_guard,),
    )
    ports = NS(story_exit_guards=None)
    view = NS(
        story=16,
        repo=Mock(),
        snapshot=Snapshot("fixture", "b" * 40, "c" * 40),
        life=NS(),
        policy=NS(source=NS(digest="d" * 64)),
        authority=NS(ports=ports),
    )
    view.repo.read_blobs.return_value = {read.path: b"history"}
    retro = NS(advisory_unverified=True)
    delivered = CloseEvidence(proof=object())
    with pytest.raises(signoff.SignoffRefused, match="verified-delivery-required"):
        signoff._guards(view, profile, edge, CloseEvidence(), "unverified", retro)
    with pytest.raises(signoff.ReviewUnavailable, match="fixture.closeout"):
        signoff._guards(view, profile, edge, delivered, "delivered", retro)
    ports.story_exit_guards = Mock(return_value=GuardDecision("blocked", "expired"))
    with pytest.raises(signoff.ReviewUnavailable, match="fixture.closeout"):
        signoff._guards(view, profile, edge, delivered, "delivered", retro)
    ports.story_exit_guards.return_value = GuardDecision(
        "pass", "current", reads=(read,)
    )
    assert signoff._guards(view, profile, edge, delivered, "delivered", retro) == (
        read,
    )
    assert ports.story_exit_guards.call_args.args[0].phase == "onEnter"


def test_closeout_refuses_stale_or_ambiguous_expansion_origin(monkeypatch):
    from types import SimpleNamespace as NS
    from unittest.mock import Mock

    from aitm_core import signoff
    from aitm_core.models.operations import story_event_path

    active = NS(closed=False, started=NS(attempt="parent"), clock_mode="active")
    parent = NS(attempt=active)
    graph = NS(states={}, logs={}, stories={})
    reader = Mock(return_value=graph)
    monkeypatch.setattr(signoff, "read_graph", reader)
    monkeypatch.setattr(signoff, "current_attempt", lambda state: state.attempt)
    monkeypatch.setattr(signoff, "expansion_child", lambda state, attempt: 16)
    view = NS(
        story=16,
        life=NS(relationships=NS(blocking=(2, 3))),
        repo=Mock(),
        snapshot=object(),
    )
    assert signoff._related(view, None, "unverified", [], "receipt") == (None, (), ())
    reader.assert_not_called()
    assert signoff._related(view, None, "delivered", [], "receipt") == (None, (), ())
    graph.states = {2: parent, 3: parent}
    with pytest.raises(signoff.SignoffRefused, match="No unique origin"):
        signoff._related(view, None, "delivered", [], "receipt")
    graph.states = {2: parent, 3: NS(attempt=NS(closed=True))}
    graph.logs = {story_event_path(2): b"history"}
    graph.stories = {2: NS(relationships=NS(blocked_by=(16,)))}
    with pytest.raises(signoff.SignoffRefused, match="no longer eligible"):
        signoff._related(view, None, "delivered", [], "receipt")


def test_closeout_refuses_incompatible_request_or_conflicting_read():
    from types import SimpleNamespace as NS

    from aitm_core import signoff
    from aitm_core.evidence import CloseEvidence
    from aitm_core.models.operations import ReadExpectation

    operation = NS(intent=NS(kind="other"))
    assert not signoff.qualified_related_closeout(operation, 2, 16)
    matching = ReadExpectation(path="current", digest="a" * 64)
    stale = ReadExpectation(path="current", digest="b" * 64)
    assert signoff._deduplicate_reads((matching, matching)) == (matching,)
    with pytest.raises(signoff.SignoffRefused, match="changed between"):
        signoff._deduplicate_reads((matching, stale))
    with pytest.raises(signoff.SignoffRefused, match="requires a delivered"):
        signoff._disposition(CloseEvidence(proof=object()), "advisory", True)


def test_signoff_retries_only_conflicts_without_a_recovery_receipt(monkeypatch):
    from contextlib import nullcontext
    from types import SimpleNamespace as NS
    from unittest.mock import Mock

    from aitm_core import signoff
    from aitm_core.models.common import CommandResult, LocalOutcome

    retro = RetroInput(
        story=16,
        path=".aitm/stories/000/16/retro/signed.md",
        content=b"# Retrospective\n\nLesson.\n",
        confidence=4,
        by=SigningAgent(kind="agent", session="writer"),
    )
    authority = NS(story=16, session="writer", workspace=NS(lock=nullcontext))
    conflict = NS(
        command=CommandResult(operation_id="scope", local=LocalOutcome.CONFLICT)
    )
    selected = Mock(return_value=(conflict, True))
    monkeypatch.setattr(signoff, "_sign", selected)
    monkeypatch.setattr(signoff, "_identity", Mock(return_value="scope"))
    load = Mock(side_effect=[object(), object(), object()])
    monkeypatch.setattr(signoff, "_load", load)
    with pytest.raises(signoff.SignoffRefused, match="does not match"):
        signoff.signoff(NS(story=16, session="other"), retro)
    load.assert_not_called()
    assert signoff.signoff(authority, retro) is conflict
    assert load.call_count == 3
    assert selected.call_count == 3


def test_closeout_preflight_refuses_stale_edge_and_unsettled_attempt(monkeypatch):
    from types import SimpleNamespace as NS
    from unittest.mock import Mock

    from aitm_core import signoff

    profile = NS(
        id="fixture",
        source=NS(digest="a" * 64),
        ordinary_edges=(),
        lifecycle=NS(terminal="done"),
    )
    monkeypatch.setattr(signoff, "load_profile", Mock(return_value=profile))
    view = NS(
        life=NS(workflow_state=NS(state_id="review", terminal=False)),
        policy=object(),
        attempt=NS(closed=True),
    )
    with pytest.raises(signoff.SignoffRefused, match="no current sign-off edge"):
        signoff._workflow(view)
    with pytest.raises(signoff.SignoffRefused, match="execution authority fences"):
        signoff._sign(view, None, "close")


def test_closeout_preserves_retrospective_and_checks_for_replay_conflict(monkeypatch):
    from types import SimpleNamespace as NS
    from unittest.mock import Mock

    from aitm_core import signoff
    from aitm_core.evidence import CloseEvidence
    from aitm_core.models.events import EventActor
    from aitm_core.models.operations import OperationOwner

    retro = RetroInput(
        story=16,
        path=".aitm/stories/000/16/retro/signed.md",
        content=b"# Retrospective\n\nLesson.\n",
        confidence=4,
        by=SigningAgent(kind="agent", session="writer"),
    )
    view = NS(
        story=16,
        life=NS(workflow_state=NS(terminal=False), kind="story"),
        attempt=NS(closed=False, clock_mode="review-stopped", executions={}),
        state=NS(domains={}),
        snapshot=NS(tree="snapshot"),
        repo=Mock(scoped_tree_path_names=Mock(return_value=())),
        policy=NS(
            config=NS(enforcement=NS(mode="advisory")), source=NS(digest="a" * 64)
        ),
        authority=NS(
            owner=OperationOwner(actor=EventActor(kind="agent", harness="fixture"))
        ),
    )
    monkeypatch.setattr(signoff, "_workflow", Mock(return_value=(None, None, None)))
    monkeypatch.setattr(
        signoff, "inspect_close_evidence", Mock(return_value=CloseEvidence())
    )
    monkeypatch.setattr(signoff, "_guards", Mock(return_value=()))
    identity = "fixture"
    close_path = signoff._close_path(view.story, identity)
    view.repo.read_blobs.return_value = {close_path: None, retro.path: b"Preexisting"}
    with pytest.raises(signoff.SignoffRefused, match="conflicting bytes"):
        signoff._sign(
            view, retro.model_copy(update={"advisory_unverified": True}), identity
        )
    view.repo.read_blobs.return_value = {close_path: None, retro.path: retro.content}
    with pytest.raises(signoff.SignoffRefused, match="closed by another request"):
        signoff._replay(view, retro, identity)
