from types import SimpleNamespace

import pytest

from aitm_core.ext.registry import load_extensions
from aitm_core.machine.housekeeping import HOUSEKEEPING
from aitm_core.machine.obligations import HOSTED_DELIVERY, validate_profile
from aitm_core.machine.profile import WorkflowProfile
from aitm_core.machine.slots import WORKFLOW_BUILTINS

from .test_c91 import document

IDS = tuple(
    "core.closeout." + s
    for s in """
verify-merged-revision update-linked-pr verify-size verify-estimate update-actual
update-actual-coverage update-disposition verify-agent-cost update-cost update-blocked
verify-retrospective verify-signoff verify-child-housekeeping verify-readback""".split()
)


def profile():
    raw = document()
    raw["states"][-2]["action"] = []
    return raw


def check(raw, missing=None):
    policy = SimpleNamespace(
        config=SimpleNamespace(
            extensions=SimpleNamespace(enabled=()),
            guards=SimpleNamespace(mode="enforce"),
        )
    )
    registry = load_extensions(
        policy, builtins=[s for s in WORKFLOW_BUILTINS if s.id != missing]
    )
    return validate_profile(
        WorkflowProfile.model_validate(raw), registry, HOSTED_DELIVERY
    )


def test_library():
    assert tuple(x.id for x in HOUSEKEEPING) == IDS
    assert [(s.version, s.placements) for s in WORKFLOW_BUILTINS if s.id in IDS] == [
        (1, ("onEnter", "onExit"))
    ] * 14
    raw = profile()
    raw["states"][1]["onExit"].extend(IDS[2:4])
    raw["states"][-1]["onEnter"].extend(IDS)
    assert check(raw).available
    assert not check(raw, IDS[2]).available
    raw["states"][-1]["onEnter"].append(IDS[2])
    with pytest.raises(ValueError, match="duplicate"):
        check(raw)


@pytest.mark.parametrize("slot", ["action", "prepare", "guards"])
def test_placement(slot):
    raw = profile()
    raw["states" if slot == "action" else "edges"][0][slot] = [IDS[2]]
    assert not check(raw).valid


@pytest.mark.parametrize("state", [-1, -2, 0])
def test_order_including_synthetic_disposal(state):
    raw = profile()
    raw["states"][state].setdefault("onEnter" if state == -1 else "onExit", []).append(
        IDS[-1]
    )
    raw["states"][-1]["onEnter"].append(IDS[1])
    assert not check(raw).valid
