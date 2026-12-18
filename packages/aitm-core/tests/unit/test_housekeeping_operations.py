from dataclasses import replace
from types import SimpleNamespace

import pytest

from aitm_core.housekeeping.model import Observation, Target
from aitm_core.housekeeping.operations import Intent, Journal, reconcile
from aitm_core.models.events import EventActor
from aitm_core.models.operations import (
    AuthorityOrigin,
    OperationOwner,
    WriteAuthorization,
)
from aitm_core.providers.local import LocalProjection
from aitm_core.services import ServicePorts
from aitm_core.store.memory_backend import MemoryBackend

from .test_housekeeping_rules import BASE, IDS, S

ACTUAL = Target("repo", 1, "actual")


class Board:
    def __init__(self):
        self.values = {ACTUAL: Observation(None, "0")}
        self.calls = []
        self.fail = None

    def observe(self, scope, target):
        self.calls.append(("read", target))
        return self.values[target]

    def apply(self, scope, delta, key):
        key.consume(scope, delta)
        self.calls.append(("write", delta.target))
        if self.fail == "before":
            raise TimeoutError
        assert self.values[delta.target] == delta.prior
        self.values[delta.target] = Observation(delta.desired, "1")
        if self.fail == "after":
            raise TimeoutError


def journal():
    backend = MemoryBackend(
        ports=ServicePorts(
            write_authorization=lambda *_: WriteAuthorization(
                allowed=True, origin=AuthorityOrigin.FIXTURE
            )
        )
    )
    return Journal(
        backend, backend.snapshot(), OperationOwner(actor=EventActor(kind="human"))
    )


def intent(j, *slots, scope=S, base=BASE):
    return Intent(
        scope,
        "op",
        tuple(SimpleNamespace(identifier=IDS[i], phase="onEnter") for i in slots),
        base,
        j,
    )


def run(i, b, **kw):
    return reconcile(i, ServicePorts(housekeeping=b), **kw)


@pytest.mark.parametrize("mode", ["explain", "preview", "dry-run", "replay"])
def test_preview_preserves_claim(mode):
    j = journal()
    b = Board()
    initial = j.snapshot
    i = intent(j, 4)
    assert not run(i, b, preview=True).ok
    assert j.backend.snapshot() == initial and b.calls == []
    assert run(i, b).ok
    assert run(i, b).ok
    assert b.calls.count(("write", ACTUAL)) == 1


@pytest.mark.parametrize("when", ["before", "after"])
def test_uncertain(when):
    j, b = journal(), Board()
    b.fail = when
    i = intent(j, 4)
    run(i, b)
    b.fail = None
    retry = run(i, b)
    assert retry.ok == (when == "after")
    assert b.calls.count(("write", ACTUAL)) == 1
    assert not run(replace(i, scope=replace(S, revision="other")), b).ok


def test_preview_does_not_mask_drift():
    j, b = journal(), Board()
    orig = b.observe

    def observe(s, t):
        if len(b.calls) >= 4:
            return Observation(0, "2")
        return orig(s, t)

    b.observe = observe
    report = run(intent(j, 4, 13, base=BASE | {"readback": ("actual",)}), b)
    assert not report.ok and report.results[-1].decision.status == "blocked"


def test_local_restart():
    j = journal()
    local = replace(S, mode="local")
    i = intent(j, 4, scope=local)
    assert run(i, LocalProjection(j, {})).ok
    assert LocalProjection(j, {}).observe(local, ACTUAL).value == 1.5
    assert not run(intent(j, 3, scope=local, base={}), LocalProjection(j, {})).ok


def test_partial_dependent_and_unknown():
    j, b = journal(), Board()
    a, d = Target("repo", 1, "blocked"), Target("repo", 2, "blocked")
    b.values = {a: Observation((), "0"), d: Observation((1,), "0")}
    base = BASE | {"dependencies": (*BASE["dependencies"], (2, (1,), (), ()))}
    i = intent(j, 9, base=base)
    original = b.apply

    def apply(s, delta, key):
        if delta.target == d:
            raise TimeoutError
        original(s, delta, key)

    b.apply = apply
    assert not run(i, b).ok
    assert b.values[a].value == (3, 4)
    assert not run(i, b).ok
    assert b.calls.count(("write", a)) == 1
    b.values = {Target("repo", 1, "cost"): Observation(5, "0")}
    b.fail = "before"
    assert not run(
        intent(
            journal(),
            8,
            base=BASE | {"charges": (), "exceptions": (("cost", "unpriced"),)},
        ),
        b,
    ).ok


def test_lost_send_cannot_be_repeated_by_new_operation():
    j, b = journal(), Board()
    i = intent(j, 4)
    b.fail = "before"
    assert not run(i, b).ok
    b.fail = None
    assert not run(replace(i, operation="replacement"), b).ok
    assert b.calls.count(("write", ACTUAL)) == 1


def test_retained_preview_delta_and_crash_adoption():
    import json

    from aitm_core.housekeeping.operations import effect_path

    j, b = journal(), Board()
    i = replace(intent(j, 4), retained=b.values.copy())
    before = j.snapshot
    report = run(i, b, preview=True)
    assert report.results[0].proposals[0].desired == 1.5
    assert not b.calls and before == j.snapshot
    original = b.apply

    def send(*args):
        original(*args)
        raise OSError("interrupted")

    b.apply = send
    assert not run(i, b).ok
    path = effect_path(S, ACTUAL)
    assert json.loads(j.read(path))["state"] == "claimed"
    assert run(i, b).ok
    assert json.loads(j.read(path))["state"] == "confirmed"
    assert b.calls.count(("write", ACTUAL)) == 1


def test_local_fields_read_fresh_authority():
    from aitm_core.providers.housekeeping import Hold

    j = journal()
    local = replace(S, mode="local")
    t = Target("repo", 1, "size")
    fields = {t: Observation("S", "1")}
    port = LocalProjection(j, fields)
    assert not run(intent(j, 2, scope=local), port).ok
    fields[t] = lambda: Observation("M", "2")
    assert run(intent(j, 2, scope=local), port).ok
    with pytest.raises(Hold):
        port.observe(S, t)
    with pytest.raises(Hold):
        port.observe(local, Target("repo", 1, "missing"))


def test_refused_prepare_remains_unsent():
    import json

    from aitm_core.housekeeping.operations import effect_path
    from aitm_core.providers.housekeeping import Hold

    j, b = journal(), Board()
    i = intent(j, 4)
    attempts = []

    def refuse(scope, delta):
        attempts.append(delta)
        raise Hold("manual repair")

    b.prepare_send = refuse
    for _ in range(2):
        assert not run(i, b).ok
        assert "state" not in json.loads(j.read(effect_path(S, ACTUAL)))
    assert len(attempts) == 2 and ("write", ACTUAL) not in b.calls
    b.prepare_send = lambda s, d: lambda key: b.apply(s, d, key)
    assert run(i, b).ok
