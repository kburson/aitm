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
