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
    assert "signoff" not in authored(S, retro)
    with pytest.raises(Hold):
        authored(replace(S, cycle="next"), retro)


def test_reopen_reverses_recorded_projection():
    raw = profile()
    raw["states"][-1]["onEnter"].append(IDS[9])
    wf = WorkflowProfile.model_validate(raw)
    assert not selected(wf, "complete", "design")
    from aitm_core.housekeeping.operations import reverse_dependencies

    b, j = Board(), journal()
    target = Target(S.repo, 1, "blocked")
    b.values[target] = Observation((), "0")
    t = traversal((), b, j)
    restored = reverse_dependencies(t.intent, b)
    assert not t.results and restored[0].desired == (3, 4)
    t.seal(extra=restored)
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


@pytest.mark.parametrize(
    "status", ["blocked", "unavailable", "pass", "missing", "hold", "drift"]
)
def test_signing_guard_and_manifest_failures(monkeypatch, status):
    from unittest.mock import Mock

    from aitm_core import signoff as api
    from aitm_core.evidence import CloseEvidence
    from aitm_core.housekeeping import routes
    from aitm_core.machine.guards import GuardDecision
    from aitm_core.models.events import EventActor
    from aitm_core.models.operations import OperationOwner

    profile = NS(
        states=[NS(id="review", on_exit=(IDS[2],)), NS(id="done", on_enter=(IDS[3],))]
    )
    edge = NS(source="review", target="done", guards=())
    view = NS(
        story=1,
        life=NS(workflow_state=NS(terminal=False), kind="story"),
        attempt=None,
        state=NS(domains={}),
        snapshot=NS(tree="snapshot"),
        repo=Mock(scoped_tree_path_names=Mock(return_value=())),
        policy=NS(
            config=NS(enforcement=NS(mode="advisory")), source=NS(digest=S.policy)
        ),
        authority=NS(
            owner=OperationOwner(actor=EventActor(kind="agent", harness="fixture"))
        ),
    )
    from dataclasses import make_dataclass

    view = make_dataclass("SigningView", list(vars(view)))(**vars(view))
    retro = NS(advisory_unverified=True, path="retro", content=b"lesson")
    factory = Mock()
    route = factory.return_value
    route.intent.journal.snapshot = NS(tree="sealed")
    route.intent.scope.cutoff = S.cutoff
    route.step.return_value = GuardDecision(
        status if status in ("blocked", "unavailable") else "pass", "test", "reason"
    )
    monkeypatch.setattr(api, "_workflow", lambda v: (profile, edge, None))
    monkeypatch.setattr(api, "inspect_close_evidence", lambda v: CloseEvidence())
    monkeypatch.setattr(api, "_coordinates", lambda v: (1, 1))
    monkeypatch.setattr(routes, "close_route", factory)
    if status == "missing":
        with pytest.raises(api.ReviewUnavailable, match="trusted"):
            api._guards(view, profile, edge, CloseEvidence(), "delivered", retro)
        return
    if status == "hold":
        factory.side_effect = Hold("lost")
    if status == "drift":
        route.seal.side_effect = Hold("changed")
    view.repo.read_blobs.return_value = {
        api._close_path(1, "op"): None,
        "retro": b"other",
    }
    with pytest.raises(
        api.SignoffRefused if status in ("pass", "blocked") else api.ReviewUnavailable
    ):
        api._sign(view, retro, "op")
    factory.assert_called_once()
    if status in ("pass", "drift"):
        assert route.step.call_count == 2
        route.seal.assert_called_once()
    else:
        route.seal.assert_not_called()


def test_native_pause_clip():
    from aitm_core.housekeeping.basis import _timing
    from aitm_core.housekeeping.timing import measure

    events = [
        NS(
            type="core.attempt.clock.changed",
            data={"to": mode, "observed_at": f"1970-01-01T{stamp}:00Z"},
        )
        for mode, stamp in [
            ("expansion-paused", "00:15"),
            ("active", "00:45"),
            ("review-stopped", "01:00"),
            ("expansion-paused", "02:00"),
        ]
    ]
    assert measure(S, _timing(events, S), None) == (1.0, "Verified")
