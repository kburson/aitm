from types import SimpleNamespace as Namespace

import pytest

from aitm_core import deliverables
from aitm_core.cli import lifecycle
from aitm_core.machine import transitions
from aitm_core.machine.guards import BUILTIN_GUARDS, SPIKE_REGISTRATION, GuardDecision
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.store.backend import OperationResult
from tests.support.workspace_publication import (
    workspace_publication as workspace_publication,
)
from tests.unit.test_spike_binding_workflow import (
    _credentials,
    _develop,
)
from tests.unit.test_spike_binding_workflow import (
    ready_spike as ready_spike,
)
from tests.unit.test_spike_binding_workflow import (
    spike_workspace as spike_workspace,
)


def test_registration_capability_is_scoped_to_spike_develop_exit():
    slots = [
        slot for slot in BUILTIN_GUARDS if slot.id == "core.dev.deliverable-registered"
    ]
    assert len(slots) == 1
    (slot,) = slots
    assert slot.version == 1
    assert slot.placements == ("onExit",)
    assert slot.scope.story_kinds == ("spike",)
    assert slot.scope.state_ids == ("dev",)


@pytest.mark.parametrize("legacy", [False, True])
def test_invalid_spike_test_placement_is_structural_even_in_advisory(
    monkeypatch, legacy
):
    develop = Namespace(id="dev", on_exit=(SPIKE_REGISTRATION,) if legacy else ())
    test = Namespace(
        id="test", on_enter=(HOSTED_DELIVERY.candidate_guard,) if legacy else ()
    )
    edge = Namespace(
        kind="normal",
        source="dev",
        target="test",
        prepare=(),
        guards=(),
        operation=None,
    )
    life = Namespace(
        kind="spike",
        workflow_state=Namespace(
            state_id="dev", workflow_id="workflow", revision="pin"
        ),
    )
    request = Namespace(
        profile=Namespace(
            id="workflow", source=Namespace(digest="pin"), states=(develop, test)
        ),
        registry=None,
        contract=HOSTED_DELIVERY,
        mode="advisory",
    )
    monkeypatch.setattr(transitions, "_read", lambda *_: ("story", b"", object(), life))
    monkeypatch.setattr(
        transitions, "validate_profile", lambda *_: Namespace(valid=True)
    )
    monkeypatch.setattr(transitions, "_find_edge", lambda *_: edge)
    denied = transitions._evaluate(request, object()).details
    assert (denied.outcome, denied.reason) == (
        LocalOutcome.INTEGRITY_ERROR,
        "spike-test-registration-guard-required",
    )


def test_installed_dispatch_reloads_current_spike_holder_for_registration_guard(
    ready_spike, monkeypatch
):
    fixture, holder, _, _ = ready_spike
    _develop(ready_spike)
    called = []

    def evaluator(call, installation, binding, checked):
        called.append(
            (
                call.identifier,
                installation,
                binding.identity,
                checked.policy is not None,
            )
        )
        return GuardDecision("pass", "registration-checked")

    def transition(request):
        observed = request.guard(Namespace(identifier=SPIKE_REGISTRATION))
        return OperationResult(
            CommandResult(
                operation_id=request.operation_id,
                local=LocalOutcome.COMPLETED
                if observed.status == "pass"
                else LocalOutcome.REFUSED,
            ),
            fixture.repo.tip(),
        )

    monkeypatch.setattr(lifecycle, "evaluate_registration_guard", evaluator)
    monkeypatch.setattr(lifecycle, "transition", transition)
    command = fixture.cli(fixture.repo.root, "promote", "16", *_credentials(holder))
    assert command["local"] == "completed"
    assert called == [(SPIKE_REGISTRATION, fixture.installation, holder.identity, True)]


@pytest.mark.parametrize(
    "target,expected", [("test", "pass"), ("review", "unavailable")]
)
def test_registration_guard_requires_literal_test_edge_and_pins_artifact(
    monkeypatch, target, expected
):
    call = Namespace(
        identifier=SPIKE_REGISTRATION,
        phase="onExit",
        story=Namespace(kind="spike"),
        snapshot=object(),
        edge=Namespace(kind="normal", source="dev", target=target),
    )
    monkeypatch.setattr(deliverables, "_observe", lambda *_: Namespace(reads=()))
    monkeypatch.setattr(
        deliverables,
        "_retained",
        lambda *_: (
            Namespace(
                path=".aitm/stories/000/16/attachments/report.txt", raw_digest="a" * 64
            ),
            None,
            b"artifact",
        ),
    )
    result = deliverables.evaluate_registration_guard(
        call, object(), object(), object()
    )
    assert result.status == expected
    if expected == "pass":
        assert result.reads[0].digest == "a" * 64


@pytest.mark.parametrize("fenced", [False, True])
def test_explain_uses_pinned_policy_admission_without_refresh(
    ready_spike, monkeypatch, fenced
):
    from dataclasses import replace
    from unittest.mock import Mock

    from aitm_core.cli import explanation
    from aitm_core.services import ServicePorts, preflight_policy
    from aitm_core.store import fetch
    from aitm_core.store.continuity import ContinuityStatus

    fixture, _, _, _ = ready_spike
    _develop(ready_spike)
    installation, repo = fixture.installation, fixture.repo
    checked = preflight_policy(installation)
    views = checked.views
    if fenced:
        views = views.model_copy(
            update={
                "shared": replace(
                    views.shared,
                    status=ContinuityStatus.QUARANTINED,
                    reason="held shared authority",
                ),
            }
        )
    expected = LocalOutcome.INTEGRITY_ERROR if fenced else LocalOutcome.COMPLETED
    live = preflight_policy(
        installation, ports=ServicePorts(policy_refresh=lambda _: views)
    )
    assert live.outcome == expected
    captured = []

    def qualify(call, selected, binding, pinned):
        assert selected is installation
        assert pinned.views is views
        assert pinned.policy == checked.policy
        assert pinned == live
        captured.append(pinned.outcome)
        return GuardDecision(
            "pass" if pinned.outcome == LocalOutcome.COMPLETED else "unavailable",
            "pinned-registration-authority",
        )

    def explain(request):
        decision = request.guard(Namespace(identifier=SPIKE_REGISTRATION))
        return transitions.TransitionExplanation(
            repo.tip(),
            "dev",
            "test",
            outcome=LocalOutcome.COMPLETED
            if decision.status == "pass"
            else LocalOutcome.UNAVAILABLE,
        )

    before = repo.tip()
    refresh = Mock(side_effect=AssertionError("Explain refreshed installed refs"))
    monkeypatch.setattr(fetch, "refresh_refs", refresh)
    monkeypatch.setattr(fetch, "cached_refs", refresh)
    monkeypatch.setattr(explanation, "evaluate_registration_guard", qualify)
    monkeypatch.setattr(explanation, "explain", explain)
    result, _ = explanation.explain_installed(
        "observe", 16, before, installation, views
    )
    assert captured == [expected]
    assert result.outcome == (
        LocalOutcome.UNAVAILABLE if fenced else LocalOutcome.COMPLETED
    )
    refresh.assert_not_called()
    assert repo.tip() == before


@pytest.mark.parametrize("at", ["apply", "authorization"])
def test_registered_artifact_drift_holds_installed_mutation(
    ready_spike, monkeypatch, at
):
    from hashlib import sha256
    from pathlib import Path
    from unittest.mock import Mock

    from aitm_core.models.evidence import GuardEvaluated
    from aitm_core.models.lifecycle import Deliverable
    from aitm_core.rules.trips import current_attempt
    from tests.unit.test_spike_binding_workflow import _append_at_active_clock, _read

    fixture, holder, path, policy = ready_spike
    repo = fixture.repo
    _develop(ready_spike)
    raw, story = _read(repo)
    artifact = Path(holder.worktree) / path
    authored = artifact.read_bytes()
    digest = sha256(authored).hexdigest()
    registered = Deliverable(
        deliverable_id="registered",
        path=path,
        raw_digest=digest,
        canonical_digest=digest,
        source_snapshot=holder.source.commit,
        attempt=holder.attempt,
    )
    _append_at_active_clock(
        fixture, policy, "registered", [("core.deliverable.added", registered, "add")]
    )
    raw, story = _read(repo)
    before = repo.tip()
    guard = GuardEvaluated(
        operation="test",
        read_set_digest="1" * 64,
        policy_digest=policy.source.digest,
        workflow=story.domains["lifecycle"].workflow_state,
        slot="onExit",
        guard=SPIKE_REGISTRATION,
        guard_version="1",
        ok=True,
        code="deliverable-registration-current",
        mode="enforce",
    )

    # The incumbent setup predates C45 Plan metadata. Bind its real committed
    # registration to an isolated qualified observation; keep real byte reads.
    monkeypatch.setattr(
        deliverables,
        "_observe",
        lambda installation, binding, checked, snapshot, raw: Namespace(
            installation=installation,
            binding=binding,
            snapshot=snapshot,
            raw=raw,
            state=story,
            source=holder.source,
            attempt=current_attempt(story),
            checks=(),
        ),
    )

    def transition(request):
        operation = Namespace(owner=request.owner, change=object(), guards=(guard,))
        if at == "apply":
            artifact.write_bytes(b"changed at apply")
        return request.transact(operation, before)

    def mutate(installation, operation, snapshot, *, ports):
        assert ports.write_authorization(operation.owner, operation.change).allowed
        artifact.write_bytes(b"changed at authorization")
        rejected = ports.write_authorization(operation.owner, operation.change)
        assert not rejected.allowed
        assert "live artifact differs" in rejected.reason
        return OperationResult(
            CommandResult(
                operation_id="held",
                local=LocalOutcome.REFUSED,
                evidence=(rejected.reason,),
            ),
            snapshot,
        )

    dispatch = Mock(side_effect=mutate)
    monkeypatch.setattr(lifecycle, "transition", transition)
    monkeypatch.setattr(lifecycle, "mutate", dispatch)
    result = fixture.cli(
        repo.root, "promote", "16", *_credentials(holder), "--target", "test"
    )
    assert result["local"] == ("conflict" if at == "apply" else "refused"), result[
        "evidence"
    ]
    assert "live artifact differs" in " ".join(result["evidence"])
    assert repo.tip() == before and _read(repo)[0] == raw
    assert dispatch.call_count == (0 if at == "apply" else 1)


@pytest.mark.parametrize("blocker", ["expansion", "clock"])
def test_exact_spike_observation_holds_when_attempt_cannot_certify(
    ready_spike, monkeypatch, blocker
):
    from unittest.mock import Mock

    from aitm_core.services import preflight_policy
    from aitm_core.store.workspace import Workspace
    from tests.unit.test_spike_binding_workflow import _read

    fixture, holder, _, _ = ready_spike
    _develop(ready_spike)
    repo = fixture.repo
    before = repo.tip()
    _, state = _read(repo)
    holder = Workspace(fixture.installation).require(
        holder.scope, holder.identity, holder.generation, holder.session
    )
    active = deliverables.current_attempt(state)
    observed = Namespace(
        started=active.started,
        closed=active.closed,
        source=active.source,
        plan_generation=active.plan_generation,
        clock_mode="review-stopped" if blocker == "clock" else active.clock_mode,
    )
    monkeypatch.setattr(deliverables, "current_attempt", lambda _: observed)
    expansion = Mock(return_value=23 if blocker == "expansion" else None)
    monkeypatch.setattr(deliverables, "expansion_child", expansion)
    foreign_source = Mock(
        side_effect=AssertionError("held attempt reached source observation")
    )
    monkeypatch.setattr(deliverables, "observe_deliverable_source", foreign_source)
    call = Namespace(
        identifier=SPIKE_REGISTRATION,
        phase="onExit",
        story=Namespace(kind="spike"),
        snapshot=before,
        edge=Namespace(kind="normal", source="dev", target="test"),
    )
    decision = deliverables.evaluate_registration_guard(
        call,
        fixture.installation,
        holder,
        preflight_policy(fixture.installation),
    )
    assert decision.status == "blocked"
    assert "open Spike attempt, holder and resolved expansion" in decision.reason
    if blocker == "expansion":
        expansion.assert_called_once_with(state, holder.attempt)
    else:
        with pytest.raises(
            deliverables.DeliverableOperationError, match="open Spike attempt"
        ) as held:
            deliverables.validate_deliverable(
                object(), (), binding=holder, installation=fixture.installation
            )
        assert held.value.command.local == LocalOutcome.REFUSED
        expansion.assert_not_called()
    foreign_source.assert_not_called()
    assert repo.tip() == before


@pytest.mark.parametrize(
    "kind,destination", [("story", "test"), ("epic", "test"), ("spike", "review")]
)
def test_registration_slot_is_not_required_on_other_configured_edges(
    monkeypatch, kind, destination
):
    from unittest.mock import Mock

    from aitm_core.services import UnavailablePort

    develop = Namespace(id="dev", on_exit=())
    target = Namespace(id=destination, on_enter=(HOSTED_DELIVERY.candidate_guard,))
    edge = Namespace(
        kind="normal",
        source="dev",
        target=destination,
        prepare=(),
        guards=(),
        operation=None,
    )
    life = Namespace(
        kind=kind,
        workflow_state=Namespace(
            state_id="dev", workflow_id="workflow", revision="pin"
        ),
    )
    request = Namespace(
        profile=Namespace(
            id="workflow", source=Namespace(digest="pin"), states=(develop, target)
        ),
        registry=None,
        contract=HOSTED_DELIVERY,
        mode="enforce",
    )
    state = Namespace(domains={})
    monkeypatch.setattr(transitions, "_read", lambda *_: ("story", b"", state, life))
    monkeypatch.setattr(
        transitions, "validate_profile", lambda *_: Namespace(valid=True)
    )
    monkeypatch.setattr(transitions, "_find_edge", lambda *_: edge)
    normal = Mock(side_effect=UnavailablePort("ordinary-guard-evaluation"))
    monkeypatch.setattr(transitions, "_facts", normal)
    details = transitions._evaluate(request, object()).details
    assert details.outcome == LocalOutcome.UNAVAILABLE
    assert "ordinary-guard-evaluation" in details.reason
    assert normal.call_args.args[3] is edge
    assert HOSTED_DELIVERY.candidate_guard in target.on_enter
