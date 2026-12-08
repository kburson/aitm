"""Kind applicability and terminal transactions share the configured engine."""

from dataclasses import replace
from json import loads

import pytest

from aitm_core.dispositions import DispositionRequest, dispose
from aitm_core.machine.guards import GuardDecision
from aitm_core.machine.kinds import kind_requirements
from aitm_core.machine.transitions import transition
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.common import LocalOutcome
from tests.unit.test_c28_transitions import PATH
from tests.unit.test_c28_transitions import context as context
from tests.unit.test_c71_split import replay, seeded


@pytest.mark.parametrize(
    ("kind", "purpose", "attempt", "evidence"),
    [
        ("story", BindingPurpose.IMPLEMENTATION, True, "source"),
        ("defect", BindingPurpose.IMPLEMENTATION, True, "source"),
        ("spike", BindingPurpose.DELIVERABLE, True, "deliverable"),
        ("epic", None, False, "aggregate"),
    ],
)
def test_typed_kind_matrix(kind, purpose, attempt, evidence):
    result = kind_requirements(kind, "implementation")
    assert (result.binding, result.attempt, result.evidence) == (
        purpose,
        attempt,
        evidence,
    )


def test_epic_uses_qualified_plan_entry_without_implementation_binding_or_clock(
    context,
):
    request = seeded(context, initial="plan", kind="epic")
    answer = transition(
        replace(
            request, guard=lambda call: GuardDecision("pass", "qualified-epic-plan")
        )
    )
    assert answer.command.local == LocalOutcome.COMPLETED, answer.reason
    raw = request.backend.read(request.backend.snapshot(), (PATH,))[PATH]
    assert "core.attempt.started" not in raw.decode()
    assert replay(request).workflow_state.state_id == "dev"


@pytest.mark.parametrize("disposition", ["abandoned", "superseded", "duplicate"])
def test_nondelivery_requires_reason_and_applicable_replacement_then_uses_typed_terminal(
    context, disposition
):
    original = seeded(context)
    blank = dispose(DispositionRequest(original, disposition, " "))
    assert blank.command.local == LocalOutcome.REFUSED
    if disposition != "abandoned":
        absent = dispose(
            DispositionRequest(original, disposition, "Exact reason", replacement=2)
        )
        assert absent.command.local == LocalOutcome.REFUSED
        self_reference = dispose(
            DispositionRequest(
                original, disposition, "Invalid replacement", replacement=1
            )
        )
        assert self_reference.command.local == LocalOutcome.REFUSED
    else:
        landed = dispose(DispositionRequest(original, disposition, "Project cancelled"))
        assert landed.command.local == LocalOutcome.COMPLETED, landed.reason
        last = replay(original).transitions[-1]
        assert last.disposition == "abandoned" and last.to_state.state_id == "complete"
        stored = original.backend.read(original.backend.snapshot(), (PATH,))[PATH]
        assert loads(stored.splitlines()[-1])["type"] == "core.state.changed"


def test_unverified_terminal_is_explicit_and_requires_advisory(context):
    request = seeded(context, initial="review")
    enforced = dispose(DispositionRequest(request, "unverified", "Insufficient proof"))
    assert enforced.command.local == LocalOutcome.REFUSED
    admitted = dispose(
        DispositionRequest(
            replace(request, mode="advisory"), "unverified", "Insufficient proof"
        )
    )
    assert admitted.command.local == LocalOutcome.COMPLETED, admitted.reason
    assert replay(request).transitions[-1].disposition == "unverified"


def test_spike_uses_current_deliverable_validation_review_and_archive(context):
    from hashlib import sha256

    from aitm_core.events import core_reducers, fold
    from aitm_core.machine.guards import GuardCall
    from aitm_core.machine.kinds import evaluate_kind_guard
    from tests.unit.test_c28_transitions import NOW
    from tests.unit.test_c71_split import append_events

    request = seeded(context, initial="dev", kind="spike")
    snapshot = request.backend.snapshot()
    raw = request.backend.read(snapshot, (PATH,))[PATH]
    source = {"commit": "a" * 40, "tree": "b" * 40}
    resource = {"attempt": "spike-attempt", "generation": 1}
    document = b"Qualified research outcome.\n"
    path = ".aitm/stories/000/1/attachments/research.md"
    digest = sha256(document).hexdigest()
    raw = append_events(
        raw,
        request.owner,
        1,
        "spike-start",
        [
            (
                "core.attempt.started",
                resource
                | {
                    "plan_generation": 1,
                    "binding": "b",
                    "allowance_millis": 5000,
                    "provisional": False,
                    "source": source,
                },
            ),
            (
                "core.attempt.clock.changed",
                resource
                | {
                    "cause_event_id": "spike-start:1",
                    "from": None,
                    "to": "active",
                    "observed_at": NOW,
                    "used_millis": 0,
                },
            ),
            (
                "core.deliverable.added",
                {
                    "deliverable_id": "study",
                    "path": path,
                    "raw_digest": digest,
                    "canonical_digest": digest,
                    "attempt": resource["attempt"],
                    "source_snapshot": source["commit"],
                },
            ),
        ],
        policy=request.policy_digest,
    )
    validation = resource | {
        "deliverable_id": "study",
        "deliverable_digest": digest,
        "input_baseline": source["commit"],
        "check_policy": request.policy_digest,
        "result": "pass",
        "proof_refs": [digest],
    }
    unvalidated = raw
    raw = append_events(
        raw,
        request.owner,
        1,
        "validate-spike",
        [
            ("core.deliverable.validated", validation),
        ],
    )

    def check(name, body=raw, content=document, *, with_deliverable=True):
        state = fold(body.splitlines(keepends=True), core_reducers()).domains[
            "lifecycle"
        ]
        if not with_deliverable:
            state = state.model_copy(update={"deliverables": {}})
        return evaluate_kind_guard(
            GuardCall(
                name,
                1,
                "onExit",
                snapshot,
                state,
                request.profile.ordinary_edges[-1],
                {PATH: body, path: content},
                request.policy_digest,
            ),
            source=None,
            aggregate=None,
        )

    candidate = "core.dev.review-candidate-current"
    closeout = "core.closeout.complete"
    unrelated_validation = append_events(
        unvalidated,
        request.owner,
        1,
        "another-deliverable-validation",
        [("core.deliverable.validated", validation | {"deliverable_id": "different"})],
    )
    assert (
        check(candidate, unrelated_validation).code
        == "deliverable-validation-unavailable"
    )
    assert (
        check(candidate, with_deliverable=False).code
        == "current-deliverable-unavailable"
    )
    mismatched_validation = append_events(
        unvalidated,
        request.owner,
        1,
        "obsolete-validation",
        [("core.deliverable.validated", validation | {"check_policy": "0" * 64})],
    )
    assert (
        check(candidate, mismatched_validation).code
        == "deliverable-validation-stale-or-failed"
    )
    assert check(candidate).status == "pass"
    assert check(candidate, content=b"Changed").code == "deliverable-content-drifted"
    assert check(closeout).code == "current-deliverable-review-unavailable"

    review = resource | {
        "review_id": "accepted-study",
        "source": source,
        "proof_refs": [digest],
    }
    reviewed = append_events(
        raw,
        request.owner,
        1,
        "review-spike",
        [
            (
                "core.review.recorded",
                review | {"verdict": "pass", "reviewer_ref": "independent"},
            ),
            (
                "core.review.activated",
                review
                | {"policy_digest": request.policy_digest, "reason": "Accepted scope"},
            ),
            (
                "core.attempt.clock.changed",
                resource
                | {
                    "cause_event_id": "review-spike:2",
                    "from": "active",
                    "to": "review-stopped",
                    "observed_at": NOW,
                    "used_millis": 0,
                },
            ),
        ],
    )
    assert check(closeout, reviewed).code == "deliverable-archive-unavailable"
    archived = append_events(
        reviewed,
        request.owner,
        1,
        "archive-spike",
        [
            (
                "core.delivery.verified",
                resource
                | {
                    "source": None,
                    "deliverable_digest": digest,
                    "target": "archive",
                    "result_ref": "artifact:study",
                    "result_digest": digest,
                    "method": "retained-archive",
                    "proof_refs": [digest],
                },
            ),
        ],
        policy=request.policy_digest,
    )
    assert check(closeout, archived).code == "deliverable-archive-current"


def test_terminal_closure_keeps_attempt_fence_and_clock_atomic(context):
    from aitm_core.events import core_reducers, fold
    from aitm_core.models.operations import (
        AuthorityOrigin,
        PreflightOutcome,
        PreflightResult,
        WriteAuthorization,
    )
    from aitm_core.services import ServicePorts
    from aitm_core.store.memory_backend import MemoryBackend
    from tests.unit.test_c28_transitions import NOW
    from tests.unit.test_c71_split import append_events, with_history

    request = seeded(context, initial="dev")
    base = request.backend.read(request.backend.snapshot(), (PATH,))[PATH]
    identity = {"attempt": "in-flight", "generation": 1}
    started = append_events(
        base,
        request.owner,
        1,
        "attempt-start",
        [
            (
                "core.attempt.started",
                identity
                | {
                    "plan_generation": None,
                    "source": None,
                    "binding": None,
                    "allowance_millis": 1000,
                    "provisional": True,
                },
            ),
            (
                "core.attempt.clock.changed",
                identity
                | {
                    "cause_event_id": "attempt-start:1",
                    "from": None,
                    "to": "active",
                    "observed_at": NOW,
                    "used_millis": 0,
                },
            ),
        ],
    )
    without_port = with_history(request, started)
    denied = dispose(DispositionRequest(without_port, "abandoned", "Close open work"))
    assert denied.command.local == LocalOutcome.UNAVAILABLE
    assert replay(without_port).workflow_state.state_id == "dev"
    ports = ServicePorts(
        write_authorization=lambda owner, change: WriteAuthorization(
            allowed=True,
            origin=AuthorityOrigin.REGISTERED,
        ),
        attempt_preflight=lambda call: PreflightResult(
            outcome=PreflightOutcome.PASSED,
            origin=AuthorityOrigin.FIXTURE,
        ),
    )
    qualified = replace(request, backend=MemoryBackend({PATH: started}, ports=ports))
    outcome = dispose(DispositionRequest(qualified, "abandoned", "Close open work"))
    assert outcome.command.local == LocalOutcome.COMPLETED, outcome.reason
    data = qualified.backend.read(outcome.snapshot, (PATH,))[PATH]
    observed = fold(data.splitlines(keepends=True), core_reducers())
    attempt = observed.domains["attempts"].attempts["in-flight"]
    assert attempt.closed and attempt.clock_mode == "terminal-closed"
    assert len(attempt.clocks) == 2 and attempt.closures[-1].disposition == "abandoned"
    assert observed.domains["lifecycle"].transitions[-1].disposition == "abandoned"


@pytest.mark.parametrize(
    "mode, destination, disposition, reason, expected",
    [
        ("enforce", None, "delivered", "Evidence", "only explicit non-delivery"),
        ("enforce", None, "abandoned", " ", "Record a reason"),
        ("enforce", "dev", "abandoned", "Evidence", "configured terminal destination"),
    ],
)
def test_non_delivery_rejects_unsupported_authority_before_publishing(
    context, mode, destination, disposition, reason, expected
):
    request = replace(seeded(context), mode=mode, target=destination)
    snapshot = request.backend.snapshot()
    result = dispose(DispositionRequest(request, disposition, reason))
    assert result.command.local == LocalOutcome.REFUSED
    assert expected in result.reason
    assert request.backend.snapshot() == snapshot


def test_non_delivery_refuses_to_overwrite_a_terminal_disposition(context):
    request = seeded(context)
    first = dispose(DispositionRequest(request, "abandoned", "Scope ended"))
    assert first.command.local == LocalOutcome.COMPLETED
    second = dispose(DispositionRequest(request, "abandoned", "Repeated"))
    assert second.command.local == LocalOutcome.REFUSED
    assert "already has a terminal disposition" in second.reason


def test_non_delivery_preserves_snapshot_when_replacement_history_is_wrong(context):
    from aitm_core.models.operations import story_event_path
    from tests.unit.test_c71_split import with_history

    request = seeded(context)
    raw = request.backend.read(request.backend.snapshot(), (PATH,))[PATH]
    wrong = with_history(request, raw, **{story_event_path(2): raw})
    snapshot = wrong.backend.snapshot()
    answer = dispose(
        DispositionRequest(wrong, "superseded", "New story", replacement=2)
    )
    assert answer.command.local == LocalOutcome.INTEGRITY_ERROR
    assert "replacement history identifies a different story" in answer.reason
    assert wrong.backend.snapshot() == snapshot


def test_kind_pickup_conveys_pinned_source_and_distinguishes_child_authority(
    context, monkeypatch
):
    from unittest.mock import Mock

    from aitm_core.machine import kinds
    from aitm_core.machine.guards import GuardCall
    from aitm_core.models.attempts import SourceSnapshot
    from aitm_core.models.operations import ReadExpectation

    story = replay(seeded(context))
    source = SourceSnapshot(commit="a" * 40, tree="b" * 40)
    call = GuardCall(
        "core.plan.pickup-basis-current",
        1,
        "onExit",
        context.backend.snapshot(),
        story,
        context.profile.ordinary_edges[0],
        {},
        context.policy_digest,
    )

    def evaluate(request, observed=source):
        return kinds.evaluate_kind_guard(request, source=observed, aggregate=None)

    assert evaluate(call).code == "kind-evidence-unavailable"
    plan = story.accepted_documents["design"].model_copy(update={"role": "plan"})
    story = story.model_copy(update={"accepted_documents": {"plan": plan}})
    pinned = replace(call, story=story)
    read = ReadExpectation(path=plan.path, digest="c" * 64)
    pin = Mock(return_value=({"source": f"source:{source.commit}:{source.tree}"}, read))
    monkeypatch.setattr(kinds, "pin_accepted_document", pin)
    accepted = evaluate(pinned)
    assert (accepted.status, accepted.source, accepted.reads) == (
        "pass",
        source,
        (read,),
    )
    assert accepted.plan_generation == plan.plan_generation
    assert evaluate(pinned, None).code == "accepted-plan-source-drifted"

    child = story.model_copy(
        update={
            "graduation": story.graduation.model_copy(
                update={"source_kind": "plan-entry"}
            )
        }
    )
    assert (
        evaluate(replace(pinned, story=child)).code
        == "qualified-child-jit-port-unavailable"
    )
    assert evaluate(replace(pinned, identifier="core.unregistered")).code == (
        "kind-capability-unavailable"
    )


def test_kind_spike_and_aggregate_keep_missing_evidence_classified(
    context, monkeypatch
):
    from unittest.mock import Mock

    from aitm_core.machine import kinds
    from aitm_core.machine.guards import GuardCall

    snapshot = context.backend.snapshot()
    epic = replay(seeded(context, kind="epic"))
    call = GuardCall(
        "core.closeout.complete",
        1,
        "onExit",
        snapshot,
        epic,
        context.profile.ordinary_edges[0],
        {},
        context.policy_digest,
    )
    denied = GuardDecision("blocked", "scope-drift")
    scope = Mock(side_effect=[denied, GuardDecision("pass", "scope-current")])
    monkeypatch.setattr(kinds, "_aggregate_scope", scope)
    assert kinds.evaluate_kind_guard(call, source=None, aggregate=None) == denied
    assert kinds.evaluate_kind_guard(call, source=None, aggregate=None).code == (
        "aggregate-evidence-port-unavailable"
    )
    spike = seeded(context, kind="spike")
    request = replace(call, story=replay(spike))
    assert kinds.evaluate_kind_guard(request, source=None, aggregate=None).code == (
        "deliverable-history-unavailable"
    )
    raw = spike.backend.read(spike.backend.snapshot(), (PATH,))[PATH]
    assert (
        kinds.evaluate_kind_guard(
            replace(request, blobs={PATH: raw}), source=None, aggregate=None
        ).code
        == "deliverable-attempt-unavailable"
    )


def test_non_delivery_checks_required_replacement_and_current_workflow(context):
    request = seeded(context)
    answer = dispose(DispositionRequest(request, "abandoned", "Expired", replacement=2))
    assert answer.command.local == LocalOutcome.REFUSED
    assert "does not take a replacement" in answer.reason

    raw = request.backend.read(request.backend.snapshot(), (PATH,))[PATH]
    root, *tail = raw.splitlines(keepends=True)
    from hashlib import sha256
    from json import dumps

    from tests.unit.test_c71_split import with_history

    event = loads(root)
    event["data"]["initial_state"]["revision"] = "0" * 64
    foreign = dumps(event).encode() + b"\n"
    for line in tail:
        event = loads(line)
        event["prior_log_digest"] = sha256(foreign).hexdigest()
        foreign += dumps(event).encode() + b"\n"
    mismatched = with_history(request, foreign)
    answer = dispose(DispositionRequest(mismatched, "abandoned", "Expired"))
    assert answer.command.local == LocalOutcome.INTEGRITY_ERROR
    assert "valid current workflow profile" in answer.reason


def test_terminal_attempt_closure_requires_a_clock_and_emits_only_remaining_events(
    context,
):
    from types import SimpleNamespace

    from aitm_core.dispositions import _closure

    request = DispositionRequest(seeded(context), "abandoned", "Expired")
    active = SimpleNamespace(
        closed=False,
        clock_mode=None,
        started=SimpleNamespace(attempt="active"),
        generation=1,
    )
    with pytest.raises(ValueError, match="lacks its atomic clock"):
        _closure(request, active)
    active.clock_mode = "terminal-closed"
    facts = _closure(request, active)
    assert [name for name, _, _ in facts] == ["core.attempt.closed"]
    assert facts[0][2].from_clock == "terminal-closed"
