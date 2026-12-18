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


def test_action_adapter_requires_installed_owner_and_version():
    from types import SimpleNamespace

    from aitm_core.machine.actions import PROJECTION

    configured = policy()
    configured.routing = SimpleNamespace(issuer=SimpleNamespace(backlog="external"))
    registry = load_extensions(configured, (), builtins=(PROJECTION,))
    with pytest.raises(ValueError, match="owner is unavailable"):
        pending_scope(registry, ACTION, "reason", None, OBSERVATION)
    retained = pending_scope(registry, PROJECTION, "reason", None, OBSERVATION)
    assert _adapter(retained, configured, registry, ServicePorts()) is None
    invalid = retained.model_copy(update={"owner_version": "99"})
    assert _adapter(invalid, configured, registry, ServicePorts()) is None


def test_action_qualification_requires_current_verified_planning(monkeypatch):
    from types import SimpleNamespace as NS
    from unittest.mock import Mock

    from aitm_core.machine import actions
    from aitm_core.models.common import LocalOutcome
    from aitm_core.store.backend import Snapshot
    from aitm_core.store.continuity import ContinuityStatus
    from aitm_core.store.fetch import Freshness

    tip = Snapshot("store", "planning", "tree")
    installation = NS(
        repository=NS(tip=lambda: tip), store=NS(planning_remote="origin")
    )
    runner = actions.ActionRunner(installation, 16, ServicePorts())
    authority = NS(
        outcome=LocalOutcome.COMPLETED,
        policy=object(),
        views=NS(
            shared=NS(status=ContinuityStatus.VERIFIED, valid_tip=tip.revision),
            code_freshness=Freshness.FRESH,
            planning=NS(observed_commit=tip.revision),
        ),
    )
    preflight = Mock(return_value=authority)
    monkeypatch.setattr(actions, "preflight_policy", preflight)
    assert runner._qualified() == (tip, authority.policy)
    authority.views.shared.valid_tip = "old"
    assert runner._qualified() is None
    preflight.assert_called_with(installation, ports=runner.ports)


def test_action_batch_refuses_foreign_and_unpublished_scopes(
    replay_context, monkeypatch
):
    from unittest.mock import Mock

    from aitm_core.machine.actions import ActionRunner
    from aitm_core.models.evidence import ActionFailed

    context, retained, key, build = replay_context
    runner = build(never_reconcile)
    runner.installation.repository = Mock()
    runner.installation.repository.tip.return_value = context.snapshot
    assert (
        "another planning store"
        in runner.run_pending(replace(context.snapshot, store="other"))[0].evidence[0]
    )
    context.admitted = False
    assert (
        "verified planning history"
        in runner.run_pending(context.snapshot)[0].evidence[0]
    )

    failed = ActionFailed(
        **retained.model_dump(), outcome="uncertain", proof_refs=("provider:uncertain",)
    )
    context.record = replace(context.record, results={"ledger-result": failed})
    recover = Mock(return_value=True)
    retry = Mock(return_value=object())
    monkeypatch.setattr(ActionRunner, "_recover_result", recover)
    monkeypatch.setattr(ActionRunner, "retry_action", retry)
    assert runner.run_pending(context.snapshot) == (retry.return_value,)
    recover.assert_called_once_with(context.snapshot, key)
    retry.assert_called_once_with(key)

    monkeypatch.setattr(
        ActionRunner,
        "_qualified",
        Mock(return_value=(replace(context.snapshot, store="foreign"), object())),
    )
    assert (
        "another planning store" in runner.run_pending(context.snapshot)[0].evidence[0]
    )


@pytest.mark.parametrize(
    "outcome, local",
    [("blocked", "refused"), ("unavailable", "unavailable")],
)
def test_action_replay_stops_before_provider_on_preflight_denial(
    replay_context,
    monkeypatch,
    outcome,
    local,
):
    from aitm_core.machine import actions
    from aitm_core.models.operations import PreflightOutcome, PreflightResult

    _, _, key, runner = replay_context
    decision = PreflightResult(
        outcome=PreflightOutcome(outcome), reason="current authority absent"
    )
    monkeypatch.setattr(actions, "_preflight", lambda *_: decision)
    answer = runner(never_reconcile).retry_action(key)
    assert answer.local == local
    assert answer.evidence == ("current authority absent",)


def test_action_replay_checks_incarnation_and_installed_adapter(
    replay_context, monkeypatch
):
    from aitm_core.machine import actions

    _, _, key, runner = replay_context
    monkeypatch.setattr(actions, "_current", lambda *_: False)
    answer = runner(never_reconcile).retry_action(key)
    assert "incarnation has changed" in answer.evidence[0]
    monkeypatch.setattr(actions, "_current", lambda *_: True)
    monkeypatch.setattr(actions, "_adapter", lambda *_: None)
    answer = runner(never_reconcile).retry_action(key)
    assert "replay-safe adapter is unavailable" in answer.evidence[0]


@pytest.mark.parametrize(
    "state",
    ["local", "missing", "wrong-content", "no-receipt", "conflict", "published"],
)
def test_action_result_publication_replays_only_retained_facts(
    replay_context, monkeypatch, state
):
    from types import SimpleNamespace as NS
    from unittest.mock import Mock

    from aitm_core.machine import actions
    from aitm_core.models.evidence import ActionCompleted

    context, retained, key, build = replay_context
    runner = build(never_reconcile)
    runner.installation.store.planning_remote = None if state == "local" else "origin"
    completed = ActionCompleted(
        **retained.model_dump(), outcome="completed", proof_refs=("provider:observed",)
    )
    if state != "missing":
        context.record = replace(context.record, results={"ledger-result": completed})
    publication = Mock()
    publication.request.return_value = NS(
        intent=NS(
            kind="core.action.result",
            version=1,
            payload=b"mismatch"
            if state == "wrong-content"
            else completed.model_dump_json().encode(),
        )
    )
    publication.record.return_value = None if state == "no-receipt" else object()
    publication.publish.return_value = NS(status=actions.PublicationStatus.PUBLISHED)
    if state == "conflict":
        publication.request.side_effect = actions.ReplayConflict("another operation")
    monkeypatch.setattr(actions, "Publisher", Mock(return_value=publication))
    assert runner._recover_result(context.snapshot, key) is (state == "published")
    if state == "published":
        publication.publish.assert_called_once_with("ledger-result")
    else:
        publication.publish.assert_not_called()


def test_action_current_scope_rejects_terminal_or_completed_attempt(monkeypatch):
    from types import SimpleNamespace

    from aitm_core.machine import actions

    configured = policy("board-provider")
    registry = load_extensions(configured, (BOARD,))
    active = OBSERVATION.model_copy(update={"terminal": False})
    scope = pending_scope(registry, ACTION, "transition", "attempt-16", active)
    state = SimpleNamespace(workflow_state=OBSERVATION)
    request = SimpleNamespace(scope=scope, state=state)
    assert not actions._current(request, None, b"")
    state.workflow_state = active
    attempt = SimpleNamespace(
        started=SimpleNamespace(attempt="attempt-16"), closed=False
    )
    monkeypatch.setattr(actions, "current_attempt", lambda _: attempt)
    assert actions._current(request, None, b"")
    attempt.closed = True
    assert not actions._current(request, None, b"")
    assert actions._terminal_incarnation(b"") is None


def test_guarded_terminal_action_only_audits(monkeypatch):
    from types import SimpleNamespace as NS

    from aitm_core.machine import actions

    configured = policy()
    configured.routing = NS(
        issuer=NS(backlog="github"),
        store=NS(store_uuid="store"),
        code_repository="repo",
    )
    configured.source = NS(path="aitm.user.toml")
    installed = load_extensions(configured, (), builtins=(actions.PROJECTION,))
    scope = pending_scope(installed, actions.PROJECTION, "close-16", None, OBSERVATION)
    registry = NS(
        resolve=installed.resolve,
        extension_status=lambda provider: NS(
            registration=NS(backlog_factory=lambda: "reader")
        ),
        ordered=(),
    )
    request = NS(story=16, scope=scope)
    calls = []

    def audit(*args):
        calls.append(args)
        return len(calls) == 1

    monkeypatch.setattr(actions, "terminal_audit", audit)
    adapter = _adapter(scope, configured, registry, ServicePorts())
    assert adapter(request).proof_refs == ("projection:verified-readback",)
    with pytest.raises(OSError):
        adapter(request)
    assert calls == [("reader", 16, "store", "repo", "close-16")] * 2
    configured.source.path = ".aitm.toml"
    assert _adapter(scope, configured, registry, ServicePorts()) is None
