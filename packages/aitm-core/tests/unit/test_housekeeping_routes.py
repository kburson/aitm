from dataclasses import replace
from types import SimpleNamespace as NS

import pytest

from aitm_core.dispositions import DispositionRequest, dispose
from aitm_core.ext.registry import load_extensions
from aitm_core.housekeeping.basis import Basis, authored
from aitm_core.housekeeping.model import Observation, Target
from aitm_core.housekeeping.routes import Traversal, selected, verify_manifest
from aitm_core.machine.housekeeping import CHECKS
from aitm_core.machine.profile import WorkflowProfile
from aitm_core.machine.slots import WORKFLOW_BUILTINS
from aitm_core.machine.transitions import explain, transition
from aitm_core.models.common import LocalOutcome
from aitm_core.providers.housekeeping import Hold
from aitm_core.services import ServicePorts

from .test_c28_transitions import context as context
from .test_housekeeping_operations import Board, journal
from .test_housekeeping_profile import profile
from .test_housekeeping_rules import BASE, IDS, OBS, S


def traversal(ids, board, j, scope=S, missing=None, base=BASE, restricted=False):
    calls = tuple(NS(identifier=x, phase="onEnter") for x in ids)
    registry = NS(
        resolve=lambda identifier, **kw: NS(
            registration=None if identifier == missing else NS(id=identifier, version=1)
        )
    )
    return Traversal(
        Basis(scope, base),
        calls,
        j,
        "op",
        ServicePorts(housekeeping=board),
        registry,
        restricted,
    )


@pytest.mark.parametrize(
    "kind", ["story", "epic", "spike", "dispose", "recovery", "reopen"]
)
def test_routes(kind):
    j, b = journal(), Board()
    s = replace(S, kind=kind if kind in ("story", "epic", "spike") else "story")
    restricted = kind in ("recovery", "dispose")
    with pytest.raises(Hold):
        traversal(IDS, b, j, s, IDS[-1], restricted=restricted)
    assert not b.calls
    t = traversal(IDS[2:3], b, j, s, restricted=restricted)
    assert t.run().status == "unavailable"
    b.values[Target(S.repo, 1, "size")] = Observation("L", "1")
    assert t.run().status == "blocked"
    b.values[Target(S.repo, 1, "size")] = Observation("M", "2")
    assert t.run().status == "pass"
    pin = t.seal()
    assert (
        verify_manifest(j.read, 1, "op", pin, S.workflow, S.policy)["scope"]["cutoff"]
        == S.cutoff
    )
    with pytest.raises(Hold):
        verify_manifest(lambda p: None, 1, "op", pin, S.workflow, S.policy)
    with pytest.raises(Hold):
        verify_manifest(j.read, 1, "op", pin, "wrong", S.policy)


def test_all_guards_and_readback():
    b, j = Board(), journal()
    b.values = {Target(S.repo, 1, k): Observation(v, "1") for k, v in OBS.items()}
    t = traversal(IDS, b, j)
    assert t.run().status == "pass"
    b.values[Target(S.repo, 1, "actual")] = Observation(0, "2")
    with pytest.raises(Hold):
        t.seal()
    assert not any(action == "write" for action, _ in b.calls)


def test_authored_retro_and_signer():
    retro = NS(
        content=b"# Close\nDate: 2026-12-17\nCycle: cycle\nOutcome: delivered\nEvidence: proof\nGaps: none\nLessons: lesson",
        by=NS(session="me"),
    )
    assert authored(S, retro)["retrospective"] == BASE["retrospective"]
    assert authored(S, retro)["signoff"] == BASE["signoff"]
    with pytest.raises(Hold):
        authored(replace(S, cycle="next"), retro)


def test_reopen_reverses_recorded_projection():
    raw = profile()
    raw["states"][-1]["onEnter"].append(IDS[9])
    wf = WorkflowProfile.model_validate(raw)
    assert not selected(wf, "complete", "design")
    assert selected(wf, "complete", "design", reverse=True) == (("onExit", IDS[9]),)
    b, j = Board(), journal()
    target = Target(S.repo, 1, "blocked")
    b.values[target] = Observation((), "0")
    t = traversal((IDS[9],), b, j)
    assert t.run().status == "pass"
    t.seal()
    assert b.calls.count(("write", target)) == 1


def test_missing_signer_and_partial_restricted():
    j, b = journal(), Board()
    b.values = {Target(S.repo, n, "blocked"): Observation((), "0") for n in (1, 2)}
    t = traversal(
        [IDS[9]],
        b,
        j,
        restricted=True,
        base=BASE | {"dependencies": (*BASE["dependencies"], (2, (1,), (1,), ()))},
    )
    assert t.run().status == "unavailable"
    assert not any(op == "write" for op, _ in b.calls)
    assert set(CHECKS) == set(IDS)


@pytest.mark.parametrize("disposal", [False, True])
@pytest.mark.parametrize(
    "expected,value",
    [
        (LocalOutcome.REFUSED, "L"),
        (LocalOutcome.COMPLETED, "M"),
        (LocalOutcome.UNAVAILABLE, None),
    ],
)
def test_real_route_mandatory_even_advisory(context, disposal, expected, value):
    raw = profile()
    raw["states"][1]["onExit"].append(IDS[2])
    wf = WorkflowProfile.model_validate(raw)
    reg = load_extensions(
        NS(config=NS(extensions=NS(enabled=()))), builtins=WORKFLOW_BUILTINS
    )
    b = Board()
    if value:
        b.values[Target(S.repo, 1, "size")] = Observation(value, "1")

    def basis(req):
        return Basis(
            replace(
                S,
                policy=req.policy,
                workflow=req.profile.source.digest,
                outcome=req.outcome,
            ),
            BASE,
        )

    req = replace(
        context,
        profile=wf,
        registry=reg,
        mode="advisory",
        housekeeping_ports=ServicePorts(housekeeping_basis=basis, housekeeping=b),
    )
    explain(req)
    assert not b.calls
    result = (
        dispose(DispositionRequest(req, "abandoned", "cancel"))
        if disposal
        else transition(req)
    )
    assert result.command.local == expected, result.reason
    assert len(b.calls) >= 1


def test_queued_projection_cannot_repeat_blockers():
    from aitm_core.machine.actions import projection_input

    relations = NS(blocking=(2,), blocked_by=(3,))
    from aitm_core.models.lifecycle import Relationships

    state = NS(relationships=Relationships(**vars(relations)))
    state.model_copy = lambda update: NS(**update)
    masked = projection_input(state, ("core.closeout.update-blocked",))
    assert not masked.relationships.blocking and not masked.relationships.blocked_by
    assert projection_input(state, ()) is state
    assert state.relationships.blocking == (2,)


@pytest.mark.parametrize(
    "native,closed,done,issues",
    [
        (False, True, True, 2),
        (False, False, True, 1),
        (True, True, False, 1),
        (True, True, True, 0),
    ],
)
def test_external_done_without_native_proof(native, closed, done, issues):
    from aitm_core.housekeeping.audit import audit

    b = Board()
    b.values = {
        Target(S.repo, 1, "issue-closed"): Observation(closed, "1"),
        Target(S.repo, 1, "board-terminal"): Observation(done, "1"),
    }
    report = audit(
        replace(S, outcome="delivered" if native else "open"),
        ServicePorts(housekeeping=b),
    )
    assert len([r for r in report.results if r.decision.status == "blocked"]) == issues
    assert report.ok == (issues == 0)
    assert all(action == "read" for action, _ in b.calls)
    assert all(
        "repair" in r.decision.reason
        for r in report.results
        if r.decision.status == "blocked"
    )
