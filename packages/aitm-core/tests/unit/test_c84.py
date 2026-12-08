"""The exact parent slot orders dependent effects before retirement."""

from unittest.mock import Mock

import pytest

from aitm_core.managed.claims import Custody, EffectProof
from aitm_core.managed.incarnations import ManagedAuthority, ManagedConflict
from aitm_core.managed.retirement_fence import (
    Dependent,
    DependentAdmission,
    DependentResolution,
    HostControlProof,
    ParentBranchObservation,
    ParentResource,
    RetirementAuthority,
    RetirementState,
)
from aitm_core.models.common import LocalOutcome
from aitm_core.models.config import DeliveryTarget
from aitm_core.store.publication import Publisher
from aitm_core.store.validation import validate_history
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


def owned_branch(parent, receipt):
    return ParentBranchObservation(
        parent=parent,
        status="owned",
        claim=receipt.claim,
        dispatch=receipt.dispatch,
        receipt_digest=receipt.receipt_digest,
        evidence="current-host-owned-branch",
    )


def settle_parent_branch(managed):
    managed.reserve(PROPOSAL, CUSTODY)
    managed.prepare(KEY, CUSTODY, "branch")
    managed.dispatch(KEY, CUSTODY, "branch", lambda *_: None)
    sent = managed.read(KEY).branch
    adopted = EffectProof(
        claim=sent.identity,
        dispatch=sent.dispatch,
        kind="adopted",
        evidence="exact-managed-source-ownership",
        result=PARENT.source.ref,
        receipt_digest="e" * 64,
    )
    managed.reconcile(KEY, CUSTODY, "branch", adopted, lambda *_: True)


@pytest.fixture
def authorities(boundary):
    def build(identity):
        return RetirementAuthority(
            ManagedAuthority(identity.installation, lambda *_: True),
            authorize=lambda _action, _parent, custody, _dependent, _policy: (
                custody in (CHILD, TERMINAL)
            ),
            observe_branch=owned_branch,
        )

    left, right = build(boundary.sender), build(boundary.observer)
    settle_parent_branch(left.managed)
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
        receipt_digest="e" * 64,
        retention="continuous",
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
        custody=CHILD,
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
    restarted.observe_branch = lambda parent, receipt: owned_branch(
        parent.model_copy(update={"head": "f" * 40}), receipt
    )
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
    service = RetirementAuthority(managed, lambda *_: True, owned_branch)
    settle_parent_branch(managed)
    managed.prepare(KEY, CUSTODY, "draft")
    managed.dispatch(KEY, CUSTODY, "draft", Mock())
    sent = managed.read(KEY).draft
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
        evidence="exact-managed-draft-ownership",
        result="PR-4",
        receipt_digest="d" * 64,
    )
    managed.reconcile(KEY, TERMINAL, "draft", adopted, lambda *_: True)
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
        parent=PARENT,
        dependent=child,
        custody=CHILD,
        kind="terminal",
        evidence="qualified-close",
    )
    verify = Mock(return_value=True)
    with pytest.raises(ManagedConflict):
        right.resolve(KEY, PARENT, another, CHILD, proof, verify)
    verify.assert_not_called()
    right.resolve(KEY, PARENT, child, CHILD, proof, verify)
    state = cold().readiness(KEY, PARENT, TERMINAL, control(fence), lambda *_: True)
    assert state.dependents == (another,)


def test_same_oid_does_not_admit_a_reserved_but_unprovisioned_parent(boundary):
    managed = ManagedAuthority(boundary.sender.installation, lambda *_: True)
    managed.reserve(PROPOSAL, CUSTODY)
    observer = Mock(side_effect=owned_branch)
    service = RetirementAuthority(managed, lambda *_: True, observer)
    with pytest.raises(ManagedConflict):
        service.admit(KEY, PARENT, dependent(), CHILD)
    observer.assert_not_called()


def test_same_oid_without_current_ownership_attribution_holds_retirement(authorities):
    left, right, _ = authorities
    fence = left.begin_retirement(KEY, PARENT, TERMINAL)
    right.observe_branch = lambda *_: PARENT.head
    verify = Mock(return_value=True)
    result = right.readiness(KEY, PARENT, TERMINAL, control(fence), verify)
    assert result.reason == "parent-unverified"
    verify.assert_not_called()


@pytest.mark.parametrize(
    "changes",
    [
        {"status": "foreign"},
        {"status": "unknown"},
        {"dispatch": "another-send"},
        {"receipt_digest": "f" * 64},
    ],
)
def test_same_head_with_unqualified_or_foreign_ownership_is_refused(
    authorities, changes
):
    left, right, _ = authorities
    fence = left.begin_retirement(KEY, PARENT, TERMINAL)
    right.observe_branch = lambda parent, receipt: owned_branch(
        parent, receipt
    ).model_copy(update=changes)
    with pytest.raises(ManagedConflict):
        right.admit(KEY, PARENT, dependent(), CHILD)
    verify = Mock(return_value=True)
    assert (
        right.readiness(KEY, PARENT, TERMINAL, control(fence), verify).reason
        == "parent-unverified"
    )
    verify.assert_not_called()


@pytest.mark.parametrize(
    "changes",
    [
        {"retention": "unknown"},
        {"receipt_digest": "f" * 64},
    ],
)
def test_expected_oid_deletion_requires_continuous_exact_branch_retention(
    authorities, changes
):
    left, right, _ = authorities
    fence = left.begin_retirement(KEY, PARENT, TERMINAL)
    supplied = control(fence).model_copy(update=changes)
    verify = Mock(return_value=True)
    assert (
        right.readiness(KEY, PARENT, TERMINAL, supplied, verify).reason
        == "host-control-unverified"
    )
    verify.assert_not_called()


def test_history_rejects_an_admission_without_a_settled_branch_receipt(boundary):
    managed = ManagedAuthority(boundary.sender.installation, lambda *_: True)
    reserved = managed.reserve(PROPOSAL, CUSTODY)
    forged = reserved.model_copy(
        update={
            "revision": 2,
            "retirement": RetirementState(
                admissions=(
                    DependentAdmission(
                        parent=PARENT, dependent=dependent(), custody=CHILD
                    ),
                ),
            ),
        }
    )
    repo = managed.repo
    candidate = repo.create_commit(
        repo.shared, {forged.path: forged.model_dump_json().encode()}, "Early admission"
    )
    assert (
        validate_history(
            managed.installation.store, candidate.revision, repository=repo
        ).outcome
        == LocalOutcome.INTEGRITY_ERROR
    )


@pytest.mark.parametrize("change", ["head", "custody", "both"])
def test_resolution_rejects_a_different_head_or_custody_before_writes(
    authorities, change
):
    left, _, _ = authorities
    item = dependent()
    left.admit(KEY, PARENT, item, CHILD)
    proof = DependentResolution(
        parent=PARENT,
        dependent=item,
        custody=CHILD,
        kind="terminal",
        evidence="qualified-close",
    )
    caller_parent = (
        PARENT.model_copy(update={"head": "f" * 40})
        if change in ("head", "both")
        else PARENT
    )
    caller_custody = (
        CHILD.model_copy(update={"generation": 2, "principal": "rebound-child"})
        if change in ("custody", "both")
        else CHILD
    )
    observation = Mock(side_effect=owned_branch)
    left.observe_branch = observation
    left.authorize = Mock(return_value=True)
    verify = Mock(return_value=True)
    snapshot = left.managed.repo.shared
    local = left.managed.repo.tip()
    with pytest.raises(ManagedConflict):
        left.resolve(KEY, caller_parent, item, caller_custody, proof, verify)
    observation.assert_called_once()
    left.authorize.assert_called_once()
    verify.assert_not_called()
    assert left.managed.repo.shared == snapshot
    assert left.managed.repo.tip() == local


def test_resolution_mark_can_only_resume_for_exact_admitted_custody(authorities):
    left, right, cold = authorities
    item = dependent()
    left.admit(KEY, PARENT, item, CHILD)
    fence = right.begin_retirement(KEY, PARENT, TERMINAL)
    proof = DependentResolution(
        parent=PARENT,
        dependent=item,
        custody=CHILD,
        kind="terminal",
        evidence="qualified-close",
    )
    with pytest.raises(ManagedConflict):
        left.resolve(KEY, PARENT, item, CHILD, proof, lambda *_: False)
    snapshot = left.managed.repo.shared
    restarted = cold()
    restarted.authorize = Mock(return_value=True)
    changed = CHILD.model_copy(update={"generation": 2, "principal": "rebound-child"})
    verify = Mock(return_value=True)
    with pytest.raises(ManagedConflict):
        restarted.resolve(KEY, PARENT, item, changed, proof, verify)
    assert restarted.managed.repo.shared == snapshot
    verify.assert_not_called()
    assert (
        restarted.readiness(
            KEY, PARENT, TERMINAL, control(fence), lambda *_: True
        ).reason
        == "dependents-unresolved"
    )
    result = restarted.resolve(KEY, PARENT, item, CHILD, proof, verify)
    assert result.resolution == proof
    verify.assert_called_once()


def test_history_rejects_resolution_mark_with_different_custody(authorities):
    left, _, _ = authorities
    admitted = left.admit(KEY, PARENT, dependent(), CHILD)
    current = left.managed.read(KEY)
    changed = CHILD.model_copy(update={"generation": 2, "principal": "rebound-child"})
    forged = current.model_copy(
        update={
            "revision": current.revision + 1,
            "retirement": RetirementState.model_construct(
                admissions=(
                    admitted.model_copy(update={"resolution_custody": changed}),
                )
            ),
        }
    )
    repo = left.managed.repo
    candidate = repo.create_commit(
        repo.shared, {forged.path: forged.model_dump_json().encode()}, "Wrong custody"
    )
    assert (
        validate_history(
            left.managed.installation.store, candidate.revision, repository=repo
        ).outcome
        == LocalOutcome.INTEGRITY_ERROR
    )


def test_resolution_proof_cannot_name_different_custody(authorities):
    left, _, _ = authorities
    item = dependent()
    left.admit(KEY, PARENT, item, CHILD)
    proof = DependentResolution(
        parent=PARENT,
        dependent=item,
        custody=CHILD.model_copy(update={"generation": 2}),
        kind="terminal",
        evidence="qualified-close",
    )
    verify = Mock(return_value=True)
    snapshot = left.managed.repo.shared
    with pytest.raises(ManagedConflict):
        left.resolve(KEY, PARENT, item, CHILD, proof, verify)
    assert left.managed.repo.shared == snapshot
    verify.assert_not_called()


def test_resolution_rechecks_the_admitted_head_after_verifying_proof(authorities):
    left, _, _ = authorities
    item = dependent()
    left.admit(KEY, PARENT, item, CHILD)
    proof = DependentResolution(
        parent=PARENT,
        dependent=item,
        custody=CHILD,
        kind="terminal",
        evidence="qualified-close",
    )
    with pytest.raises(ManagedConflict):
        left.resolve(KEY, PARENT, item, CHILD, proof, lambda *_: False)
    pinned = left.managed.repo.shared

    def verify(_admission, _proof):
        left.observe_branch = lambda parent, receipt: owned_branch(
            parent.model_copy(update={"head": "f" * 40}), receipt
        )
        return True

    with pytest.raises(ManagedConflict):
        left.resolve(KEY, PARENT, item, CHILD, proof, verify)
    assert left.managed.repo.shared == pinned
    assert (
        left.managed.read(KEY).retirement.admission(item.operation).resolution is None
    )
