from dataclasses import replace
from types import SimpleNamespace

import pytest
from aitm_core.housekeeping.model import Delta, Facts, Scope, Target
from aitm_core.housekeeping.rules import evaluate
from aitm_core.providers.housekeeping import Claim, Hold
from test_host import Exchange, scope

from aitm_github.host import Host
from aitm_github.housekeeping import Binding, Page, Projection, parse_table

S = Scope(
    "install",
    scope().repository,
    1,
    "project",
    "item",
    "cycle",
    1,
    "rev",
    "graph",
    "a" * 64,
    "workflow",
    "evidence",
    0,
    100,
    "delivered",
    "hosted",
)
T = Target(S.repo, 1, "actual")
P = Target(S.repo, 1, "linked-pr")


class Board:
    def __init__(self):
        self.rows = {
            T: Page("issue", "item", "Actual-id", "NUMBER", "1", (2.0,)),
            P: Page("issue", "item", "links", "RELATION", "1", (1,), "next"),
        }
        self.writes = []
        self.second = Page("issue", "item", "links", "RELATION", "1", (2,))

    def page(self, target, cursor):
        return self.second if cursor else self.rows[target]

    def compare(self, target, prior, desired, request):
        assert self.rows[target].version == prior
        self.writes.append((target, request))
        self.rows[target] = replace(self.rows[target], version="2", values=(desired,))


def fixture():
    board = Board()
    ex = Exchange()
    port = Projection(
        Host(scope(), ex, lambda *_: pytest.fail("second claim")),
        board,
        {
            T: Binding("issue", "item", "Actual-id", "NUMBER"),
            P: Binding("issue", "item", "links", "RELATION"),
        },
    )
    return port, board, ex


def test_conditional_write():
    port, b, _ = fixture()
    assert port.observe(S, P).value == (1, 2)
    delta = Delta(T, port.observe(S, T), 3.5)
    claim = Claim("key", S, delta)
    port.apply(S, delta, claim)
    assert port.observe(S, T).value == 3.5
    with pytest.raises(Hold):
        port.apply(S, delta, claim)
    assert len(b.writes) == 1


@pytest.mark.parametrize(
    "error", ["item", "scope", "malformed", "partial", "version", "denied"]
)
def test_refuse_unqualified(error):
    port, b, ex = fixture()
    delta = Delta(T, port.observe(S, T), 3.5)
    if error == "item":
        b.rows[T] = replace(b.rows[T], item="other")
    if error == "scope":
        b.rows[T] = replace(b.rows[T], issue="foreign")
    if error == "malformed":
        b.rows[T] = replace(b.rows[T], values=(True,))
    if error == "partial":
        b.rows[T] = replace(b.rows[T], complete=False)
    if error == "version":
        b.rows[T] = replace(b.rows[T], version="2")
    if error == "denied":
        ex.repo["permissions"]["push"] = False
    with pytest.raises(Hold):
        port.apply(S, delta, Claim("key", S, delta))
    assert not b.writes


def test_overflow_child_is_read_only():
    port, b, _ = fixture()
    b.rows[P] = replace(b.rows[P], values=tuple(range(1, 11)), cursor=None)
    scope = replace(S, kind="epic")
    basis = {
        "ledger": tuple((S.repo, i, "main", str(i)) for i in range(1, 13)),
        "native-limit": 10,
        "children": (2,),
        "child-links": ((2, tuple(range(1, 13))),),
    }
    call = SimpleNamespace(identifier="core.closeout.update-linked-pr", phase="onEnter")

    child = Target(S.repo, 2, "child-links")
    port.bindings[child] = Binding("other", "child", "links", "RELATION")
    b.rows[child] = Page(
        "other", "child", "links", "RELATION", "1", tuple(range(1, 12))
    )

    def check():
        return evaluate(
            call, Facts(scope, basis, {t: port.observe(scope, t) for t in (P, child)})
        )

    assert check().decision.status == "blocked" and not check().proposals
    b.rows[child] = replace(b.rows[child], values=tuple(range(1, 13)))
    assert check().decision.status == "pass" and not b.writes


def test_table():
    assert parse_table("""## Agent Cost
| Actor | Scope | Cached input | New input | Output | Pricing basis | Cutoff |
|---|---|---|---|---|---|---|
| Codex | 1 | 2 | Unknown | 0 | v1 | 100 |
""") == (("Codex", "1", 2, None, 0, "v1", 100),)


def test_round_trip_partial_timeout_and_retry():
    from aitm_core.housekeeping.operations import Intent, Journal, reconcile
    from aitm_core.machine.housekeeping import HOUSEKEEPING
    from aitm_core.models.events import EventActor
    from aitm_core.models.operations import (
        AuthorityOrigin,
        OperationOwner,
        WriteAuthorization,
    )
    from aitm_core.services import ServicePorts
    from aitm_core.store.memory_backend import MemoryBackend

    port, b, _ = fixture()
    fields = {
        "linked-pr": ("RELATION", (42,)),
        "actual": ("NUMBER", 1.5),
        "actual-coverage": ("TEXT", "Verified"),
        "disposition": ("TEXT", "Complete"),
        "cost": ("NUMBER", 1.0),
        "blocked": ("RELATION", (4,)),
    }
    for name, (kind, _) in fields.items():
        t = Target(S.repo, 1, name)
        b.rows[t] = Page(
            "issue", "item", name, kind, "1", () if kind == "RELATION" else (None,)
        )
        port.bindings[t] = Binding("issue", "item", name, kind)
    dep = Target(S.repo, 2, "blocked")
    b.rows[dep] = Page("other", "dep", "blocked", "RELATION", "1", (1, 5))
    port.bindings[dep] = Binding("other", "dep", "blocked", "RELATION")

    def compare(t, prior, desired, request):
        old = b.rows[t]
        assert prior == old.version
        b.writes.append(t)
        b.rows[t] = replace(
            old, version="2", values=desired if old.kind == "RELATION" else (desired,)
        )
        if t.field == "cost":
            raise TimeoutError

    b.compare = compare
    ports = ServicePorts(
        housekeeping=port,
        write_authorization=lambda *_: WriteAuthorization(
            allowed=True, origin=AuthorityOrigin.FIXTURE
        ),
    )
    backend = MemoryBackend(ports=ports)
    j = Journal(
        backend, backend.snapshot(), OperationOwner(actor=EventActor(kind="human"))
    )
    s = replace(S, cutoff=5400000)
    calls = tuple(
        SimpleNamespace(identifier=check.id, phase="onEnter")
        for check in HOUSEKEEPING
        if check.target or check.key == "verify-readback"
    )
    basis = {
        "ledger": ((S.repo, 42, "main", "rev"),),
        "timing": (1, "cycle", ((0, s.cutoff),), (), False, (), True),
        "series": ("estimated", "USD", 2),
        "charges": (("a", 1, "estimated", "USD", s.cutoff, 100, ((1, 100),)),),
        "options": (("delivered", "Complete"),),
        "dependencies": ((1, (4,), (4,), ()), (2, (1, 5), (5,), ())),
        "readback": tuple(fields),
    }
    i = Intent(s, "controlled", calls, basis, j)
    b.rows[T] = replace(b.rows[T], complete=False)
    assert not reconcile(i, ports).ok and b.writes == [P]
    b.rows[T] = replace(b.rows[T], complete=True)
    report = reconcile(i, ports)
    assert report.ok, report.results[-1].decision.reason
    assert len(report.results[-1].comparisons) == 7
    for name, (_, expected) in fields.items():
        assert port.observe(s, Target(s.repo, 1, name)).value == expected
    assert port.observe(s, dep).value == (5,)
    assert reconcile(i, ports).ok and len(b.writes) == 7


@pytest.mark.parametrize("story", range(1199, 1212))
def test_external_bootstrap_incident(story):
    from aitm_core.housekeeping.timing import measure

    s = replace(S, story=story, cutoff=105549000)
    port, b, _ = fixture()
    for field, kind, value in (
        ("actual", "NUMBER", (None,)),
        ("actual-coverage", "TEXT", (None,)),
        ("linked-pr", "RELATION", ()),
    ):
        t = Target(S.repo, story, field)
        b.rows[t] = Page("issue", "item", field, kind, "1", value)
        port.bindings[t] = Binding("issue", "item", field, kind)
        assert not port.observe(s, t).value
    if story == 1199:
        timing = (
            1199,
            s.cycle,
            ((0, 105549000),),
            (),
            True,
            ("operator pauses unknown",),
            False,
        )
        assert measure(s, timing, "manual reconstruction") == (29.3192, "Partial")
        with pytest.raises(ValueError):
            measure(s, (*timing[:-1], True), "manual reconstruction")
    assert not b.writes


def test_controlled_audit_reader():
    from aitm_github.backlog import Backlog

    port, _, _ = fixture()
    reader = Backlog(port.host, audit_reader=lambda n: (S, port))
    assert reader.housekeeping_audit(1) == (S, port)
    with pytest.raises(ValueError):
        Backlog(port.host).housekeeping_audit(1)
