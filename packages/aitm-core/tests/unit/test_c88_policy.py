"""Core C88 policy behavior at narrow, typed broker boundaries."""

from dataclasses import replace

import pytest

from aitm_core.managed.operations import (
    DefaultHold,
    GovernedPrPolicy,
    RepairNomination,
    approve_source_write,
    protect_default_target,
)
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.config import DeliveryTarget

REPO = "org/aitm"
DEFAULT = DeliveryTarget(repository=REPO, ref="refs/heads/trunk")
PARENT = DeliveryTarget(repository=REPO, ref="refs/heads/epics/20")
HEAD = SourceSnapshot(commit="a" * 40, tree="b" * 40)
BASE = "c" * 40


@pytest.mark.parametrize(
    ("role", "route", "explicit", "expected"),
    [
        ("working", "push", False, True),
        ("reviewed-target", "push", True, False),
        ("owner-work-target", "push", False, False),
        ("owner-work-target", "push", True, True),
        ("reviewed-target", "refresh-source", False, False),
        ("reviewed-target", "refresh-source", True, True),
        ("unknown", "push", True, False),
    ],
)
def test_governed_writes_require_exact_authority_for_both_ref_roles(
    role, route, explicit, expected
):
    assert approve_source_write(role, route, explicit=explicit) is expected


def test_nondefault_role_never_queries_the_protected_default_hold():
    def unexpected(_):
        pytest.fail("a managed epic ref must use its own target policy")

    decision = protect_default_target(
        GovernedPrPolicy(default_target=DEFAULT),
        PARENT,
        "merge",
        pull_request="pull-22",
        source=HEAD,
        target_base=BASE,
        read_hold=unexpected,
    )

    assert decision.passed
    assert decision.hold is None


def test_default_hold_and_repair_use_separate_readiness():
    nomination = RepairNomination(
        pull_request="pull-22", source=HEAD, target=DEFAULT, target_base=BASE
    )
    hold = DefaultHold("hold-7", held=True, nominated=nomination)

    def decide(*, readiness: bool, reviewed: bool, full_ci: bool, current=hold):
        return protect_default_target(
            GovernedPrPolicy(default_target=DEFAULT, readiness_qualified=readiness),
            DEFAULT,
            "merge",
            pull_request="pull-22",
            source=HEAD,
            target_base=BASE,
            read_hold=lambda _: current,
            full_ci=full_ci,
            reviewed=reviewed,
        )

    assert decide(readiness=False, reviewed=True, full_ci=True).reason == (
        "protected-default-readiness-unqualified"
    )
    assert decide(readiness=True, reviewed=True, full_ci=False).reason == (
        "protected-default-held"
    )
    assert (
        decide(
            readiness=True,
            reviewed=True,
            full_ci=True,
            current=replace(hold, nominated=replace(nomination, target_base="d" * 40)),
        ).reason
        == "protected-default-held"
    )
    accepted = decide(readiness=True, reviewed=True, full_ci=True)
    assert accepted.passed
    assert accepted.hold == hold


def test_pre_push_reuses_current_local_candidate_gate():
    from aitm_core.managed.operations import qualify_pre_push
    from aitm_core.models.attempts import ExecutionCandidate
    from aitm_core.verification.guards import LocalCandidateProof, VerificationBasis

    candidate = ExecutionCandidate(source=HEAD, capture_manifest="d" * 64)
    basis = VerificationBasis(
        22, "attempt", 2, candidate, "policy", "story-tagged", True
    )
    passed = LocalCandidateProof(22, "attempt", 2, candidate, "policy", "passed")

    assert qualify_pre_push(basis, HEAD, passed).status == "pass"
    assert qualify_pre_push(basis, HEAD, replace(passed, generation=1)).status == (
        "blocked"
    )
    assert qualify_pre_push(basis, replace_source_commit(HEAD), passed).status == (
        "blocked"
    )


def replace_source_commit(source):
    return source.model_copy(update={"commit": "e" * 40})


def test_scope_is_checked_before_scoped_observation():
    from aitm_core.managed.operations import ObservationScope, observe_managed_pr

    exact = ObservationScope("org/aitm", "pull-22", "incarnation", 22, "binding", 2)
    too_broad = frozenset({"state", "review"})
    allowed = frozenset({"state"})
    seen = []

    def query(scope, fields):
        seen.append((scope, fields))
        return {"state": "open", "review": "private", "raw-log": "private"}

    assert (
        observe_managed_pr(exact, replace(exact, story=23), allowed, too_broad, query)
        is None
    )
    assert seen == []
    assert observe_managed_pr(exact, exact, allowed, too_broad, query) == {
        "state": "open"
    }
    assert seen == [(exact, allowed)]


def test_governed_retarget_rejects_foreign_scope_and_pins_its_granted_destination():
    from aitm_core.managed.claims import Custody
    from aitm_core.managed.operations import (
        DestinationAdmission,
        GovernedPrBasis,
        ObservationScope,
        admit_governed_operation,
    )
    from aitm_core.models.operations import ReadExpectation
    from aitm_core.providers.managed import (
        ManagedPrCoordinates,
        OrderedScope,
        RetargetManagedPullRequest,
    )
    from aitm_core.store.backend import Snapshot

    source = DeliveryTarget(repository=REPO, ref="refs/heads/story-22")
    destination = DeliveryTarget(repository=REPO, ref="refs/heads/epics/21")
    coordinates = ManagedPrCoordinates(
        source=HEAD, target=PARENT, target_base=BASE, pull_request="22", draft=True
    )
    pin = ReadExpectation(path=".aitm/governed/destination.json", digest="a" * 64)
    live = GovernedPrBasis(
        session="session",
        snapshot=Snapshot("planning", "f" * 40, "a" * 40),
        access=ObservationScope(REPO, "22", "incarnation", 22, "binding", 2),
        provider="fixture",
        role="implementation",
        source=source,
        expected=coordinates,
        custody=Custody(
            kind="session", principal="holder", generation=2, attempt="attempt"
        ),
        policy_digest="d" * 64,
        workflow_digest="c" * 64,
        policy=GovernedPrPolicy(DEFAULT),
        capabilities=frozenset({("retarget", 1)}),
        proof_refs=("committed-destination-grant",),
        read_pins=(),
        retarget=DestinationAdmission(
            destination,
            BASE,
            "target-incarnation",
            "committed-destination-grant",
            (pin,),
        ),
    )
    scope = OrderedScope(
        provider="fixture",
        capability_version=1,
        operation_id="request-1",
        story=22,
        role="implementation",
        incarnation="incarnation",
        source=source,
        expected=coordinates,
        proof_refs=("untrusted-request-ref",),
    )
    request = RetargetManagedPullRequest(
        scope=scope,
        destination=destination,
        destination_base=BASE,
        destination_incarnation="target-incarnation",
    )

    def no_hold(_):
        pytest.fail("non-default retarget must not read default hold")

    assert (
        admit_governed_operation(live, "foreign-session", request, no_hold).status
        == "blocked"
    )
    assert (
        admit_governed_operation(
            replace(live, retarget=None), "session", request, no_hold
        ).status
        == "blocked"
    )
    accepted = admit_governed_operation(live, "session", request, no_hold)
    assert accepted.status == "admitted"
    assert accepted.intent is not None
    assert accepted.intent.preconditions == (pin,)
    assert accepted.intent.request.scope.proof_refs == ("committed-destination-grant",)


@pytest.mark.parametrize(
    "role", ["working", "reviewed-target", "owner-work-target", "unknown"]
)
def test_governed_source_refresh_never_bypasses_an_explicit_grant(role):
    from aitm_core.managed.claims import Custody
    from aitm_core.managed.operations import (
        GovernedPrBasis,
        ObservationScope,
        SourceWriteGrant,
        admit_governed_operation,
    )
    from aitm_core.models.attempts import (
        AttemptRecord,
        AttemptStarted,
        ExecutionCandidate,
        ExecutionRecorded,
    )
    from aitm_core.providers.managed import (
        ManagedPrCoordinates,
        OrderedScope,
        RefreshManagedSource,
    )
    from aitm_core.store.backend import Snapshot
    from aitm_core.verification.guards import LocalCandidateProof, VerificationBasis

    source = DeliveryTarget(repository=REPO, ref="refs/heads/story-22")
    expected = ManagedPrCoordinates(
        source=HEAD, target=PARENT, target_base=BASE, pull_request="22", draft=True
    )
    live = GovernedPrBasis(
        session="session",
        snapshot=Snapshot("planning", "f" * 40, "a" * 40),
        access=ObservationScope(REPO, "22", "incarnation", 22, "binding", 2),
        provider="fixture",
        role="implementation",
        source=source,
        expected=expected,
        custody=Custody(
            kind="session", principal="holder", generation=2, attempt="attempt"
        ),
        policy_digest="d" * 64,
        workflow_digest="c" * 64,
        policy=GovernedPrPolicy(DEFAULT),
        capabilities=frozenset({("refresh", 1)}),
        proof_refs=("qualified-route",),
        read_pins=(),
        source_role=role,
    )
    request = RefreshManagedSource(
        scope=OrderedScope(
            provider="fixture",
            capability_version=1,
            operation_id="refresh-1",
            story=22,
            role="implementation",
            incarnation="incarnation",
            source=source,
            expected=expected,
            proof_refs=("untrusted-refresh-grant",),
        ),
        result=HEAD.model_copy(update={"commit": "e" * 40}),
    )
    outcome = admit_governed_operation(live, "session", request, lambda _: None)
    assert outcome.status == "blocked"
    assert outcome.reason == "source-ref-write-policy"
    assert outcome.intent is None

    candidate = ExecutionCandidate(source=request.result, capture_manifest="e" * 64)
    execution = ExecutionRecorded(
        attempt="attempt",
        generation=2,
        execution_id="exec",
        request_id="test",
        action_key="core.verify.local-pre-push",
        executor="fixture",
        authority_store="planning",
        authority_ref="refs/heads/planning",
        expected_prior_version=BASE,
        source=request.result,
        phase="finished",
        candidate=candidate,
        outcome="passed",
        proof="fresh-local-proof",
    )
    started = AttemptStarted(
        attempt="attempt",
        generation=2,
        plan_generation=1,
        source=HEAD,
        binding="binding",
        allowance_millis=3600,
    )
    qualified = replace(
        live,
        source_write=SourceWriteGrant(
            "refresh", HEAD, request.result, source, BASE, "qualified-route"
        ),
        attempt=AttemptRecord(
            started=started,
            generation=2,
            binding="binding",
            allowance_millis=3600,
            executions={"exec": (execution,)},
        ),
        verification=VerificationBasis(
            22, "attempt", 2, candidate, live.policy_digest, "story-tagged", True
        ),
        local=LocalCandidateProof(
            22, "attempt", 2, candidate, live.policy_digest, "passed"
        ),
        proof_refs=("qualified-route", "fresh-local-proof"),
    )
    accepted = admit_governed_operation(qualified, "session", request, lambda _: None)
    assert accepted.status == ("blocked" if role == "unknown" else "admitted")
    if role != "unknown":
        stale = admit_governed_operation(
            replace(qualified, verification_epoch=1), "session", request, lambda _: None
        )
        assert stale.status == "unavailable"
        assert stale.reason == "managed-candidate-proof-unavailable"
