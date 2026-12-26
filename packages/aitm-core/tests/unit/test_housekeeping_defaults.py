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

    configured = WorkflowProfile.model_validate(raw)
    states = {s["id"]: s for s in raw["states"]}
    (exit_state,) = (
        s for s in configured.states if "core.epic.children-ready" in s.on_exit
    )
    assert exit_state.child_ready_state in states
    (refinement,) = (
        s for s in configured.states if "core.refine.complete" in s.on_exit
    )
    assert "core.design.accepted-current" in refinement.on_enter
    assert "core.refine.complete" in states[exit_state.child_ready_state]["onEnter"]
    assert "core.plan.pickup-basis-current" in exit_state.on_exit
    review = states[HOSTED_DELIVERY.review]
    terminal = states[configured.lifecycle.terminal]
    (previous,) = (
        e.source
        for e in configured.ordinary_edges
        if e.target == HOSTED_DELIVERY.review
    )
    assert previous != HOSTED_DELIVERY.implementation
    assert HOSTED_DELIVERY.candidate_guard in review["onEnter"]
    assert (
        HOSTED_DELIVERY.candidate_guard
        not in states[HOSTED_DELIVERY.implementation]["onExit"]
    )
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
    states = {s["id"]: s for s in raw["states"]}
    review, terminal = (
        states[HOSTED_DELIVERY.review],
        states[raw["lifecycle"]["terminal"]],
    )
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

    slots = selected(WorkflowProfile.model_validate(raw), review["id"], terminal["id"])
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
