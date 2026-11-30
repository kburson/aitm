"""Verify exact resident action authority without any provider calls."""

from dataclasses import replace

import pytest

from aitm_core.ext.registry import load_extensions
from aitm_core.machine.actions import ActionAdapter, _adapter, pending_scope
from aitm_core.models.lifecycle import WorkflowObservation
from aitm_core.services import ServicePorts
from tests.unit.test_c13 import extension, policy, slot

OBSERVATION = WorkflowObservation(
    workflow_id="core",
    revision="c" * 64,
    state_id="done",
    label="Done",
    terminal=True,
)
ACTION = slot(
    "board.project",
    version=2,
    kind="action",
    placements=("action",),
    execution="queued",
)
BOARD = extension("board-provider", namespace="board", capabilities=(ACTION,))


def never_reconcile(request):
    pytest.fail("Registry qualification must not call the provider")


def test_pending_scope_pins_extension_release_and_capability_version_separately():
    registry = load_extensions(policy("board-provider"), (BOARD,))
    scope = pending_scope(registry, ACTION, "close-16", "attempt-16", OBSERVATION)
    assert scope.model_dump() == {
        "origin_operation": "close-16",
        "owner": "board-provider",
        "owner_version": "0.1.0",
        "action_id": "board.project",
        "target_version": 2,
        "attempt": "attempt-16",
        "workflow": OBSERVATION.model_dump(),
    }


@pytest.mark.parametrize(
    ("enabled", "installed", "change", "replay", "qualifies"),
    [
        (("board-provider",), (BOARD,), {}, "monotonic", True),
        (("board-provider",), (BOARD,), {}, "fenced", True),
        ((), (BOARD,), {}, "fenced", False),
        (("board-provider",), (), {}, "fenced", False),
        (("board-provider",), (BOARD,), {"target_version": 3}, "fenced", False),
        (("board-provider",), (BOARD,), {"owner_version": "0.2.0"}, "fenced", False),
        (("board-provider",), (BOARD,), {"owner": "different"}, "fenced", False),
        (("board-provider",), (BOARD,), {}, "unchecked", False),
    ],
)
def test_replay_requires_enabled_exact_version_and_proven_adapter_contract(
    enabled, installed, change, replay, qualifies
):
    registry = load_extensions(policy(*enabled), installed)
    seed = load_extensions(policy("board-provider"), (BOARD,))
    scope = pending_scope(seed, ACTION, "close-16", None, OBSERVATION)
    adapter = ActionAdapter(
        "board-provider", "0.1.0", "board.project", 2, replay, never_reconcile
    )
    ports = ServicePorts(resident_actions=(adapter,))
    assert (
        _adapter(scope.model_copy(update=change), policy(*enabled), registry, ports)
        is never_reconcile
    ) is qualifies


def test_ambiguous_replay_registration_fails_closed():
    configured = policy("board-provider")
    registry = load_extensions(configured, (BOARD,))
    scope = pending_scope(registry, ACTION, "close-16", None, OBSERVATION)
    adapter = ActionAdapter(
        "board-provider", "0.1.0", "board.project", 2, "fenced", never_reconcile
    )
    ports = ServicePorts(
        resident_actions=(adapter, replace(adapter, replay="monotonic"))
    )
    assert _adapter(scope, configured, registry, ports) is None


@pytest.fixture
def replay_context(monkeypatch):
    from types import SimpleNamespace

    from aitm_core.events import core_reducers, fold
    from aitm_core.machine.actions import ActionKey, ActionRunner
    from aitm_core.reducers.evidence import ActionRecord, EvidenceState
    from aitm_core.store.backend import Snapshot
    from tests.unit.test_c15 import graduated

    configured = policy("board-provider")
    configured.source = SimpleNamespace(digest="a" * 64)
    registry = load_extensions(configured, (BOARD,))
    retained = pending_scope(
        registry,
        ACTION,
        "op-16",
        None,
        OBSERVATION.model_copy(update={"terminal": False}),
    )
    key = ActionKey.retained(16, retained)
    context = SimpleNamespace(
        admitted=True,
        snapshot=Snapshot("store", "planning-one", "tree-one"),
        raw=graduated(),
        record=ActionRecord(retained),
        result=None,
    )

    def read(self, snapshot):
        state = fold((context.raw,), core_reducers())
        state = replace(
            state,
            domains={
                **state.domains,
                "evidence": EvidenceState(
                    story_id=16, actions={retained.key: context.record}
                ),
            },
        )
        return context.raw, state

    def record(self, snapshot, state, operation, outcome):
        from aitm_core.models.common import CommandResult, LocalOutcome

        context.result = outcome
        context.record = replace(
            context.record,
            results={**context.record.results, operation.operation_id: outcome},
        )
        return CommandResult(
            operation_id=operation.operation_id,
            local=LocalOutcome.COMPLETED
            if outcome.outcome == "completed"
            else LocalOutcome.UNAVAILABLE,
        )

    def runner(reconcile):
        return ActionRunner(
            SimpleNamespace(store=SimpleNamespace(planning_remote=None)),
            16,
            ServicePorts(
                extension_declarations=(BOARD,),
                resident_actions=(
                    ActionAdapter(
                        "board-provider",
                        "0.1.0",
                        "board.project",
                        2,
                        "fenced",
                        reconcile,
                    ),
                ),
            ),
        )

    monkeypatch.setattr(
        ActionRunner,
        "_qualified",
        lambda self: (context.snapshot, configured) if context.admitted else None,
    )
    monkeypatch.setattr(ActionRunner, "_read", read)
    monkeypatch.setattr(ActionRunner, "_record", record)
    return context, retained, key, runner


def test_unpublished_action_cannot_dispatch(replay_context):
    context, _, key, runner = replay_context
    context.admitted = False
    assert runner(never_reconcile).retry_action(key).local == "unavailable"
    assert context.result is None


@pytest.mark.parametrize(
    "change",
    [
        {"origin_operation": "other"},
        {"owner": "other"},
        {"owner_version": "other"},
        {"story": 17},
    ],
)
def test_cli_key_cannot_alias_a_different_retained_action(replay_context, change):
    context, _, key, runner = replay_context
    assert (
        runner(never_reconcile).retry_action(replace(key, **change)).local == "refused"
    )
    assert context.result is None


def test_lost_acknowledgement_reconciles_same_key_against_latest_state(replay_context):
    from aitm_core.models.evidence import ActionCompleted

    context, retained, key, runner = replay_context
    applied = {}
    dispatches = []

    def reconcile(request):
        dispatches.append(request)
        if request.scope.key not in applied:
            applied[request.scope.key] = "provider:one-effect"
            raise OSError("simulated loss after apply")
        return ActionCompleted(
            **request.scope.model_dump(),
            outcome="completed",
            proof_refs=(applied[request.scope.key],),
        )

    assert runner(reconcile).retry_action(key).local == "unavailable"
    assert context.result.outcome == "uncertain"
    context.snapshot = replace(context.snapshot, revision="planning-two")
    assert runner(reconcile).retry_action(key).local == "completed"
    assert runner(never_reconcile).retry_action(key).local == "completed"
    assert len(applied) == 1
    assert [row.scope for row in dispatches] == [retained, retained]
    assert [row.frontier.revision for row in dispatches] == [
        "planning-one",
        "planning-two",
    ]
    assert dispatches[1].previous.outcome == "uncertain"


def test_provider_result_cannot_substitute_a_different_scope(replay_context):
    from aitm_core.models.evidence import ActionCompleted

    context, retained, key, runner = replay_context
    substitute = ActionCompleted(
        **retained.model_copy(update={"owner_version": "0.2.0"}).model_dump(),
        outcome="completed",
        proof_refs=("provider:wrong-version",),
    )
    assert runner(lambda _: substitute).retry_action(key).local == "unavailable"
    assert context.result is None


def test_advancing_planning_during_replay_prevents_stale_completion(replay_context):
    from aitm_core.models.evidence import ActionCompleted

    context, retained, key, runner = replay_context

    def advance(_):
        context.snapshot = replace(context.snapshot, revision="planning-two")
        return ActionCompleted(
            **retained.model_dump(),
            outcome="completed",
            proof_refs=("provider:observed",),
        )

    assert runner(advance).retry_action(key).local == "conflict"
    assert context.result is None
