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
