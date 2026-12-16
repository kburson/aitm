"""Controlled callback traces, private journal and independently pinned records."""

import json
from hashlib import sha256

import pytest

from aitm_usage.effort.metrics_host import MetricsHost
from aitm_usage.effort.metrics_journal import MetricsJournal
from aitm_usage.sqlite_storage import SQLiteStorage


def wire(kind, /, **record):
    return json.dumps(
        dict(version="aitm.metrics/v2", kind=kind, record=record),
        sort_keys=True,
        separators=(",", ":"),
    ).encode()


def body(raw):
    return json.loads(raw)["record"]


def plan(story=1, revision="a", **extra):
    return wire(
        "PlanRevision",
        scope=dict(project="p", root=story, story=story, tree="f" * 64),
        cycle="c",
        revision=revision * 64,
        effective_ms=story * 10,
        acknowledgment="b" * 64,
        clock="utc",
        producers=["desktop"],
        routes=["channel"],
        integration_owner="worker",
        assignments=[
            dict(
                assignment="a", story=story, actor="worker", role="lead", attempt="try1"
            )
        ],
        **extra,
    )


P = plan()
SESSION = "/private/native/session"


def fact(kind="pickup", previous=None, p=P, **changes):
    r = body(p)
    seq = body(previous)["sequence"] + 1 if previous else 1
    identity = f"s{r['scope']['story']}_{seq}"
    row = dict(
        scope=r["scope"],
        plan=r["revision"],
        cycle="c",
        attempt="try1",
        producer="desktop",
        sequence=seq,
        previous=sha256(previous).hexdigest() if previous else None,
        event=identity,
        occurrence=identity,
        source="1" * 64,
        payload="2" * 64,
        kind=kind,
        at_ms=r["effective_ms"] + seq - 1,
        clock="utc",
        precision="ms",
        actor="worker",
        assignment="a",
        route="channel",
        operation="send",
    )
    return wire("Fact", **(row | changes))


class Pins:
    def __init__(self):
        self.allowed = {P}
        self.expected = None

    def authorize(self, record):
        return record in self.allowed

    def checkpoint(self, plan, producer):
        return self.expected


class Endpoint:
    def __init__(self):
        self.records = {}
        self.flush = None

    def observe(self, plan, occurrence):
        return self.records.get(occurrence)

    def terminal(self, plan, producer):
        return self.flush


@pytest.fixture
def trace():
    with SQLiteStorage.memory() as db:
        pins = Pins()
        observer = Endpoint()

        def host(enabled=True, endpoint=observer):
            return MetricsHost(
                MetricsJournal(db, pins),
                endpoint,
                lambda p: {"desktop": SESSION} if enabled else None,
            )

        def supply(row):
            pins.allowed.add(row)
            key = body(row)["occurrence"]
            observer.records[key] = row
            return key

        supply(fact())
        yield host, pins, observer, supply


def accept(h, p=P, session=SESSION):
    return h.accept(
        p,
        {"desktop": session},
        f"s{body(p)['scope']['story']}_1",
        body(p)["effective_ms"],
    )


def test_opt_in_and_missing_pickup(trace):
    host, pins, observer, supply = trace
    assert accept(host(False)) == "disabled"
    assert accept(host(), session="unrelated") == "disabled"
    assert accept(host(endpoint=None)) == "observer_gap"
    observer.records.clear()
    assert accept(host()) == "missing_pickup"
    assert host().journal.read(P, "desktop", 0) == ()


def test_lost_receipt_restarts_without_resending_or_redating(trace):
    host, pins, observer, supply = trace
    h = host()
    assert accept(h) == "stored"
    chain = [fact()]
    for kind in (
        "approval_request",
        "owner_block_start",
        "tool_start",
        "tool_end",
        "approval_grant",
        "owner_block_end",
        "issue_close",
        "verification",
    ):
        chain.append(fact(kind, chain[-1]))
        assert h.capture(P, supply(chain[-1])) == "stored"
    assert "missing_ack" in h.gaps(P)
    intent = fact("notification", chain[-1])
    key = supply(intent)
    calls = []

    def send():
        assert host().journal.read(P, "desktop", len(chain)) == (intent,)
        calls.append(key)
        raise TimeoutError

    with pytest.raises(TimeoutError):
        h.dispatch(P, key, send)
    assert host().dispatch(P, key, send) == "duplicate"
    assert calls == [key]
    assert host().capture(P, "s1_11") == "observer_gap"
    ack = fact("channel_ack", intent, causes=["s1_10"], at_ms=57)
    assert host().capture(P, supply(ack)) == "stored"
    assert host().capture(P, supply(ack)) == "duplicate"
    assert host().journal.read(P, "desktop", 10) == (ack,)
    assert host().gaps(P) == ("missing_flush",)
    pins.expected = observer.flush = wire(
        "Checkpoint",
        scope=body(P)["scope"],
        cycle="c",
        producer="desktop",
        plan="a" * 64,
        sequence=11,
        head=sha256(ack).hexdigest(),
        cutoff_ms=60,
    )
    assert host().gaps(P) == ()
    observer.flush = None
    assert host().gaps(P) == ("missing_flush",)
    observer.flush = pins.expected = wire(
        "Checkpoint", **(body(pins.expected) | dict(sequence=14))
    )
    assert "checkpoint_conflict" in host().gaps(P)


def test_forks_shifts_and_private_payloads(trace):
    host, pins, observer, supply = trace
    h = host()
    assert accept(h) == "stored"
    assert accept(h) == "duplicate"
    assert h.journal.append(fact("issue_close", fact())) == "quarantined"
    for row in [
        fact(at_ms=11),
        fact(event="fork"),
        fact("issue_close", fact(), at_ms=9),
        fact("issue_close", fact(), previous_invalid="canary"),
        fact("channel_ack", fact()),
        fact("tool_start", fact(), occurrence="s1_1"),
        fact("tool_start", fact(), actor=SESSION),
    ]:
        pins.allowed.add(row)
        assert h.journal.append(row) == "quarantined"
    assert "quarantined" in host().gaps(P)
    assert h.journal.read(P, "desktop", 0) == (fact(),)
    assert SESSION.encode() not in fact()


def test_session_switch_is_prospective_only(trace):
    host, pins, observer, supply = trace
    h = host()
    assert accept(h) == "stored"
    b = plan(2, "b")
    pins.allowed.add(b)
    supply(fact(p=b))
    assert accept(h, b) == "switch_gap"
    assert accept(host(), b) == "switch_gap"
    assert "switch_gap" in host().gaps(b)
    assert "switch_gap" in host(False).gaps(P)
    assert h.journal.db.execute("SELECT boundary FROM switches").fetchall() == [(20,)]
    assert h.capture(P, supply(fact("tool_start", fact(), at_ms=20))) == "quarantined"
    corrected = plan(2, "c", predecessor="a" * 64)
    pins.allowed.add(corrected)
    supply(fact(p=corrected))
    assert accept(host(), corrected) == "switch_gap"
    assert h.journal.read(b, "desktop", 0) == ()


def test_acknowledged_switch(trace):
    host, pins, observer, supply = trace
    h = host()
    assert accept(h) == "stored"
    b = plan(2, "b", predecessor="a" * 64)
    pins.allowed.add(b)
    supply(fact(p=b))
    assert accept(h, b) == "stored"
    assert h.journal.read(b, "desktop", 0) == (fact(p=b),)


def test_revocation_and_wrong_observer_response(trace):
    host, pins, observer, supply = trace
    assert accept(host()) == "stored"
    key = supply(fact("tool_start", fact()))
    assert host(False).capture(P, key) == "disabled"
    assert host(endpoint=None).capture(P, key) == "observer_gap"
    assert host().dispatch(P, key, pytest.fail) == "quarantined"
    observer.records[key] = fact()
    assert host().capture(P, key) == "quarantined"
    assert host().journal.read(P, "desktop", 1) == ()


def test_unpinned_switch_closes_previous_binding(trace):
    host, pins, observer, supply = trace
    assert accept(host()) == "stored"
    b = plan(2, "b", predecessor="a" * 64)
    supply(fact(p=b))
    assert accept(host(), b) == "switch_gap"
    pins.allowed.add(b)
    assert accept(host(), b) == "switch_gap"
    assert (
        host().capture(P, supply(fact("tool_start", fact(), at_ms=20))) == "quarantined"
    )


def test_different_occurrence_cannot_resend_intent_or_substitute_receipt(trace):
    host, pins, observer, supply = trace
    assert accept(host()) == "stored"
    intent = fact("notification", fact())
    assert host().dispatch(P, supply(intent), lambda: None) == "stored"
    assert (
        host().dispatch(P, supply(fact("notification", intent)), pytest.fail)
        == "quarantined"
    )
    assert (
        host().capture(P, supply(fact("channel_ack", intent, causes=["wrong"])))
        == "quarantined"
    )


def test_terminal_fork_and_missing_range_survive_restart(trace):
    host, pins, observer, supply = trace
    assert accept(host()) == "stored"
    pins.expected = observer.flush = wire(
        "Checkpoint",
        scope=body(P)["scope"],
        cycle="c",
        producer="desktop",
        plan="a" * 64,
        sequence=3,
        head="d" * 64,
        cutoff_ms=60,
    )
    assert "desktop_2_3" in host().gaps(P)
    observer.flush = None
    assert "desktop_2_3" in host().gaps(P)
    observer.flush = pins.expected = wire(
        "Checkpoint",
        **(body(pins.expected) | dict(sequence=1, head=sha256(fact()).hexdigest())),
    )
    assert "checkpoint_conflict" in host().gaps(P)


def test_noncanonical_enrollment_and_wrong_scope(trace):
    host, pins, observer, supply = trace
    h = host()
    for raw in (
        P + b"\n",
        plan(2, "b"),
        wire(
            "PlanRevision",
            **(
                body(P)
                | {"assignments": [body(P)["assignments"][0] | dict(exclusive=True)]}
            ),
        ),
    ):
        with pytest.raises(ValueError):
            h.journal.enroll(raw)
    assert accept(h) == "stored"
    for row in [
        fact("tool_start", fact(), actor="wrong"),
        fact("tool_start", fact(), precision="sec"),
        fact("tool_start", fact(), clock="other"),
        fact("tool_start", fact(), route="other"),
        fact("tool_start", fact(), sequence=True),
    ]:
        pins.allowed.add(row)
        assert h.journal.append(row) == "quarantined"


def test_switch_clock_reversal_preserves_old_trace(trace):
    host, pins, observer, supply = trace
    h = host()
    assert accept(h) == "stored"
    b = plan(2, "b", predecessor="a" * 64)
    pins.allowed.add(b)
    assert h.accept(b, {"desktop": SESSION}, "s2_1", 9) == "switch_gap"
    assert h.capture(P, supply(fact("tool_start", fact()))) == "stored"
    assert "clock_reversal" in host().gaps(P)


def test_malformed_observation_is_held_without_leaking_content(trace):
    host, pins, observer, supply = trace
    journal = host().journal
    journal.enroll(P)
    assert accept(host()) == "stored"
    observer.records["extra"] = fact(
        "tool_start", fact(), occurrence="extra", message="canary", path=SESSION
    )
    assert host().capture(P, "extra") == "quarantined"
    assert "quarantined" in host().gaps(P)
    assert "disabled" in host(False).gaps(P)
    export = journal.read(P, "desktop", 0)
    assert export == (fact(),)
    assert b"canary" not in b"".join(export) and SESSION.encode() not in b"".join(
        export
    )


def test_session_watch_selection_requires_current_generation_and_consent():
    from contextlib import nullcontext
    from uuid import UUID

    from aitm_usage.effort.metrics_host import SessionSelection
    from aitm_usage.effort.session import SessionStore

    with SQLiteStorage.memory() as db:
        db.executescript("""
        CREATE TABLE session_project(remote TEXT);
        INSERT INTO session_project VALUES (NULL);
        CREATE TABLE session_selections(session TEXT PRIMARY KEY, story INTEGER, epic INTEGER);
        CREATE TABLE session_selection_generations(session TEXT PRIMARY KEY, generation INTEGER);
        """)
        session = UUID(int=1)
        store = SessionStore.__new__(SessionStore)
        store._transaction = lambda: nullcontext(db)
        enabled = True
        selected = SessionSelection(
            store, P, {"desktop": (session, 1)}, lambda: enabled
        )
        assert selected(P) is None
        store._select(db, session, 1, "local", epic=None)
        assert selected(P) == {"desktop": str(session)}
        assert selected(plan(2, "b")) is None
        enabled = False
        assert selected(P) is None
        enabled = True
        store._select(db, session, 2, "local", epic=None)
        store._select(db, session, 1, "local", epic=None)
        assert selected(P) is None
        store._select(db, session, 2, "local", epic=9)
        child = SessionSelection(
            store, revised(), {"desktop": (session, 4)}, lambda: True
        )
        assert child(revised()) is None
        store._select(db, session, 2, "local", epic=1)
        child = SessionSelection(
            store, revised(), {"desktop": (session, 5)}, lambda: True
        )
        assert child(revised()) == {"desktop": str(session)}


def test_child_pickup_and_handoff_are_distinct_from_root(trace):
    host, pins, observer, supply = trace
    h = host()
    scope = body(P)["scope"] | dict(parents=[[2, 1]])
    roster = body(P)["assignments"]
    p = wire(
        "PlanRevision",
        **(
            body(P)
            | dict(
                scope=scope,
                assignments=roster
                + [roster[0] | dict(story=2, assignment="child", exclusive=False)],
            )
        ),
    )
    pins.allowed.add(p)
    first = fact(p=p)
    supply(first)
    assert accept(h, p) == "stored"

    def child(kind, previous, **extra):
        return fact(
            kind,
            previous,
            p=p,
            scope=scope | dict(story=2),
            assignment="child",
            **extra,
        )

    pickup = child("pickup", first)
    intent = child("notification", pickup)
    receipt = child("handoff_ack", intent, causes=["s1_3"])
    for event in (pickup, intent, receipt):
        assert h.capture(p, supply(event)) == "stored"
    assert "missing_ack" in h.gaps(p)


def test_root_cannot_end_on_consumer_receipt(trace):
    host, pins, observer, supply = trace
    assert accept(host()) == "stored"
    intent = fact("notification", fact())
    assert host().dispatch(P, supply(intent), lambda: None) == "stored"
    wrong = fact("handoff_ack", intent, causes=["s1_2"])
    assert host().capture(P, supply(wrong)) == "quarantined"
    assert "missing_ack" in host().gaps(P)


def test_producer_and_effective_start_are_bound_before_work(trace):
    host, pins, observer, supply = trace
    h = host()
    assert h.capture(P, supply(fact("tool_start", fact()))) == "disabled"
    assert h.accept(P, {"desktop": SESSION}, "s1_1", 15) == "quarantined"
    assert "missing_pickup" in h.gaps(P)
    for row in (fact(at_ms=12), fact(producer="another"), fact("tool_start", at_ms=15)):
        pins.allowed.add(row)
        assert h.journal.append(row) == "quarantined"
    assert h.journal.read(P, "desktop", 0) == ()


def test_missing_observer_cannot_leave_prior_session_open(trace):
    host, pins, observer, supply = trace
    assert accept(host()) == "stored"
    b = plan(2, "b", predecessor="a" * 64)
    pins.allowed.add(b)
    assert accept(host(endpoint=None), b) == "observer_gap"
    assert (
        host().capture(P, supply(fact("tool_start", fact(), at_ms=21))) == "quarantined"
    )
    delayed = fact(p=b, at_ms=25)
    assert host().capture(b, supply(delayed)) == "disabled"
    assert "missing_pickup" in host().gaps(b)


def test_offline_endpoint_defers_recovery(trace):
    host, pins, observer, supply = trace

    class Offline:
        def observe(self, plan, occurrence):
            raise TimeoutError

        def terminal(self, plan, producer):
            raise TimeoutError

    h = host(endpoint=Offline())
    assert accept(h) == "observer_gap"
    assert "missing_flush" in h.gaps(P)
    assert accept(host()) == "stored"
    assert "missing_flush" in h.gaps(P)


def revised(revision="b", previous=P, at=30):
    p = body(previous)
    owner = p["assignments"][0]
    return wire(
        "PlanRevision",
        **(
            p
            | dict(
                scope=p["scope"] | dict(tree=revision * 64, parents=[[2, 1]]),
                revision=revision * 64,
                predecessor=p["revision"],
                effective_ms=at,
                assignments=[owner, owner | dict(story=2, assignment="child")],
            )
        ),
    )


def observed(p, key, kind, previous=None, **extra):
    return fact(kind, previous, p=p, event=key, occurrence=key, **extra)


def test_continuation_preserves_authentic_pickup_across_revisions(trace):
    host, pins, observer, supply = trace
    assert accept(host()) == "stored"
    b = revised()
    c = revised("c", b, 50)
    pins.allowed.update({b, c})
    roster = {"desktop": SESSION}
    assert host().accept(b, roster, None, 30) == "stored"
    assert host().accept(b, roster, None, 30) == "duplicate"
    assert "missing_pickup" not in host().gaps(b)
    assert "missing_pickup_2" in host().gaps(b)
    work = observed(b, "b1", "tool_start")
    assert host().capture(b, supply(work)) == "stored"
    assert host().capture(b, supply(work)) == "duplicate"
    child = dict(assignment="child", scope=body(b)["scope"] | dict(story=2))
    pickup = observed(b, "b2", "pickup", work, **child)
    assert host().capture(b, supply(pickup)) == "stored"
    assert "missing_ack_2" in host().gaps(b)
    assert host().accept(c, roster, None, 50) == "stored"
    child["scope"] = body(c)["scope"] | dict(story=2)
    progress = observed(c, "c1", "tool_end", **child)
    assert host().capture(c, supply(progress)) == "stored"
    assert host().journal.read(P, "desktop", 0) == (fact(),)
    assert host().journal.read(b, "desktop", 0) == (work, pickup)
    assert host().journal.read(c, "desktop", 0) == (progress,)
    assert "missing_pickup_2" not in host().gaps(c)
    assert (
        host().capture(c, supply(observed(c, "c2", "pickup", progress, **child)))
        == "quarantined"
    )
    assert (
        host().capture(b, supply(observed(b, "b3", "merge", pickup, at_ms=50)))
        == "quarantined"
    )


def test_revision_requires_verified_parent_and_no_second_root_pickup(trace):
    host, pins, observer, supply = trace
    assert accept(host()) == "stored"
    b = revised()
    pins.allowed.add(b)
    assert host().journal.bind(b, {"desktop": SESSION}, 30)
    fake = observed(b, "b1", "pickup")
    assert host().capture(b, supply(fake)) == "quarantined"
    child = dict(assignment="child", scope=body(b)["scope"] | dict(story=2))
    assert (
        host().capture(b, supply(observed(b, "child", "tool_start", **child)))
        == "quarantined"
    )
    pins.allowed.remove(fact())
    assert host().capture(b, supply(observed(b, "b2", "merge"))) == "quarantined"
    assert "authority_gap" in host().gaps(b)
    assert "authority_gap" in host().gaps(P)


def test_unrelated_plan_cannot_reuse_occurrence_or_event(trace):
    host, pins, observer, supply = trace
    assert accept(host()) == "stored"
    b = plan(2, "b", predecessor="a" * 64)
    pins.allowed.add(b)
    assert host().journal.bind(b, {"desktop": SESSION}, 20)
    for row in (fact(p=b, event="s1_1"), fact(p=b, occurrence="s1_1")):
        pins.allowed.add(row)
        assert host().journal.append(row) == "quarantined"
    assert host().capture(b, supply(fact(p=b))) == "stored"


def test_receipt_is_unique_even_after_revision(trace):
    host, pins, observer, supply = trace
    assert accept(host()) == "stored"
    intent = fact("notification", fact())
    assert host().dispatch(P, supply(intent), lambda: None) == "stored"
    b = revised()
    pins.allowed.add(b)
    assert host().accept(b, {"desktop": SESSION}, None, 30) == "stored"
    assert (
        host().dispatch(b, supply(observed(b, "second", "notification")), pytest.fail)
        == "quarantined"
    )
    receipt = observed(b, "ack", "channel_ack", causes=["s1_2"])
    assert host().capture(b, supply(receipt)) == "stored"
    assert host().capture(b, supply(receipt)) == "duplicate"
    delayed = observed(b, "later", "channel_ack", receipt, causes=["s1_2"], at_ms=51)
    assert host().capture(b, supply(delayed)) == "quarantined"
    assert host().journal.read(b, "desktop", 0) == (receipt,)


def test_authenticated_fork_and_in_window_clock_reversal(trace):
    host, pins, observer, supply = trace
    assert accept(host()) == "stored"
    second = fact("merge", fact())
    assert host().capture(P, supply(second)) == "stored"
    fork = observed(P, "fork", "issue_close", fact())
    assert host().capture(P, supply(fork)) == "quarantined"
    wrong_head = wire(
        "Fact", **(body(fact("issue_close", second)) | dict(previous="d" * 64))
    )
    assert host().capture(P, supply(wrong_head)) == "quarantined"
    assert (
        host().capture(P, supply(fact("issue_close", second, at_ms=10)))
        == "quarantined"
    )
    assert "clock_reversal" in host().gaps(P)
    assert host().journal.read(P, "desktop", 0) == (fact(), second)


def test_failed_admission_does_not_bind_bad_boundary_or_unknown_plan(trace):
    host, pins, observer, supply = trace
    assert host().accept(P, {"desktop": SESSION}, "s1_1", 15) == "quarantined"
    assert accept(host()) == "stored"
    unknown = plan(2, "c")
    assert host().journal.append(fact(p=unknown)) == "quarantined"
    assert not host().journal.reasons(unknown)
    pins.allowed.remove(P)
    assert "authority_gap" in host().gaps(P)


def test_authorized_but_invalid_tree_is_refused(trace):
    host, pins, observer, supply = trace
    for edges in ([[2, 1], [2, 3]], [[2, 3], [3, 2]], [[3, 2]], [[1, 2]]):
        p = wire(
            "PlanRevision",
            **(body(P) | dict(scope=body(P)["scope"] | dict(parents=edges))),
        )
        pins.allowed.add(p)
        with pytest.raises(ValueError):
            host().journal.enroll(p)


def test_core_roundtripped_exchange_fixture(trace):
    """Sanitized packets verified byte-for-byte by Core's decode_record and encode_record."""
    from pathlib import Path

    packets = json.loads(
        (Path(__file__).parent / "fixtures" / "metrics-v2.json").read_text()
    )
    plan, pickup, checkpoint = (s.encode() for s in packets)
    host, pins, observer, supply = trace
    pins.allowed.add(plan)
    supply(pickup)
    pins.expected = observer.flush = checkpoint
    assert accept(host(), plan) == "stored"
    assert host().journal.read(plan, "desktop", 0) == (pickup,)
    assert host().gaps(plan) == ("missing_ack",)


def test_invalid_continuation_cannot_close_valid_successor(trace):
    host, pins, observer, supply = trace
    assert accept(host()) == "stored"
    roster = {"desktop": SESSION}
    b = revised()
    fork = revised("c", P, 40)
    pins.allowed.update({b, fork})
    assert host().accept(b, roster, None, 30) == "stored"
    assert host().accept(fork, roster, None, 40) == "switch_gap"
    assert host().capture(b, supply(observed(b, "new", "merge", at_ms=42))) == "stored"


def test_missing_endpoint_cannot_lock_in_unobserved_boundary(trace):
    host, pins, observer, supply = trace
    assert (
        host(endpoint=None).accept(P, {"desktop": SESSION}, "s1_1", 20)
        == "observer_gap"
    )
    assert accept(host()) == "stored"
    assert host().accept(P, {"desktop": SESSION}, None, 10) == "switch_gap"


def test_unauthenticated_pickup_cannot_lock_in_boundary(trace):
    host, pins, observer, supply = trace
    observer.records["s1_1"] = fact(at_ms=14)
    assert host().accept(P, {"desktop": SESSION}, "s1_1", 14) == "quarantined"
    supply(fact())
    assert accept(host()) == "stored"


def test_same_revision_second_receipt_with_new_identity(trace):
    host, pins, observer, supply = trace
    assert accept(host()) == "stored"
    intent = fact("notification", fact())
    assert host().dispatch(P, supply(intent), lambda: None) == "stored"
    ack = fact("channel_ack", intent, causes=["s1_2"])
    assert host().capture(P, supply(ack)) == "stored"
    assert (
        host().capture(P, supply(fact("channel_ack", ack, causes=["s1_2"])))
        == "quarantined"
    )
    assert host().journal.read(P, "desktop", 2) == (ack,)


def test_closed_plan_replay_never_reopens_or_poisons_lineage(trace):
    host, pins, observer, supply = trace
    assert accept(host()) == "stored"
    b = revised()
    pins.allowed.add(b)
    roster = {"desktop": SESSION}
    assert host(endpoint=None).accept(b, roster, None, 30) == "observer_gap"
    assert host().accept(b, roster, None, 30) == "stored"
    assert accept(host()) == "duplicate"
    assert "switch_gap" not in host().gaps(b)
    assert host().capture(P, supply(fact("merge", fact(), at_ms=31))) == "quarantined"


def test_rejected_pickup_identity_does_not_enroll_session(trace):
    host, pins, observer, supply = trace
    assert accept(host()) == "stored"
    b = plan(2, "b", predecessor="a" * 64)
    pins.allowed.add(b)
    supply(fact(p=b, event="s1_1"))
    assert accept(host(), b) == "quarantined"
    assert not host().journal.registered(b, {"desktop": SESSION})
    supply(fact(p=b))
    assert accept(host(), b) == "stored"


def test_core_host_trace_without_worker_assignments(trace):
    """Core encode_record bytes for a producer observing a root and child."""
    from pathlib import Path

    packets = json.loads(
        (Path(__file__).parent / "fixtures" / "metrics-host-v2.json").read_text()
    )
    plan, *events, checkpoint = (s.encode() for s in packets)
    host, pins, observer, supply = trace
    pins.allowed.add(plan)
    pins.expected = observer.flush = checkpoint
    assert host().accept(plan, {"desktop": SESSION}, supply(events[0]), 10) == "stored"
    assert "missing_pickup_2" in host().gaps(plan)
    for row in events[1:]:
        assert host().capture(plan, supply(row)) == "stored"
    assert host().journal.read(plan, "desktop", 0) == tuple(events)
    assert host().gaps(plan) == ()


def test_unstamped_host_does_not_bypass_assignment_or_producer_policy(trace):
    host, pins, observer, supply = trace

    def unstamped(kind, **changes):
        data = body(fact(kind, fact()))
        del data["actor"], data["assignment"]
        return wire("Fact", **(data | changes))

    assert accept(host()) == "stored"
    rows = [
        unstamped(k)
        for k in (
            "idle_start",
            "occupancy_end",
            "engagement_start",
            "engagement_end",
            "assignment",
            "release",
        )
    ]
    rows.extend(
        [
            unstamped("approval_grant", producer="foreign"),
            unstamped("merge", actor="worker"),
            unstamped("merge", assignment="a"),
            unstamped("merge", route="private"),
            unstamped("merge", actor="worker", assignment="a", attempt="foreign"),
        ]
    )
    for row in rows:
        assert host().capture(P, supply(row)) == "quarantined"
    assert host().capture(P, supply(unstamped("owner_block_start"))) == "stored"
    assert host().journal.read(P, "desktop", 1) == (unstamped("owner_block_start"),)


def test_host_only_child_scope_does_not_enroll_siblings(trace):
    host, pins, observer, supply = trace
    scope = body(P)["scope"] | dict(story=2, parents=[[2, 1], [3, 1]])
    plan = wire("PlanRevision", **(body(P) | dict(scope=scope, assignments=[])))
    pins.allowed.add(plan)
    row = body(fact(p=plan))
    del row["actor"], row["assignment"]
    supply(wire("Fact", **row))
    assert accept(host(), plan) == "stored"
    assert "missing_pickup_3" not in host().gaps(plan)
    sibling = wire(
        "Fact",
        **(
            row
            | dict(
                scope=scope | dict(story=3),
                event="other",
                occurrence="other",
                at_ms=11,
                sequence=2,
                previous=sha256(wire("Fact", **row)).hexdigest(),
            )
        ),
    )
    assert host().capture(plan, supply(sibling)) == "quarantined"
