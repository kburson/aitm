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


def test_no_mutable_source_or_unbound_signer():
    with pytest.raises(Hold):
        host(values={"signers": ["a"]}).hosted_basis(request(11))
    with pytest.raises(Hold):
        host(values={"signers": ("a", "a")}).hosted_basis(request(11))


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
