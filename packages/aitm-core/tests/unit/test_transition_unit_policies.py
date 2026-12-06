"""Transition-only tests with pinned read models and injected authority ports."""

from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core import aggregation, services
from aitm_core.ext.api import CapabilityScope, CapabilitySlot, DirectiveRegistration
from aitm_core.machine import transitions as machine
from aitm_core.machine.guards import GuardDecision
from aitm_core.models.attempts import (
    AttemptClosed,
    AttemptRecord,
    AttemptStarted,
    AttemptState,
    BindingPurpose,
    SourceSnapshot,
)
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import (
    CommandResult,
    LocalOutcome,
    PublicationOutcome,
    StoreAnchor,
)
from aitm_core.models.operations import PreflightOutcome
from aitm_core.rules import trips
from aitm_core.services import UnavailablePort
from aitm_core.store.backend import OperationResult
from aitm_core.store.memory_backend import MemoryBackend
from tests.unit.test_c28_transitions import PATH
from tests.unit.test_c28_transitions import context as context
from tests.unit.test_c91 import BINDING, PICKUP

SOURCE = SourceSnapshot(commit="a" * 40, tree="b" * 40)


def registry(request, slots):
    original = request.registry.resolve
    resolver = Mock(
        side_effect=lambda identifier: (
            SimpleNamespace(registration=slots[identifier])
            if identifier in slots
            else original(identifier)
        )
    )
    return SimpleNamespace(resolve=resolver, ordered=request.registry.ordered)


def _evaluation_input(request):
    snapshot = request.backend.snapshot()
    path, raw, state, lifecycle = machine._read(request, snapshot)
    edge = machine._find_edge(request, lifecycle.workflow_state.state_id)
    return snapshot, path, raw, state, lifecycle, edge


def _facts(request, edge=None, lifecycle=None):
    snapshot, path, raw, _, current, selected = _evaluation_input(request)
    return machine._facts(
        request, snapshot, lifecycle or current, edge or selected, raw, path, None
    )


@pytest.mark.parametrize(
    "defect",
    [
        "missing-history",
        "another-story",
        "profile-invalid",
        "profile-drift",
        "unavailable-reducer",
    ],
)
def test_transition_explanation_holds_invalid_custody_before_guards(
    context, monkeypatch, defect
):
    request = context
    if defect == "missing-history":
        request = replace(context, backend=MemoryBackend({}))
    elif defect == "another-story":
        wrong = context.backend.read(context.backend.snapshot(), (PATH,))[PATH].replace(
            b'"story":1,', b'"story":2,'
        )
        request = replace(context, backend=MemoryBackend({PATH: wrong}))
    elif defect == "profile-invalid":
        monkeypatch.setattr(
            machine, "validate_profile", Mock(return_value=SimpleNamespace(valid=False))
        )
    elif defect == "profile-drift":
        history = context.backend.read(context.backend.snapshot(), (PATH,))[PATH]
        prior = history.replace(context.profile.source.digest.encode(), b"d" * 64)
        request = replace(context, backend=MemoryBackend({PATH: prior}))
    else:
        monkeypatch.setattr(
            machine, "fold", Mock(side_effect=machine.UnavailableReducer("fixture"))
        )
    guard = Mock()
    result = machine.explain(replace(request, guard=guard))
    expected = (
        LocalOutcome.UNAVAILABLE
        if defect in ("profile-drift", "unavailable-reducer")
        else LocalOutcome.INTEGRITY_ERROR
    )
    assert result.outcome is expected
    guard.assert_not_called()


@pytest.mark.parametrize(
    "invalid",
    ["unavailable", "malformed", "foreign-source", "generation", "disagreement"],
)
def test_transition_guard_requires_valid_and_consistent_pickup_proof(context, invalid):
    _, _, _, _, _, edge = _evaluation_input(context)
    edge = edge.model_copy(update={"guards": (PICKUP,)})
    decisions = {
        "unavailable": [
            UnavailablePort("guard offline"),
            GuardDecision("blocked", "hold"),
        ],
        "malformed": [object()],
        "foreign-source": [GuardDecision("pass", "fixture", source=SOURCE)],
        "generation": [GuardDecision("pass", "fixture", plan_generation=True)],
        "disagreement": [
            GuardDecision("pass", "fixture", plan_generation=2),
            GuardDecision("pass", "fixture", plan_generation=3),
        ],
    }
    # The binding guard may still be evaluated after either pickup guard.
    guard = Mock(side_effect=[*decisions[invalid], GuardDecision("blocked", "unbound")])
    request = replace(context, guard=guard)
    if invalid == "unavailable":
        _, _, _, guards, _, _ = _facts(request, edge)
        assert guards[0].code == "unavailable:guard-unavailable"
        assert guards[0].reason.endswith("guard offline")
    else:
        with pytest.raises(
            ValueError,
            match="invalid result|different source|invalid plan generation|disagree",
        ):
            _facts(request, edge)


def test_aggregate_gate_pins_child_evidence_and_skips_irrelevant_binding(
    context, monkeypatch
):
    _, _, _, _, lifecycle, edge = _evaluation_input(context)
    lifecycle = lifecycle.model_copy(update={"kind": "epic"})
    prep = CapabilitySlot(
        id="core.dev.prepare-binding", version=1, kind="guard", placements=("onEnter",)
    )
    scoped = CapabilitySlot(
        id="core.fixture.leaf",
        version=1,
        kind="guard",
        placements=("onEnter",),
        scope=CapabilityScope(story_kinds=("story",)),
    )
    custom = registry(context, {prep.id: prep, scoped.id: scoped})
    edge = edge.model_copy(update={"prepare": (prep.id,), "guards": (scoped.id,)})
    extra = ".aitm/stories/000/2/events.jsonl"
    monkeypatch.setattr(
        aggregation, "delivery_evidence_paths", Mock(return_value=(extra,))
    )
    guard = Mock(return_value=GuardDecision("blocked", "missing-child-scope"))
    request = replace(context, registry=custom, guard=guard)
    reads, _, _, guards, generation, binding = _facts(request, edge, lifecycle)
    assert [item.path for item in reads] == [PATH, extra]
    assert [item.guard for item in guards] == [PICKUP]
    assert generation is None and binding is None
    guard.assert_called_once()
    snapshot, _, raw, state, _, _ = _evaluation_input(request)
    _, digest, observation, guards, _, _ = _facts(request, edge, lifecycle)
    operation, outcome, reason = machine._make_operation(
        request,
        edge,
        state,
        lifecycle,
        raw,
        reads,
        digest,
        observation,
        guards,
        None,
        None,
    )
    assert snapshot == request.backend.snapshot()
    assert operation is None and outcome == LocalOutcome.REFUSED
    assert reason == "The exact accepted aggregate child scope is required."


@pytest.mark.parametrize("qualified", [False, True])
def test_spike_gate_uses_exact_deliverable_binding_without_implementation_port(
    context, qualified
):
    _, _, _, _, lifecycle, _ = _evaluation_input(context)
    lifecycle = lifecycle.model_copy(update={"kind": "spike"})
    binding = Binding(
        identity=context.owner.binding,
        generation=context.owner.generation,
        anchor=StoreAnchor(
            store_uuid="fixture",
            code_default_ref="refs/heads/trunk",
            planning_ref="refs/heads/planning",
            planning_remote=None,
            root_commit="a" * 40,
        ),
        scope=StoryRef(story=1),
        purpose=BindingPurpose.DELIVERABLE,
        session="fixture-session",
        worktree="/fixture",
        git_directory="/fixture/.git",
        planning=SOURCE,
        paths=(),
        attempt="prepared",
        source=SOURCE,
        active=qualified,
    )
    guard = Mock(return_value=GuardDecision("pass", "scope-current"))
    request = replace(context, source=SOURCE, deliverable_binding=binding, guard=guard)
    _, _, _, guards, _, observed = _facts(request, lifecycle=lifecycle)
    assert observed == (binding if qualified else None)
    assert next(item for item in guards if item.guard == BINDING).ok is qualified
    assert [call.args[0].identifier for call in guard.call_args_list] == [PICKUP]


def _attempts(closed=None, *, identity="prior-attempt"):
    started = AttemptStarted(
        attempt=identity,
        generation=1,
        plan_generation=1,
        source=SOURCE,
        binding="fixture-binding",
        allowance_millis=1000,
    )
    closures = (
        ()
        if closed is None
        else (
            AttemptClosed(
                attempt=identity,
                generation=1,
                from_clock="active",
                disposition=closed,
                reason="fixture",
            ),
        )
    )
    current = AttemptRecord(
        started=started,
        generation=1,
        binding="fixture-binding",
        allowance_millis=1000,
        closed=closed is not None,
        closures=closures,
    )
    return AttemptState(
        story_id=1, current_attempt=identity, attempts={identity: current}
    )


@pytest.mark.parametrize(
    ("case", "message"),
    [
        ("unsupported-operation", "configured edge operation"),
        ("active-attempt", "existing attempt"),
        ("plan-missing", "current plan and implementation binding"),
        ("used-attempt", "prepared attempt identity already exists"),
        ("stopped", "fresh accepted plan"),
        ("closed-unrelated", None),
    ],
)
def test_transition_operation_keeps_attempt_identity_and_stop_lineage(
    context, monkeypatch, case, message
):
    request = context
    snapshot, _, raw, state, lifecycle, edge = _evaluation_input(request)
    reads, digest, observation, _, _, _ = _facts(request)
    if case == "unsupported-operation":
        edge = edge.model_copy(update={"operation": "fixture.unavailable"})
    elif case != "plan-missing":
        identity = (
            f"{request.operation_id}:attempt"
            if case == "used-attempt"
            else "prior-attempt"
        )
        closed = {
            "used-attempt": "abandoned",
            "closed-unrelated": "abandoned",
            "stopped": "trip",
        }.get(case)
        state = replace(
            state,
            domains={**state.domains, "attempts": _attempts(closed, identity=identity)},
        )
        request = replace(request, mode="advisory")
        if case == "stopped":
            monkeypatch.setattr(trips, "facts", Mock(return_value=()))
    operation, outcome, reason = machine._make_operation(
        request, edge, state, lifecycle, raw, reads, digest, observation, (), None, None
    )
    if message is None:
        assert operation is not None and outcome == LocalOutcome.COMPLETED
    else:
        assert operation is None and message in reason
    assert request.backend.snapshot() == snapshot


@pytest.mark.parametrize(
    "action_kind", ["missing", "directive", "other-kind", "requested", "queued"]
)
def test_transition_queues_only_registered_applicable_queued_actions(
    context, action_kind
):
    identifier = "core.fixture.transition-action"
    slot = None
    if action_kind == "directive":
        slot = DirectiveRegistration(
            slot=CapabilitySlot(
                id=identifier, version=1, kind="directive", placements=("action",)
            ),
            markdown="fixture.md",
        )
    elif action_kind != "missing":
        slot = CapabilitySlot(
            id=identifier,
            version=1,
            kind="action",
            placements=("action",),
            execution="queued" if action_kind == "queued" else "requested",
            scope=CapabilityScope(
                story_kinds=("epic",) if action_kind == "other-kind" else ()
            ),
        )
    request = replace(
        context, mode="advisory", registry=registry(context, {identifier: slot})
    )
    _, _, raw, state, lifecycle, edge = _evaluation_input(request)
    profile = request.profile.model_copy(
        update={
            "states": tuple(
                entry.model_copy(update={"action": (identifier,)})
                if entry.id == edge.target
                else entry
                for entry in request.profile.states
            )
        }
    )
    request = replace(request, profile=profile)
    reads, digest, observation, _, _, _ = _facts(request)
    operation, outcome, reason = machine._make_operation(
        request, edge, state, lifecycle, raw, reads, digest, observation, (), None, None
    )
    if action_kind == "missing":
        assert operation is None and outcome == LocalOutcome.UNAVAILABLE
        assert reason == f"action unavailable: {identifier}"
    else:
        expected = (
            (f"{request.operation_id}:action:{identifier}",)
            if action_kind == "queued"
            else ()
        )
        assert operation.pending_actions == expected
        assert outcome == LocalOutcome.COMPLETED


@pytest.mark.parametrize(
    "case",
    ["no-transaction", "not-recorded", "pending", "advisory", "enforce", "no-trip"],
)
def test_installed_preflight_gates_transition_after_exact_stop_publication(
    context, monkeypatch, case
):
    snapshot, path, raw, state, lifecycle, _ = _evaluation_input(context)
    attempts = _attempts()
    state = replace(state, domains={**state.domains, "attempts": attempts})
    monkeypatch.setattr(
        machine, "_read", Mock(return_value=(path, raw, state, lifecycle))
    )
    repository, ports = object(), services.ServicePorts()
    backend = SimpleNamespace(
        repository=repository, _ports=ports, snapshot=lambda: snapshot
    )
    finding = SimpleNamespace(
        cause=None if case == "no-trip" else "stop required",
        preflight=SimpleNamespace(outcome=PreflightOutcome.PASSED),
    )
    observe = Mock(return_value=(finding, object()))
    stop = object()
    record = Mock(return_value=stop)
    monkeypatch.setattr(services, "installed_attempt_observation", observe)
    monkeypatch.setattr(trips, "record_trip", record)
    result = CommandResult(
        operation_id=context.operation_id,
        local=LocalOutcome.REFUSED
        if case == "not-recorded"
        else LocalOutcome.COMPLETED,
        publication=PublicationOutcome.PENDING
        if case == "pending"
        else PublicationOutcome.NOT_APPLICABLE,
    )
    transact = (
        None
        if case == "no-transaction"
        else Mock(return_value=OperationResult(result, snapshot))
    )
    request = replace(
        context,
        mode="advisory" if case == "advisory" else "enforce",
        backend=backend,
        transact=transact,
    )
    observed = machine.preflight_transition(
        request, services.INSTALLED_ATTEMPT_PREFLIGHT
    )
    if case in ("not-recorded", "pending"):
        assert observed == result
    elif case == "no-transaction":
        assert observed.local == LocalOutcome.UNAVAILABLE
    elif case == "enforce":
        assert observed.local == LocalOutcome.REFUSED and observed.evidence == (
            "stop required",
        )
    else:
        assert observed is None
    assert observe.call_args.args[0] is repository
    assert record.call_count == (case != "no-trip")
    if transact is not None:
        assert transact.call_count == (case != "no-trip")


@pytest.mark.parametrize("changes_edge", [False, True])
def test_transition_conflict_retry_does_not_switch_edges_or_retry_forever(
    context, monkeypatch, changes_edge
):
    snapshot, _, _, _, _, edge = _evaluation_input(context)
    other = edge.model_copy(update={"target": "another"})
    operation = object()
    selected = [edge, other] if changes_edge else [edge] * 3
    details = machine.TransitionExplanation(
        snapshot, source=edge.source, target=edge.target
    )
    evaluate = Mock(
        side_effect=[machine._Evaluation(details, item, operation) for item in selected]
    )
    monkeypatch.setattr(machine, "_evaluate", evaluate)
    conflict = CommandResult(
        operation_id=context.operation_id, local=LocalOutcome.CONFLICT
    )
    commit = Mock(return_value=OperationResult(conflict, snapshot))
    result = machine.transition(replace(context, transact=commit))
    assert result.command.local == LocalOutcome.CONFLICT
    assert commit.call_count == (1 if changes_edge else 3)
    assert result.reason == ("selected edge changed" if changes_edge else None)
