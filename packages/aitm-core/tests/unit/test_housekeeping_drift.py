from dataclasses import replace

import pytest

from aitm_core.housekeeping.drift import Decision, compare, decide
from aitm_core.providers.housekeeping import Hold, Observation, Target

from .test_housekeeping_rules import S

T = Target(S.repo, 1, "rank")
A = Observation(2, "a")
B = Observation(3, "b")
C = Observation(4, "c")


@pytest.mark.parametrize(
    "base,native,live,pending,expected",
    [
        (None, A, A, None, "initial"),
        (A, A, A, None, "agreement"),
        (A, B, A, None, "native"),
        (A, A, B, None, "external"),
        (A, B, C, None, "conflict"),
        (A, B, B, None, "unverified"),
        (A, B, B, B, "pending"),
        (A, A, replace(B, complete=False), None, "unavailable"),
    ],
)
def test_compare(base, native, live, pending, expected):
    assert compare(base, native, live, pending) == expected


def decision(field="rank"):
    return Decision(
        S, replace(T, field=field), A, A, B, "operator", "tip", "receipt", "time"
    )


@pytest.mark.parametrize(
    "field,repair",
    [
        ("size", "sizing"),
        ("estimate", "sizing"),
        ("actual", "source"),
        ("signoff", "source"),
        ("blocked", "graph"),
        ("membership", "administrative"),
    ],
)
def test_protected(field, repair):
    d = decision(field)
    assert d.choices(enabled=True, frozen=False, valid=True, writable=False) == (
        "defer",
    )
    assert repair in d.warning()
    assert d.choices(enabled=True, frozen=False, valid=True, writable=True) == (
        "defer",
    )
    assert d.choices(
        enabled=True, frozen=False, valid=True, writable=True, verified_projection=True
    ) == (
        ("defer", "restore")
        if field in {"size", "estimate", "actual", "blocked"}
        else ("defer",)
    )


def test_scoped_choice():
    d = decision()
    assert d.choices(enabled=True, frozen=False, valid=True, writable=True) == (
        "defer",
        "restore",
        "adopt",
    )
    writes = []

    class Host:
        enabled = False
        frozen = False
        actor = "operator"
        current = d
        used = False

        def refresh(self, t):
            return self.current

        def handoff(self, row):
            return True

        def validate(self, row):
            return True

        def writable(self, row):
            return True

        def claim(self, *args):
            if self.used:
                raise Hold("consumed")
            self.used = True

        def apply(self, row, choice):
            writes.append(choice)

        def verify(self, row, choice):
            from unittest.mock import Mock

            current = (
                replace(row, baseline=B, native=B)
                if choice == "adopt"
                else replace(row, live=A)
            )
            current.record(Mock(read=lambda path: None), "baseline")
            return current.key

    host = Host()
    for key, value in [
        ("enabled", False),
        ("frozen", True),
        ("actor", "wrong"),
        ("current", replace(d, live=C)),
        ("current", replace(d, authorization="new")),
        ("handoff", lambda r: False),
    ]:
        host = Host()
        host.enabled = True
        setattr(host, key, value)
        with pytest.raises(Hold):
            decide(host, d, "adopt")
    assert not writes
    for choice in ("adopt", "restore", "defer"):
        host = Host()
        host.enabled = True
        decide(host, d, choice)
        with pytest.raises(Hold):
            decide(host, d, choice)
    assert writes == ["adopt", "restore"]
    host = Host()
    host.enabled = True
    host.verify = lambda row, choice: True
    with pytest.raises(Hold, match="readback"):
        decide(host, d, "restore")


def test_route():
    from aitm_core.cli.catalog import _FIXED_ROUTES

    assert _FIXED_ROUTES["reconcile-housekeeping",] == "aitm_core.cli.read"


def test_scoped_release():
    from types import SimpleNamespace

    from aitm_core.cli.dispatch import reconciliation
    from aitm_core.housekeeping.drift import Operator

    d = decision()
    effects = []
    holds = set()

    def consume(key, actor, authorization, tip, choice):
        assert (key, actor, authorization, tip) == (
            d.key,
            d.actor,
            d.authorization,
            d.tip,
        )
        if key in holds:
            raise Hold("consumed")
        holds.add(key)

    from unittest.mock import Mock

    ports = SimpleNamespace(
        verified_handoff=lambda row: True,
        external=Mock(read=lambda path: None),
        journal=Mock(read=lambda path: None),
        release_authorized=lambda r: True,
        consume=consume,
        read=lambda t: d,
        authorize=lambda r: True,
        writable=lambda r: True,
        revision=lambda r, tip: effects.append((r.live.value, tip)),
        confirm=lambda r, c: replace(r, baseline=B, native=B),
        pending=lambda r: effects.append("external"),
    )
    op = Operator(d.actor, ports, True, True)
    op.decision = lambda key: d

    def run(choice):
        return reconciliation(op, 1, d.key, choice, d.tip, d.scope.installation)

    assert run(None)[1:] == ("Defer",)
    with pytest.raises(Hold):
        run("adopt")
    op.release(d)
    assert len(run(None)) == 4
    run("adopt")
    assert effects == [(3, "tip")] and op.frozen
    assert [
        call.args[1].split("/")[-2] for call in ports.journal.put.call_args_list
    ] == ["decision", "baseline"]
    ports.external.put.assert_not_called()
    for choice in ("restore", "adopt"):
        with pytest.raises(Hold):
            run(choice)
    assert ports.journal.put.call_count == 2
    with pytest.raises(Hold):
        run("defer")
    holds.clear()
    run("defer")
    assert effects[-1] == "external"
    assert [
        call.args[1].split("/")[-2] for call in ports.external.put.call_args_list
    ] == ["decision", "pending"]
    assert ports.journal.put.call_count == 2


def test_warnings_and_stale():
    from aitm_core.housekeeping.audit import warnings

    d = decision()
    assert list(warnings([replace(d, baseline=None, live=A)])) == []
    assert compare(None, A, B) == "conflict"
    assert len(list(warnings([replace(d, baseline=None)]))) == 1
    assert list(warnings([replace(d, pending=B, native=B)])) == []
    assert compare(A, A, B, stale=True) == "stale"
    assert compare(A, A, B, declaration=True) == "declaration"
    assert len(list(warnings([d, replace(d, stale=True)]))) == 2
    for name in ("priority", "rank", "blocked", "status", "merged", "cost"):
        row = decision(name)
        assert row.choices(enabled=False, frozen=False, valid=True, writable=True) == (
            "defer",
        )
        assert (
            "adopt"
            in row.choices(enabled=True, frozen=False, valid=True, writable=True)
        ) == (name in ("rank", "priority"))


def test_receipt():
    from aitm_core.housekeeping.operations import encode

    class Store:
        files = {}

        def read(self, path):
            return self.files.get(path)

        def put(self, scope, path, data, prior):
            assert prior is None and path not in self.files
            self.files[path] = encode(data)

    j = Store()
    row = decision()
    for kind in ("baseline", "decision", "pending"):
        row.record(j, kind)
        row.record(j, kind)
    assert len(j.files) == 3


def test_first_confirmation():
    from types import SimpleNamespace

    from aitm_core.housekeeping.drift import Operator
    from aitm_core.housekeeping.operations import encode

    files = {}
    row = replace(decision(), baseline=None, live=A)
    journal = SimpleNamespace(
        read=files.get,
        put=lambda scope, path, data, prior: files.setdefault(path, encode(data)),
    )
    ports = SimpleNamespace(
        journal=journal,
        read=lambda target: row,
        authorize=lambda row: True,
        verified_handoff=lambda row: True,
    )
    host = Operator(row.actor, ports, True, False)
    key = host.confirm_baseline(row)
    assert key == host.confirm_baseline(row) and len(files) == 1
    assert host.previous(row, key) == A
    with pytest.raises(Hold):
        host.previous(replace(row, target=replace(row.target, field="priority")), key)
    row = replace(row, live=B)
    with pytest.raises(Hold):
        host.confirm_baseline(row)
    row = replace(row, baseline=A, live=A, observed_at="later")
    assert host.confirm_baseline(row) != key
    host.frozen = True
    with pytest.raises(Hold):
        host.confirm_baseline(row)
    assert len(files) == 2


def test_unrelated_defer_preserves_release():
    from unittest.mock import Mock

    from aitm_core.housekeeping.drift import Operator

    ports = Mock()
    ports.external.read.return_value = None
    ports.release_authorized.return_value = True
    row = decision()
    host = Operator(row.actor, ports, True, True)
    host.release(row)
    host.claim(decision("priority"), "defer")
    assert host.released == row.key
    host.claim(row, "defer")
    assert host.released is None
