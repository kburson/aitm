from pathlib import Path
from tomllib import loads

import pytest

from aitm_core.housekeeping.model import Observation, Target
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.setup.defaults import WORKFLOW
from aitm_core.setup.init import InitRequest, _allocate

from .test_housekeeping_operations import Board, journal
from .test_housekeeping_profile import IDS, check, profile
from .test_housekeeping_routes import traversal
from .test_housekeeping_rules import OBS, S


def test_default():
    raw = loads(WORKFLOW)
    raw["source"] = profile()["source"]
    assert check(raw).available
    from aitm_core.machine.profile import WorkflowProfile

    states = (
        "backlog",
        "design",
        "refine",
        "ready-for-plan",
        "plan",
        "dev",
        "review",
        "done",
    )
    assert [
        (e.source, e.target) for e in WorkflowProfile.model_validate(raw).ordinary_edges
    ] == list(zip(states, states[1:]))
    review, terminal = raw["states"][-2:]
    assert review["onExit"] == ["core.closeout.complete"]
    assert terminal["action"] == ["core.backlog.project"]
    assert terminal["onExit"] == []
    assert terminal["onEnter"] == [HOSTED_DELIVERY.terminal_guard, *IDS]
    with pytest.raises(ValueError, match="workflow"):
        _allocate(
            None, "trunk", InitRequest(Path("."), "trunk", review_policy="review")
        )


@pytest.mark.parametrize(
    "ids",
    [
        IDS,
        (),
        (*reversed(IDS[:-1]), IDS[-1]),
        *((key,) for key in IDS),
        *(tuple(k for k in IDS if k != omit) for omit in IDS),
    ],
)
def test_composition(ids):
    raw = loads(WORKFLOW)
    raw["source"] = profile()["source"]
    review, terminal = raw["states"][-2:]
    terminal["onEnter"] = terminal["onEnter"][:1] + list(ids)
    assert check(raw).available
    b = Board()
    b.values = {Target(S.repo, 1, k): Observation(v, "1") for k, v in OBS.items()}
    t = traversal(ids, b, journal())
    assert t.run().status == "pass"
    assert tuple(r.decision.code for r in t.results) == ids
    if not ids:
        assert not b.calls
    terminal["onEnter"] = terminal["onEnter"][:1]
    review["onExit"].extend(ids)
    assert check(raw).available
    from dataclasses import replace

    from aitm_core.housekeeping.routes import selected
    from aitm_core.machine.profile import WorkflowProfile

    slots = selected(WorkflowProfile.model_validate(raw), "review", "done")
    assert slots == tuple(("onExit", k) for k in ids)
    exit_walk = traversal(ids, b, journal())
    exit_walk.intent = replace(
        exit_walk.intent,
        calls=tuple(
            type(call)(identifier=key, phase=phase)
            for call, (phase, key) in zip(exit_walk.intent.calls, slots, strict=True)
        ),
    )
    assert exit_walk.run().status == "pass"
    assert tuple(r.decision.code for r in exit_walk.results) == ids
    assert not any(action == "write" for action, _ in b.calls)
