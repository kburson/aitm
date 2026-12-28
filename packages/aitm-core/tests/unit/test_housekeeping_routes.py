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
        binding="current",
        authority=NS(
            require=lambda: "current",
            owner=OperationOwner(actor=EventActor(kind="agent", harness="fixture")),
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


def test_recovery_checkpoint_reopen_two_cycles(monkeypatch):
    from dataclasses import make_dataclass

    from aitm_core.housekeeping import routes
    from aitm_core.machine import profile as profiles
    from aitm_core.machine.obligations import HOSTED_DELIVERY
    from tests.unit.test_recovery_terminal import workflow

    raw = workflow()
    for node in raw["states"]:
        if node["id"] == "review":
            node["onEnter"].append(IDS[3])
        if node["id"] == "complete":
            node["onExit"] = [IDS[2]]
    wf = WorkflowProfile.model_validate(raw)
    edge = wf.evidence_reopen_edge(HOSTED_DELIVERY)
    assert edge is not None
    policy = NS(config=NS(extensions=NS(enabled=())), source=NS(digest=S.policy))
    j, b = journal(), Board()
    for key in ("size", "estimate", "blocked"):
        b.values[Target(S.repo, 1, key)] = Observation(OBS[key], "1")
    seen = []

    def basis(req):
        assert req.outcome == ("unverified" if req.generation == 3 else "reopened")
        assert bool(req.previous) == (req.generation == 3)
        seen.append((req.generation, req.raw, req.revision, req.slots))
        s = replace(
            S,
            cycle=str(req.generation),
            revision=req.revision,
            workflow=wf.source.digest,
            outcome=req.outcome,
            generation=req.generation,
        )
        return Basis(s, BASE)

    ports = ServicePorts(housekeeping=b, housekeeping_basis=basis)
    monkeypatch.setattr(profiles, "load_profile", lambda _: wf)
    monkeypatch.setattr(routes, "installed_journal", lambda *args: j)
    monkeypatch.setattr(
        routes,
        "retained",
        lambda *args: {
            "scope": {
                "revision": "old",
                "cycle": "3",
                "cutoff": S.cutoff,
                "outcome": "unverified",
            },
            "results": [{"decision": {"code": IDS[9]}}],
        },
    )
    install = NS(
        repository=NS(),
        store=NS(store_uuid=S.installation),
        code_repository=S.repo,
        issuer=NS(backlog="github"),
    )
    view = make_dataclass("View", "checked snapshot state raw".split())(
        NS(policy=policy),
        j.snapshot,
        NS(domains={"lifecycle": NS(story_id=1, kind="story")}),
        b"prior\n",
    )
    op = NS(
        owner=j.owner,
        operation_id="resume",
        change=NS(events=[NS(records=(b"reopen",))]),
    )
    checkpoint = NS(receipt=NS(generation=3, retro_digest="prior"))
    result = routes.reopen(
        install, view, op, NS(checkpoint=checkpoint, edge=edge), ports
    )
    assert result.snapshot == j.snapshot != view.snapshot
    assert seen[0] == (3, b"prior\n", "old", (("onExit", IDS[2]),))
    assert seen[1][:2] == (4, b"prior\nreopen\n")
    assert seen[1][2] != "old" and seen[1][3] == (("onEnter", IDS[3]),)
    assert all(kind == "read" for kind, _ in b.calls)


def test_dependencies_preserve_external_and_other_blockers():
    from aitm_core.housekeeping.basis import _dependencies

    def node(links=(), other=(), terminal=False):
        return NS(
            relationships=NS(blocking=links, blocked_by=other),
            workflow_state=NS(terminal=terminal),
        )

    graph = NS(
        stories={
            1: node((2,)),
            2: node(other=(1, 3, 4)),
            3: node(),
            4: node(terminal=True),
        }
    )
    port = NS(
        observe=lambda s, t: Observation((1, 3, 4, 99) if t.story == 2 else (), "v")
    )
    assert _dependencies(graph, 1, "delivered", port, S)[1] == (
        2,
        (1, 3, 4),
        (3,),
        (99,),
    )
    assert _dependencies(graph, 1, "reopened", port, S)[1] == (
        2,
        (1, 3, 4),
        (1, 3),
        (99,),
    )


def test_external_audit_parser(monkeypatch):
    from aitm_core.cli import read

    monkeypatch.setattr(
        read,
        "_read",
        lambda _, action, options, *args: (
            action,
            options.story,
            options.audit_housekeeping,
        ),
    )
    assert read.handle(
        ("story", "explain"), ("1", "--anchor", "fixture", "--audit-housekeeping")
    ) == ("explain", 1, True)
    assert read.handle(("story", "explain"), ("1", "--anchor", "fixture")) == (
        "explain",
        1,
        False,
    )


def test_outgoing_approval_uses_authenticated_closed_cycle(context):
    from hashlib import sha256

    from aitm_core.housekeeping.basis import local_basis
    from aitm_core.housekeeping.routes import Request
    from aitm_core.models.lifecycle import SigningAgent
    from aitm_core.models.operations import story_event_path
    from tests.unit.test_c28_transitions import replay

    life = replay(context).domains["lifecycle"]
    path = story_event_path(life.story_id)
    raw = context.backend.read(context.backend.snapshot(), (path,))[path]
    retro = b"Date: 2026-12-17\nCycle: 1\nOutcome: unverified\nEvidence: close\nGaps: declared\nLessons: test\n"
    previous = NS(
        retro=path.replace("events.jsonl", "retro/prior.md"),
        retro_digest=sha256(retro).hexdigest(),
        author=SigningAgent(kind="agent", session="original"),
        confidence=4,
        operation="prior",
        disposition="unverified",
    )
    install = NS(store=NS(store_uuid=S.installation), code_repository=S.repo)
    request = Request(
        install,
        context.profile,
        life,
        raw,
        None,
        context.owner,
        "exit",
        S.policy,
        1,
        "prior-tree",
        "unverified",
        (("onExit", IDS[10]), ("onExit", IDS[11])),
        previous=previous,
    )
    j = NS(read=lambda path: retro if path == previous.retro else None)
    basis, obs = local_basis(request, j)
    assert basis.accepted["retrospective"][2] == "unverified"
    assert basis.accepted["closure-session"] == "original"
    assert obs[Target(S.repo, life.story_id, "signoff")].value == (
        "original",
        life.story_id,
        "1",
        "prior-tree",
        basis.scope.evidence,
    )
    with pytest.raises(Hold, match="prior retrospective"):
        local_basis(request, NS(read=lambda p: None))


@pytest.mark.parametrize("restricted", [True, False])
def test_reopen_readback_after_reversal(restricted):
    from aitm_core.housekeeping.routes import run_exit

    b, j = Board(), journal()
    subject = Target(S.repo, 1, "blocked")
    dependent = Target(S.repo, 2, "blocked")
    b.values = {subject: Observation((), "1"), dependent: Observation((8, 9), "0")}
    base = {
        "dependencies": ((1, (), (), ()), (2, (1, 8), (8,), (9,))),
        "readback": ("blocked",),
    }
    t = traversal((IDS[-1],), b, j, base=base, restricted=restricted)
    t.intent = replace(t.intent, calls=(NS(identifier=IDS[-1], phase="onExit"),))
    if restricted:
        with pytest.raises(Hold, match="separate authorized"):
            run_exit(t)
        assert not any(kind == "write" for kind, _ in b.calls)
        b.values[dependent] = Observation((1, 8, 9), "1")
    decision, restored = run_exit(t)
    assert decision.status == "pass"
    assert t.results[0].comparisons[-1].prior.value == (1, 8, 9)
    assert t.intent.accepted == base
    assert b.calls.count(("write", dependent)) == int(not restricted)
    assert b.calls[-1] == ("read", dependent)
    assert len(restored) == 2
    t.seal(extra=restored)


@pytest.mark.parametrize("index", range(14), ids=IDS)
def test_each_failed_guard_prevents_terminal_seal(index):
    from .test_housekeeping_rules import FIELDS

    board = Board()
    board.values = {Target(S.repo, 1, k): Observation(v, "1") for k, v in OBS.items()}
    route = traversal(IDS, board, journal())
    for identifier in IDS[:index]:
        assert route.step(identifier, "onEnter").status == "pass"
    target = Target(S.repo, 1, FIELDS[index])
    board.values[target] = Observation(None, "2", complete=False)
    assert route.step(IDS[index], "onEnter").status != "pass"
    with pytest.raises(Hold, match="incomplete housekeeping traversal"):
        route.seal()
    assert not any(action == "write" for action, _ in board.calls)


@pytest.mark.parametrize("fault", ["missing", "stale", "ignored", None])
def test_signoff_batch_checks_children_before_writes_and_verifies_results(fault):
    b, j = Board(), journal()
    start = j.snapshot
    actual = Target(S.repo, 1, "actual")
    b.values = {Target(S.repo, 1, k): Observation(v, "1") for k, v in OBS.items()}
    b.values[actual] = Observation(None, "0")
    if fault in ("missing", "stale"):
        child = () if fault == "missing" else ((2, "old", S.policy, True, ("size",)),)
        b.values[Target(S.repo, 1, "child-housekeeping")] = Observation(child, "1")

    writes = []

    def apply(targets):
        writes.append(targets)
        if fault != "ignored":
            b.values[actual] = Observation(targets["actual"], "2")

    t = traversal(IDS, b, j, replace(S, kind="epic"))

    def finish(scope, operation):
        t.batch.audit.update(issue={"after": "COMPLETED"}, status={"after": "Done"})
        return True

    b.finish = finish
    t.terminal_required = True
    t.batch = NS(
        fields=("actual",),
        apply=apply,
        audit={"actual": {"before": None, "after": 1.5}},
    )
    decision = t.run()
    if fault in ("missing", "stale"):
        assert decision.status == "blocked" and not writes
        return
    assert decision.status == "pass" and not writes
    if fault:
        with pytest.raises(Hold):
            t.seal()
    else:
        pin = t.seal()
        assert len(writes) == 1
        record = verify_manifest(
            lambda _: t.manifest.content, 1, "op", pin, S.workflow, S.policy
        )
        assert len(record["results"]) == 14 and record["changes"] == t.batch.audit
        assert set(record["changes"]) == {"actual", "issue", "status"}
        assert record["actor"] and record["at"]
    assert j.snapshot == start
