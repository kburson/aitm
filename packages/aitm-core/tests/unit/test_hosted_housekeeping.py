from dataclasses import replace
from types import SimpleNamespace as NS

import pytest

from aitm_core.housekeeping.hosted import HostedSource, Receipt
from aitm_core.providers.housekeeping import Hold

from .test_housekeeping_rules import BASE, IDS, S, run


def request(i, scope=S):
    return NS(
        operation="op",
        slots=(("onEnter", IDS[i]),),
        policy=scope.policy,
        generation=scope.generation,
        profile=NS(source=NS(digest=scope.workflow)),
        outcome=scope.outcome,
        life=NS(story_id=scope.story, kind=scope.kind),
        installation=NS(
            store=NS(store_uuid=scope.installation), code_repository=scope.repo
        ),
        retro=NS(by=NS(session="me"), digest=scope.evidence),
        proof=None,
        revision=scope.revision,
        reversal=False,
    )


def host(
    scope=S,
    values=BASE
    | {"delivery": ("main", None, tuple((*row, True) for row in BASE["ledger"]))},
    authenticate=lambda proof: True,
):
    def read(req, name):
        if name not in values:
            return None
        return Receipt(scope, "op", name, values[name], "source-digest")

    return HostedSource(lambda req: S, read, authenticate)


@pytest.mark.parametrize("i", range(14))
def test_hosted_matrix(i):
    req = request(i)
    accepted = host().hosted_basis(req).accepted
    assert run(i, accepted).decision.status == "pass"
    if i == 11:
        assert host(values={}).hosted_basis(req).accepted == {"closure-session": "me"}
        return
    for source in (
        host(replace(S, repo="other")),
        host(replace(S, revision="prior")),
        host(values={}),
        host(authenticate=lambda _: False),
    ):
        with pytest.raises(Hold):
            source.hosted_basis(req)
    assert not host(values={}).hosted_basis(NS(**(vars(req) | {"slots": ()}))).accepted


def test_only_selected_sources():
    assert (
        host(values={"size": "M", "sizes": ("M",)})
        .hosted_basis(request(2))
        .accepted["size"]
        == "M"
    )
    with pytest.raises(Hold):
        host(values={"size": "M"}).hosted_basis(request(2))


def test_timing_clipped_once_with_pauses_and_ties():
    from aitm_core.housekeeping.timing import measure

    for ms, hours in ((540, 0.0002), (900, 0.0002)):
        s = replace(S, kind="epic", start=1, cutoff=ms + 11)
        assert measure(
            s,
            (1, "cycle", ((0, 300), (220, 2000)), ((21, 31),), False, (), True),
            None,
        ) == (hours, "Verified")


def test_missing_or_stale_closure_evidence():
    for retro in (None, NS(digest="stale")):
        req = request(11)
        req.retro = retro
        with pytest.raises(Hold):
            host().hosted_basis(req)


def test_verified_costs_and_allocation():
    from .test_housekeeping_rules import OBS

    for charges in (
        (("a", 1, "reported", "USD", S.cutoff, 200, ((1, 125), (2, 75))),),
        (),
    ):
        b = BASE | {"charges": charges}
        if not charges:
            b["exceptions"] = (("cost", "no prices"),)
        result = run(
            8,
            host(values=b).hosted_basis(request(8)).accepted,
            OBS | {"cost": 1.25 if charges else None},
        )
        assert result.decision.status == "pass"
        assert result.training_excluded is (not charges)


def test_nested_reopen_and_overflow():
    from .test_housekeeping_rules import OBS

    b = BASE | {
        "child-proofs": (
            (2, "cycle", S.policy, ("size",), (3,)),
            (3, "cycle", S.policy, ("size",), ()),
        )
    }
    observed = OBS | {
        "child-housekeeping": OBS["child-housekeeping"]
        + ((3, "cycle", S.policy, False, ("size",)),)
    }
    assert (
        run(
            12, host(values=b).hosted_basis(request(12)).accepted, observed
        ).decision.status
        == "blocked"
    )
    scope = replace(S, kind="epic")
    ids = tuple(range(1, 13))
    ledger = tuple((S.repo, n, "main", S.revision) for n in ids)
    b = BASE | {"ledger": ledger, "native-limit": 10, "child-links": ((2, ids),)}
    source = replace(host(scope, b), resolve=lambda req: scope)
    accepted = source.hosted_basis(request(1, scope)).accepted
    assert accepted["child-links"] == ((2, ids),)


def test_projection_is_per_service():
    from aitm_core.services import ServicePorts

    base = ServicePorts()
    source = host()
    a, b = [source.ports(base, object) for _ in range(2)]
    assert a.housekeeping is not b.housekeeping
    assert base.housekeeping is None
    assert a.housekeeping_basis(request(3)).accepted["estimate"] == BASE["estimate"]


@pytest.mark.parametrize("branch,ready", [("trunk", True), ("integration", False)])
def test_delivered_target(branch, ready):
    from aitm_core.housekeeping.hosted import delivery

    row = (S.repo, 42, branch, S.revision)
    assert delivery(S, (row,), ("trunk", "integration", ((*row, True),))) is ready
    for wrong in (
        ("other", None, ((*row, True),)),
        ("trunk", "integration", ((*row, False),)),
        ("trunk", "integration", ()),
        ("trunk", "integration", (("foreign", *row[1:], True),)),
    ):
        with pytest.raises(Hold):
            delivery(S, (row,), wrong)
    with pytest.raises(Hold):
        host(values=BASE).hosted_basis(request(6))


@pytest.mark.parametrize("i", range(14))
def test_resolver_cannot_substitute_another_scope(i):
    for scope in (replace(S, repo="other"), replace(S, revision="prior")):
        with pytest.raises(Hold, match="foreign hosted scope"):
            replace(host(scope), resolve=lambda req: scope).hosted_basis(request(i))
        with pytest.raises(Hold, match="foreign hosted scope"):
            host().hosted_basis(request(i, scope))


def test_overflow_with_native_child_evidence():
    from aitm_core.housekeeping.model import Facts, Observation, Target
    from aitm_core.housekeeping.rules import evaluate

    scope = replace(S, kind="epic")
    ids = tuple(range(1, 13))
    ledger = tuple((S.repo, n, "main", S.revision) for n in ids)
    b = BASE | {"ledger": ledger, "native-limit": 10, "child-links": ((2, ids),)}
    source = replace(host(scope, b), resolve=lambda req: scope)
    accepted = source.hosted_basis(request(1, scope)).accepted
    for child in (ids, ids[:-1], None):
        observed = {Target(S.repo, 1, "linked-pr"): Observation(ids[:10], "v")}
        if child:
            observed[Target(S.repo, 2, "child-links")] = Observation(child, "v")
        result = evaluate(
            NS(identifier=IDS[1], phase="onEnter"), Facts(scope, accepted, observed)
        )
        assert (result.decision.status == "pass") == (child == ids)


@pytest.mark.parametrize("external", [(), (4,)])
def test_declared_resolved_and_external(external):
    b = BASE | {"dependencies": ((1, (2,), (), external),)}
    assert (
        run(
            9, host(values=b).hosted_basis(request(9)).accepted, {"blocked": external}
        ).decision.status
        == "pass"
    )


def test_epic_own_window():
    from aitm_core.housekeeping.timing import measure

    span = ((0, S.cutoff),)
    for scope, expected in [
        (replace(S, kind="epic", start=3600000), 0.5),
        (replace(S, story=2), 1.5),
    ]:
        assert measure(
            scope, (scope.story, scope.cycle, span, (), False, (), True), None
        ) == (expected, "Verified")


def test_authored_actor_counts_and_series():
    from .test_housekeeping_rules import OBS, ROW

    for rows, reason, status in [
        ((ROW, ROW), None, "blocked"),
        ((ROW[:-1] + (1,),), None, "blocked"),
        ((ROW[:2] + (None,) + ROW[3:],), "unpriced", "pass"),
    ]:
        b = BASE | {"agent-cost": rows, "exceptions": (("agent-cost", reason),)}
        result = run(
            7,
            host(values=b).hosted_basis(request(7)).accepted,
            OBS | {"agent-cost": rows},
        )
        assert result.decision.status == status
        assert result.training_excluded is bool(reason)
    assert (
        run(
            8,
            host(values=BASE | {"series": ("reported", "EUR", 2)})
            .hosted_basis(request(8))
            .accepted,
        ).decision.status
        == "blocked"
    )
