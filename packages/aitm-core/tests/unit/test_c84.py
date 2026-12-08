"""The exact parent slot orders dependent effects before retirement."""

from unittest.mock import Mock

import pytest

from aitm_core.managed.claims import Custody, EffectProof
from aitm_core.managed.incarnations import ManagedAuthority, ManagedConflict
from aitm_core.managed.retirement_fence import (
    Dependent,
    DependentResolution,
    HostControlProof,
    ParentResource,
    RetirementAuthority,
)
from aitm_core.models.config import DeliveryTarget
from aitm_core.store.publication import Publisher
from tests.unit.test_c20_workflow import boundary as boundary
from tests.unit.test_c81 import CUSTODY, KEY, PROPOSAL

TERMINAL = Custody(kind="terminal", principal="cleanup", generation=2)
CHILD = Custody(
    kind="session", principal="child", generation=1, attempt="child-attempt"
)
PARENT = ParentResource(
    source=PROPOSAL.source, incarnation=PROPOSAL.identity, head=PROPOSAL.source_head
)
DESTINATION = ParentResource(
    source=DeliveryTarget(repository=KEY.repository, ref="refs/heads/destination"),
    incarnation="destination",
    head="e" * 40,
)


@pytest.fixture
def authorities(boundary):
    def build(identity):
        return RetirementAuthority(
            ManagedAuthority(identity.installation, lambda *_: True),
            authorize=lambda _action, _parent, custody, _dependent, _policy: (
                custody in (CHILD, TERMINAL)
            ),
            observe_head=lambda _parent: PROPOSAL.source_head,
        )

    left, right = build(boundary.sender), build(boundary.observer)
    left.managed.reserve(PROPOSAL, CUSTODY)
    left.managed.rebind(KEY, CUSTODY, TERMINAL)
    return left, right, lambda: build(boundary.cold())


def dependent(route="provision"):
    return Dependent(
        story=235,
        resource="child-incarnation",
        operation=f"child-{route}",
        route=route,
        pull_request=None if route == "provision" else "PR-4",
    )


def control(fence):
    return HostControlProof(
        fence=fence,
        evidence="host-controls-now",
        routes=(
            "automatic-deletion",
            "manual-deletion",
            "provider-deletion",
            "host-base-change",
            "host-closure",
        ),
        deletion="expected-oid",
    )


@pytest.mark.parametrize("route", ["provision", "reparent", "retarget"])
def test_fence_winner_rejects_later_admission_at_same_head(
    authorities, monkeypatch, route
):
    left, right, cold = authorities
    upstream = Publisher._push
    competing = []

    def interleave(publisher, candidate, expected):
        if publisher.repository is left.managed.repo and not competing:
            competing.append(right.begin_retirement(KEY, PARENT, TERMINAL))
        return upstream(publisher, candidate, expected)

    monkeypatch.setattr(Publisher, "_push", interleave)
    with pytest.raises(ManagedConflict):
        left.admit(KEY, PARENT, dependent(route), CHILD)
    assert len(competing) == 1
    with pytest.raises(ManagedConflict):
        cold().admit(KEY, PARENT, dependent(route), CHILD)
    assert (
        cold()
        .readiness(KEY, PARENT, TERMINAL, control(competing[0]), lambda *_: True)
        .status
        == "ready"
    )


@pytest.mark.parametrize("route", ["provision", "reparent", "retarget"])
def test_admission_winner_holds_cleanup_after_restart_at_same_head(
    authorities, monkeypatch, route
):
    left, right, cold = authorities
    upstream = Publisher._push
    item = dependent(route)
    competing = []

    def interleave(publisher, candidate, expected):
        if publisher.repository is left.managed.repo and not competing:
            competing.append(right.admit(KEY, PARENT, item, CHILD))
        return upstream(publisher, candidate, expected)

    monkeypatch.setattr(Publisher, "_push", interleave)
    with pytest.raises(ManagedConflict):
        left.begin_retirement(KEY, PARENT, TERMINAL)
    assert len(competing) == 1
    restarted = cold()
    fence = restarted.begin_retirement(KEY, PARENT, TERMINAL)
    pins = restarted.admission_preconditions(KEY, PARENT, item, CHILD)
    assert len(pins) == 2
    assert {pin.digest is None for pin in pins} == {True, False}
    result = restarted.readiness(KEY, PARENT, TERMINAL, control(fence), lambda *_: True)
    assert result.status == "held" and result.reason == "dependents-unresolved"
    assert result.dependents == (item,)


def test_ambiguous_migration_keeps_old_parent_until_verified_retarget(authorities):
    left, right, cold = authorities
    item = dependent("retarget")
    left.admit(KEY, PARENT, item, CHILD)
    fence = right.begin_retirement(KEY, PARENT, TERMINAL)
    proof = DependentResolution(
        parent=PARENT,
        dependent=item,
        kind="governed-retarget",
        destination=DESTINATION,
        evidence="candidate-retarget",
    )

    def verify_after_excluding_new_writes(_admission, _proof):
        with pytest.raises(ManagedConflict):
            left.admission_preconditions(KEY, PARENT, item, CHILD)
        return False

    with pytest.raises(ManagedConflict):
        right.resolve(
            KEY, PARENT, item, CHILD, proof, verify_after_excluding_new_writes
        )
    assert (
        cold().readiness(KEY, PARENT, TERMINAL, control(fence), lambda *_: True).reason
        == "dependents-unresolved"
    )
    assert (
        right.resolve(KEY, PARENT, item, CHILD, proof, lambda *_: True).resolution
        == proof
    )
    assert (
        cold().readiness(KEY, PARENT, TERMINAL, control(fence), lambda *_: True).status
        == "ready"
    )


def test_uncontrolled_host_routes_and_stale_parent_hold(authorities):
    left, right, cold = authorities
    foreign = PARENT.model_copy(update={"incarnation": "foreign"})
    with pytest.raises(ManagedConflict):
        left.admit(KEY, foreign, dependent(), CHILD)
    fence = left.begin_retirement(KEY, PARENT, TERMINAL)
    incomplete = control(fence).model_copy(update={"routes": ("host-closure",)})
    provider = Mock(return_value=True)
    assert (
        right.readiness(KEY, PARENT, TERMINAL, incomplete, provider).reason
        == "host-control-unverified"
    )
    provider.assert_not_called()
    assert (
        right.readiness(KEY, PARENT, TERMINAL, control(fence), lambda *_: False).reason
        == "host-control-unverified"
    )
    restarted = cold()
    restarted.observe_head = lambda _parent: "f" * 40
    assert (
        restarted.readiness(KEY, PARENT, TERMINAL, control(fence), provider).reason
        == "parent-unverified"
    )
    provider.assert_not_called()


def test_parent_revision_pin_prevents_outdated_child_dispatch(authorities):
    left, right, _ = authorities
    item = dependent()
    left.admit(KEY, PARENT, item, CHILD)
    child = PROPOSAL.model_copy(
        update={
            "key": KEY.model_copy(update={"story": item.story}),
            "identity": item.resource,
            "source": DeliveryTarget(repository=KEY.repository, ref="refs/heads/child"),
            "target": PARENT.source,
            "target_incarnation": PARENT.incarnation,
            "target_base": PARENT.head,
        }
    )
    left.managed.reserve(child, CUSTODY)
    left.managed.prepare(child.key, CUSTODY, "branch")
    pins = left.admission_preconditions(KEY, PARENT, item, CHILD)
    right.begin_retirement(KEY, PARENT, TERMINAL)
    dispatch = Mock()
    with pytest.raises(ManagedConflict):
        left.managed.dispatch(
            child.key, CUSTODY, "branch", dispatch, preconditions=pins
        )
    dispatch.assert_not_called()
    renewed = left.admission_preconditions(KEY, PARENT, item, CHILD)
    assert renewed != pins
    left.managed.dispatch(child.key, CUSTODY, "branch", dispatch, preconditions=renewed)
    dispatch.assert_called_once()


def test_parent_send_remains_pending_until_attributed_after_terminal_fence(boundary):
    managed = ManagedAuthority(boundary.sender.installation, lambda *_: True)
    service = RetirementAuthority(managed, lambda *_: True, lambda _: PARENT.head)
    managed.reserve(PROPOSAL, CUSTODY)
    managed.prepare(KEY, CUSTODY, "branch")
    managed.dispatch(KEY, CUSTODY, "branch", Mock())
    sent = managed.read(KEY).branch
    managed.rebind(KEY, CUSTODY, TERMINAL)
    fence = service.begin_retirement(KEY, PARENT, TERMINAL)
    qualify = Mock(return_value=True)
    assert (
        service.readiness(KEY, PARENT, TERMINAL, control(fence), qualify).reason
        == "effects-unresolved"
    )
    qualify.assert_not_called()
    adopted = EffectProof(
        claim=sent.identity,
        dispatch=sent.dispatch,
        kind="adopted",
        evidence="exact-managed-source-ownership",
        result=PARENT.source.ref,
        receipt_digest="e" * 64,
    )
    managed.reconcile(KEY, TERMINAL, "branch", adopted, lambda *_: True)
    assert (
        service.readiness(KEY, PARENT, TERMINAL, control(fence), qualify).status
        == "ready"
    )


def test_terminal_dependent_evidence_cannot_clear_another_operation(authorities):
    left, right, cold = authorities
    child, another = dependent(), dependent("retarget")
    left.admit(KEY, PARENT, child, CHILD)
    left.admit(KEY, PARENT, another, CHILD)
    fence = right.begin_retirement(KEY, PARENT, TERMINAL)
    proof = DependentResolution(
        parent=PARENT, dependent=child, kind="terminal", evidence="qualified-close"
    )
    verify = Mock(return_value=True)
    with pytest.raises(ManagedConflict):
        right.resolve(KEY, PARENT, another, CHILD, proof, verify)
    verify.assert_not_called()
    right.resolve(KEY, PARENT, child, CHILD, proof, verify)
    state = cold().readiness(KEY, PARENT, TERMINAL, control(fence), lambda *_: True)
    assert state.dependents == (another,)
