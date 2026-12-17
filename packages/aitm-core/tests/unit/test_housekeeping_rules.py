from dataclasses import replace
from types import SimpleNamespace

import pytest

from aitm_core.housekeeping.model import Facts, Observation, Scope, Target
from aitm_core.housekeeping.rules import evaluate

from .test_housekeeping_profile import IDS

S = Scope(
    "install",
    "repo",
    1,
    "project",
    "item",
    "cycle",
    1,
    "revision",
    "graph",
    "a" * 64,
    "workflow",
    "evidence",
    0,
    5400000,
    "delivered",
    "hosted",
)
PR = ("repo", 42, "main", "revision")
ROW = ("me", "1", 123, 456, 789, "price-v1", 5400000)
APPROVAL = ("me", "approved", 1, "cycle", "revision")
RETRO = ("2026-12-17", "cycle", "delivered", "proof", "none", "lesson")
BASE = {
    "ledger": (PR,),
    "linked-pr": (42,),
    "sizes": ("M", "L"),
    "size": "M",
    "estimate": (2, "agent-hours", "implementation", "effort", "v2"),
    "actual": 1.5,
    "actual-coverage": "Verified",
    "timing": (1, "cycle", ((0, 3600000), (1800000, 5400000)), (), False, (), True),
    "options": (("delivered", "Complete"),),
    "disposition": "Complete",
    "agent-cost": (ROW,),
    "series": ("reported", "USD", 2),
    "charges": (("a", 1, "reported", "USD", 5400000, 125, ((1, 125),)),),
    "cost": 1.25,
    "dependencies": ((1, (2, 3), (3,), (4,)),),
    "blocked": (3, 4),
    "retrospective": RETRO,
    "signers": ("me",),
    "signoff": (APPROVAL,),
    "children": (2,),
    "child-proofs": ((2, "cycle", "a" * 64, ("size",), ()),),
    "readback": ("size",),
}
FIELDS = (
    "merged",
    "linked-pr",
    "size",
    "estimate",
    "actual",
    "actual-coverage",
    "disposition",
    "agent-cost",
    "cost",
    "blocked",
    "retrospective",
    "signoff",
    "child-housekeeping",
    "size",
)
OBS = BASE | {
    "merged": ((*PR, True),),
    "child-housekeeping": ((2, "cycle", "a" * 64, True, ("size",)),),
}


def run(i, base=BASE, observed=OBS, scope=S):
    call = SimpleNamespace(identifier=IDS[i], phase="onEnter")
    return evaluate(
        call,
        Facts(
            scope,
            base,
            {
                Target(scope.repo, scope.story, k): Observation(v, "1")
                for k, v in observed.items()
            },
        ),
    )


@pytest.mark.parametrize("i,field", tuple(enumerate(FIELDS)))
def test_each_rule(i, field):
    assert run(i).decision.status == "pass"
    assert run(i, observed={}).decision.status == "unavailable"
    result = run(i, observed=OBS | {field: ()})
    assert result.decision.status == "blocked"
    assert IDS[i] in result.decision.reason and field in result.decision.reason
    assert all(x in result.decision.reason for x in ("expected", "observed", "repair"))


@pytest.mark.parametrize(
    "i,changes",
    [
        (0, {"ledger": (PR[:3] + ("old",),)}),
        (1, {"linked-pr": ()}),
        (2, {"sizes": ("S",)}),
        (3, {"estimate": (2, "minutes", "implementation", "effort", "v2")}),
        (5, {"timing": (*BASE["timing"][:4], True, (), False)}),
        (6, {"options": BASE["options"] * 2}),
        (7, {"agent-cost": (ROW, ROW)}),
        (8, {"charges": BASE["charges"] * 2}),
        (10, {"retrospective": RETRO[:-1] + ("",)}),
        (11, {"signers": ("other",)}),
        (12, {"child-proofs": ()}),
    ],
)
def test_bad_basis(i, changes):
    assert run(i, BASE | changes, OBS | changes).decision.status == "blocked"


def test_shared_and_unknown():
    charge = BASE["charges"][0]
    shared = BASE | {"charges": (charge[:-1] + (((1, 100), (2, 25)),),)}
    assert run(8, shared, OBS | {"cost": 1.0}).decision.status == "pass"
    assert (
        run(8, shared, OBS | {"cost": 1.0}, replace(S, story=2)).decision.status
        == "blocked"
    )
    unknown = BASE | {"charges": (), "exceptions": (("cost", "unpriced"),)}
    assert run(8, unknown, OBS | {"cost": None}).exception == "unpriced"
    assert run(8, unknown, OBS | {"cost": 0}).decision.status == "blocked"
    assert (
        run(8, BASE | {"charges": ()}, OBS | {"cost": None}).decision.status
        == "blocked"
    )


def test_pr_free_and_child_cycle():
    empty = BASE | {"ledger": (), "pr-free": "local proof"}
    assert (
        run(0, empty, OBS | {"merged": ()}, replace(S, mode="local")).decision.status
        == "pass"
    )
    assert run(0, empty, OBS | {"merged": ()}).decision.status == "blocked"
    cycle = BASE | {"child-proofs": ((2, "cycle", "a" * 64, ("size",), (2,)),)}
    assert run(12, cycle).decision.status == "blocked"
