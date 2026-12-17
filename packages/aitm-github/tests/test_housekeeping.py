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
        "child-links": tuple(range(1, 12)),
    }
    call = SimpleNamespace(identifier="core.closeout.update-linked-pr", phase="onEnter")

    def check():
        return evaluate(call, Facts(scope, basis, {P: port.observe(scope, P)}))

    assert check().decision.status == "blocked" and not check().proposals
    basis["child-links"] = tuple(range(1, 13))
    assert check().decision.status == "pass" and not b.writes


def test_table():
    assert parse_table("""## Agent Cost
| Actor | Scope | Cached input | New input | Output | Pricing basis | Cutoff |
|---|---|---|---|---|---|---|
| Codex | 1 | 2 | Unknown | 0 | v1 | 100 |
""") == (("Codex", "1", 2, None, 0, "v1", 100),)
