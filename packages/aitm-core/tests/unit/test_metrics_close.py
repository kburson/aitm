"""An authorized host, original observations and a restartable private store."""

import json
import sqlite3
from dataclasses import replace
from hashlib import sha256

import pytest
from typer.testing import CliRunner

from aitm_core.cli.app import build_cli
from aitm_core.delivery.record import _verified_fact
from aitm_core.metrics.codec import decode_record, encode_record
from aitm_core.metrics.contract import (
    Assignment,
    Basis,
    Checkpoint,
    Contribution,
    Fact,
    PlanRevision,
    Quantity,
    Scope,
    Unit,
)
from aitm_core.metrics.strategy import Pin, Strategy
from tests.unit.test_c62 import proof


def digest(raw):
    return sha256(raw).hexdigest()


def test_absent_observer_explicitly_unsupported():
    result = CliRunner().invoke(build_cli(), ["metrics", "reconcile"])
    assert result.exit_code and "unsupported_timing" in result.output


class Host:
    def __init__(self, child=False):
        from aitm_core.metrics.close import Binding, Usage
        from aitm_core.metrics.service import Native, Service
        from aitm_core.metrics.store import Store

        self.raw = proof()
        self.scope = Scope(
            project="sample",
            root=16 if child else 18,
            story=18,
            parents=((18, 16),) if child else (),
            tree="a" * 64,
        )
        owner = Assignment(
            story=18,
            assignment="one",
            actor="worker",
            attempt="a",
            role="dev",
            workspace="ws",
        )
        self.plan = PlanRevision(
            scope=self.scope,
            cycle="cycle",
            revision="d" * 64,
            effective_ms=1,
            acknowledgment="b" * 64,
            clock="utc",
            producers=("host",),
            routes=("inbox",),
            assignments=(owner,),
            integration_owner="worker",
            gates=("shared_tests", "review"),
        )
        pin = Pin(
            plan=self.plan, accepted_ms=0, digest=digest(encode_record(self.plan))
        )
        self.binding = Binding(
            strategies=(Strategy(pickup_ms=10, revisions=(pin,)),),
            endpoint="inbox",
            generation=1,
            attempt="attempt-18",
            proof=self.raw.digest,
            reviews=(("review", "c" * 64),),
            validations=(("shared_tests", "c" * 64),),
            currency="USD",
            accept_gaps=tuple(Basis),
        )
        self.native = Native(self.raw.content, _verified_fact(self.raw))
        self.store = Store(sqlite3.connect(":memory:"))
        self.evidence = {self.binding.pin}
        self.enroll(encode_record(self.plan))
        self.events = []
        self.pending = {}
        self.sent = 0
        self.lookup_state = "absent"
        self.ack = None
        self.lost = False
        self.terminal_live = True
        self.usage = Usage()
        self.child = child
        self.service = Service(
            self.binding,
            self.store,
            self,
            self,
            self,
            self,
            lambda: self.native,
            lambda: self.usage,
        )

    def enroll(self, plan):
        self.evidence.add(plan)

    def authorize(self, raw):
        return raw in self.evidence

    def read(self, plan, producer, after):
        p = decode_record(plan, PlanRevision)
        return tuple(
            encode_record(f)
            for f in self.events
            if f.plan == p.revision and f.producer == producer and f.sequence > after
        )

    def checkpoint(self, plan, producer):
        chain = self.read(plan, producer, 0)
        if chain:
            p = decode_record(plan, PlanRevision)
            return encode_record(
                Checkpoint(
                    scope=p.scope,
                    cycle=p.cycle,
                    producer=producer,
                    plan=p.revision,
                    sequence=len(chain),
                    head=digest(chain[-1]),
                    cutoff_ms=decode_record(chain[-1], Fact).at_ms,
                )
            )

    def terminal(self, plan, producer):
        return self.checkpoint(plan, producer) if self.terminal_live else None

    def observe(self, plan, occurrence):
        return self.pending.get(occurrence)

    def append(self, raw):
        f = decode_record(raw, Fact)
        if f in self.events:
            return "duplicate"
        self.events.append(f)
        return "stored"

    def fact(self, kind, at, *, save=True, **kw):
        chain = self.read(encode_record(self.plan), "host", 0)
        name = f"e{len(self.events)}"
        details = dict(
            scope=self.scope,
            cycle=self.plan.cycle,
            plan=self.plan.revision,
            attempt="attempt-18",
            producer="host",
            sequence=len(chain) + 1,
            previous=digest(chain[-1]) if chain else None,
            event=name,
            occurrence=name,
            kind=kind,
            at_ms=at,
            clock="utc",
            precision="ms",
            source="f" * 64,
            payload="c" * 64,
        )
        f = Fact(**(details | kw))
        raw = encode_record(f)
        self.evidence.add(raw)
        self.pending[f.occurrence] = raw
        if save:
            self.append(raw)
        return f

    def ready(self):
        self.service.enroll()
        self.fact("pickup", 10)
        worker = dict(actor="worker", assignment="one", attempt="a")
        start = self.fact("assignment", 11, save=False, **worker)
        self.service.dispatch(start.occurrence)
        self.fact("engagement_start", 12, operation="work", **worker)
        self.fact("engagement_end", 20, operation="work", **worker)
        self.fact("release", 21, **worker)
        self.fact("review_start", 22, operation="review")
        self.fact("review_end", 23, operation="review")
        self.fact("validation_start", 24, operation="shared_tests")
        self.fact("validation_end", 25, operation="shared_tests")
        self.fact("issue_close", 26)
        self.fact("verification", 27, payload=self.raw.digest)

    def lookup(self, key):
        return self.lookup_state, self.ack

    def send(self, key, frozen):
        self.sent += 1
        args = dict(route="inbox", operation=key, payload=digest(frozen))
        offset = self.plan.effective_ms if self.plan.cycle == "second" else 0
        n = self.fact("notification", offset + 30, **args)
        ack = self.fact(
            "handoff_ack" if self.child else "channel_ack",
            offset + 10 + (1 if self.child else 5) * 3600000,
            causes=(n.event,),
            **args,
        )
        self.ack = encode_record(ack)
        self.lookup_state = "present"
        if self.lost:
            raise TimeoutError
        return self.ack

    def report(self, outcome):
        raw, manifest = self.service.export(outcome.digest)
        envelope = json.loads(raw)
        assert envelope["digest"] == outcome.digest
        assert digest(manifest) == envelope["report"]["manifest"]
        return {
            m["basis"]: m
            for m in envelope["report"]["measures"]
            if "subject" not in m and "view" not in m
        }


@pytest.mark.parametrize("child,hours", [(False, 5), (True, 1)])
def test_ack_recovers_original_endpoint_and_replays_after_issue_close(child, hours):
    h = Host(child)
    h.ready()
    h.lost = True
    assert h.service.reconcile().state == "pending"
    done = h.service.recover()
    assert done.state == "sealed"
    values = h.report(done)
    assert values["actual"]["verified"] == hours * 3600000
    assert values["effort"]["verified"] == 8
    assert values["occupancy"]["verified"] == 10
    assert values["billed"]["coverage"] == "unknown"
    assert h.service.reconcile() == done
    assert h.sent == 1


def test_metrics_cli_host_commands():
    h = Host()
    cli = build_cli(metrics=h.service)
    runner = CliRunner()

    def run(*args, ok=True):
        result = runner.invoke(cli, ["metrics", *args])
        assert (result.exit_code == 0) == ok, result.output
        return result.output

    run("enroll")
    assert h.store.owns("sample", 18)
    run("dispatch", "missing", ok=False)
    h.ready()
    run("dispatch", "e1", ok=False)
    run("recover", ok=False)
    run("reconcile")
    pin = h.service.recover().digest
    assert pin in run("recover")
    assert pin in run("export", pin)
    run("export", "bad", ok=False)
    run("invalid", ok=False)
    assert h.sent == 1


@pytest.mark.parametrize(
    "failure",
    ["proof", "verification", "gate", "authorization", "ambiguous", "policy", "late"],
)
def test_failed_verification_or_ambiguous_lookup_never_sends(failure):
    h = Host()
    h.ready()
    if failure == "proof":
        h.native = replace(h.native, raw=b"invalid")
    elif failure == "verification":
        h.events.pop()
    elif failure == "gate":
        h.service = replace(
            h.service,
            binding=h.binding.model_copy(
                update={"validations": (*h.binding.validations, ("rerun", "e" * 64))}
            ),
        )
    elif failure == "authorization":
        h.evidence.remove(encode_record(h.events[3]))
    elif failure == "policy":
        h.service = replace(
            h.service, binding=h.binding.model_copy(update={"accept_gaps": ()})
        )
    elif failure == "late":
        h.fact("validation_start", 28, operation="late")
    else:
        h.lookup_state = "unknown"
    h.evidence.add(h.service.binding.pin)
    assert h.service.reconcile().state == (
        "pending" if failure == "ambiguous" else "held"
    )
    assert h.sent == 0


@pytest.mark.parametrize(
    "change",
    [
        dict(route=None),
        dict(route="other"),
        dict(kind="handoff_ack"),
        dict(operation="new"),
        dict(at_ms=26),
        dict(causes=()),
        dict(attempt="another"),
    ],
)
def test_independently_seen_but_wrong_receipt_is_held(change):
    h = Host()
    h.ready()
    h.lost = True
    assert h.service.reconcile().state == "pending"
    ack = h.events.pop().model_copy(update=change)
    h.events.append(ack)
    h.ack = encode_record(ack)
    h.evidence.add(h.ack)
    assert h.service.recover().state == "held"
    assert h.sent == 1


def test_late_terminal_flush_and_conflicting_receipt():
    h = Host()
    h.ready()
    h.lost = True
    h.service.reconcile()
    ack = h.events.pop()
    assert h.service.recover().state == "pending"
    h.events.append(ack)
    assert h.service.recover().state == "sealed"
    h.ack = encode_record(ack.model_copy(update={"at_ms": ack.at_ms + 1}))
    h.evidence.add(h.ack)
    assert h.service.recover().state == "held"
    h.lookup_state, h.ack = "absent", None
    assert h.service.recover().state == "pending" and h.sent == 1


def test_missing_checkpoint_holds_verified_measures_then_appends_recovery():
    h = Host()
    h.ready()
    h.terminal_live = False
    partial = h.service.reconcile()
    measurements = h.report(partial)
    assert "missing_checkpoint" in measurements["actual"]["reasons"]
    assert "verified" not in measurements["effort"]
    assert "verified" not in measurements["gross"]
    h.terminal_live = True
    complete = h.service.recover()
    assert complete.digest != partial.digest and h.sent == 1
    assert (
        json.loads(h.service.export(complete.digest)[0])["report"]["predecessor"]
        == partial.digest
    )


def add_usage(h, amount, *, bad=False):
    from aitm_core.metrics.close import Usage

    row = Contribution(
        occurrence="e2",
        actor="worker",
        assignment="one",
        scope=h.scope,
        cycle="cycle",
        plan=h.plan.revision,
        attempt="a",
        start_ms=12,
        end_ms=20,
        source="f" * 64,
        kind="engagement",
    )
    call = json.dumps(
        dict(
            row.model_dump(
                include={
                    "occurrence",
                    "assignment",
                    "actor",
                    "attempt",
                    "start_ms",
                    "end_ms",
                    "source",
                }
            ),
            provider="codex",
            invocation="inv",
            version="aitm.invocation/v2",
            watermark_ms=22,
            model="model",
            tier="base",
            new=10,
            grok_cost_usd_ticks=None,
            grok_cache_creation_tokens=None,
            tokens=dict(
                input_tokens=10,
                cached_input_tokens=0,
                cache_write_5m_tokens=None,
                cache_write_1h_tokens=None,
                output_tokens=None,
                reasoning_output_tokens=None,
                total_tokens=None,
            ),
        ),
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    amounts = (
        Quantity(basis=Basis.NEW, unit=Unit.TOKENS, value="10"),
        Quantity(basis=Basis.BILLED, unit=Unit.MONEY, currency="USD", value=amount),
    )
    if not bad:
        h.evidence.add(encode_record(row.model_copy(update={"quantities": amounts})))
    h.usage = Usage(
        expected=(("e2", digest(call)),),
        rows=((encode_record(row), call, tuple(map(encode_record, amounts))),),
        cutoff_ms=25,
        receipts=(digest(amount.encode()),),
    )
    h.evidence.add(h.usage.pin(h.binding))


def test_price_correction_appends_once_and_does_not_resend():
    h = Host()
    h.ready()
    add_usage(h, "1")
    first = h.service.reconcile()
    values = h.report(first)
    assert values["billed"]["verified"] == "1"
    assert values["new"]["verified"] == "10"
    assert values["estimated"]["coverage"] == "unknown"
    add_usage(h, "2")
    second = h.service.reconcile()
    assert h.report(second)["billed"]["verified"] == "2"
    assert h.report(first) == values
    assert h.service.recover() == second and h.sent == 1
    add_usage(h, "3", bad=True)
    rejected = h.report(h.service.recover())
    assert "verified" not in rejected["billed"]
    assert rejected["actual"] == values["actual"]


@pytest.mark.parametrize(
    "step", ["save_intent", "send", "save_receipt", "terminal", "seal"]
)
@pytest.mark.parametrize("after", [False, True])
def test_interruption_before_and_after_each_boundary(step, after, monkeypatch):
    h = Host()
    h.ready()
    owner = h if step in {"send", "terminal"} else h.store
    original = getattr(owner, step)

    def interrupt(*args):
        if after:
            original(*args)
        raise OSError

    monkeypatch.setattr(owner, step, interrupt)
    assert h.service.reconcile().state == "pending"
    monkeypatch.setattr(owner, step, original)
    final = h.service.reconcile()
    assert final.state == "sealed" and h.sent == 1
    assert h.service.recover() == final


def test_missing_release_and_post_ack_work_prevent_complete_claim():
    h = Host()
    h.ready()
    h.fact("assignment", 28, assignment="one", actor="worker", attempt="a")
    done = h.service.reconcile()
    assert "verified" not in h.report(done)["effort"]
    h.fact("review_start", 19000000, operation="later")
    assert h.service.recover().state == "held"


def test_wrong_early_receipt_is_not_persisted_and_absent_retry_rechecks_proof():
    h = Host()
    h.ready()
    h.lookup_state = "unknown"
    assert h.service.reconcile().state == "pending"
    h.lookup_state = "absent"
    h.native = replace(h.native, raw=b"revoked")
    assert h.service.recover().state == "held" and h.sent == 0
    h.native = replace(h.native, raw=h.raw.content)
    h.lost = True
    assert h.service.recover().state == "pending"
    original = h.ack
    ack = h.events[-1].model_copy(update={"at_ms": 26})
    h.events[-1] = ack
    h.ack = encode_record(ack)
    h.evidence.add(h.ack)
    assert h.service.recover().state == "held"
    assert h.store.receipt(h.binding.key) is None
    h.ack = original
    h.events[-1] = decode_record(original, Fact)
    assert h.service.recover().state == "sealed"


def revise(h, plan, *, reopen=False):
    h.plan = plan
    h.enroll(encode_record(plan))
    previous = h.binding.strategies[-1]
    pin = Pin(
        plan=plan,
        accepted_ms=plan.effective_ms - 1,
        digest=digest(encode_record(plan)),
        actor="owner",
        reason="retry",
    )
    strategies = (
        h.binding.strategies
        + (Strategy(pickup_ms=plan.effective_ms + 1, revisions=(pin,)),)
        if reopen
        else (previous.model_copy(update={"revisions": previous.revisions + (pin,)}),)
    )
    h.binding = h.binding.model_copy(update={"strategies": strategies})
    h.evidence.add(h.binding.pin)
    h.service = replace(h.service, binding=h.binding)
    h.service.enroll()


def gates(h, base):
    h.fact("review_start", base, operation="review")
    h.fact("review_end", base + 1, operation="review")
    h.fact("validation_start", base + 2, operation="shared_tests")
    h.fact("validation_end", base + 3, operation="shared_tests")
    h.fact("verification", base + 4, payload=h.raw.digest)


def test_cross_revision_retry_requires_authenticated_specific_abandonment():
    h = Host()
    h.service.enroll()
    h.fact("pickup", 10)
    worker = dict(assignment="one", actor="worker", attempt="a")
    h.fact("assignment", 11, **worker)
    h.fact("engagement_start", 12, operation="first", **worker)
    h.fact("engagement_end", 14, operation="first", **worker)
    abandoned = h.fact("release", 15, operation="abandon", **worker)
    old = h.plan.assignments[0]
    new = old.model_copy(
        update=dict(assignment="two", attempt="b", predecessors=("one",))
    )
    revise(
        h,
        h.plan.model_copy(
            update=dict(
                effective_ms=16,
                revision="e" * 64,
                predecessor=h.plan.revision,
                assignments=(old, new),
            )
        ),
    )
    worker = dict(assignment="two", actor="worker", attempt="b")
    f = h.fact(
        "assignment",
        17,
        save=False,
        causes=(abandoned.event,),
        operation="retry",
        **worker,
    )
    h.evidence.remove(encode_record(abandoned))
    with pytest.raises(ValueError):
        h.service.dispatch(f.occurrence)
    h.evidence.add(encode_record(abandoned))
    invalid = f.model_copy(update={"operation": None})
    h.evidence.add(encode_record(invalid))
    h.pending[f.occurrence] = encode_record(invalid)
    with pytest.raises(ValueError):
        h.service.dispatch(f.occurrence)
    h.pending[f.occurrence] = encode_record(f)
    assert h.service.dispatch(f.occurrence).admitted
    h.fact("engagement_start", 18, operation="second", **worker)
    h.fact("engagement_end", 20, operation="second", **worker)
    h.fact("release", 21, **worker)
    gates(h, 22)
    done = h.service.reconcile()
    assert h.report(done)["effort"]["verified"] == 4


def test_reopened_history_must_link_previous_ack_before_another_send():
    h = Host()
    h.ready()
    first = h.service.reconcile()
    h.lookup_state, h.ack = "absent", None
    offset = 20000000
    revise(
        h,
        h.plan.model_copy(
            update=dict(effective_ms=offset, revision="e" * 64, cycle="second")
        ),
        reopen=True,
    )
    h.fact("pickup", offset + 1)
    gates(h, offset + 2)
    assert h.service.reconcile().state == "held"
    assert h.sent == 1
    del h.events[-6:]
    h.fact("reopen", offset)
    h.fact("pickup", offset + 1)
    gates(h, offset + 2)
    second = h.service.reconcile()
    assert second.state == "sealed" and h.sent == 2
    report = json.loads(h.service.export(second.digest)[0])["report"]
    assert report["predecessor"] == first.digest and len(report["cycles"]) == 2


def test_enroll_before_proof_and_reject_unpinned_metadata():
    h = Host()
    before = h.binding.model_copy(update=dict(proof=None, reviews=(), validations=()))
    h.evidence.add(before.pin)
    pre = replace(h.service, binding=before)
    pre.enroll()
    assert pre.reconcile().state == "held"
    h.ready()
    drift = h.binding.model_copy(update={"generation": 2})
    with pytest.raises(ValueError):
        replace(h.service, binding=drift).enroll()
    assert h.service.reconcile().state == "sealed"


def test_duplicate_generation_and_competing_store_revision_are_refused():
    from aitm_core.metrics.store import population

    h = Host()
    h.ready()
    done = h.service.reconcile()
    raw, manifest = h.service.export(done.digest)
    with pytest.raises(ValueError):
        h.store.save_intent("other", h.store.intent(h.binding.key))
    with pytest.raises(ValueError):
        h.store.save_receipt(h.binding.key, b"other")
    with pytest.raises(ValueError):
        h.store.seal(b"other", None, raw, manifest)
    with pytest.raises(ValueError):
        h.store.seal(population(h.scope), None, raw, b"other")
    assert h.store.seal(population(h.scope), None, raw, manifest)


def test_aggregate_done_without_implementation_attempt(monkeypatch):
    from types import SimpleNamespace

    import aitm_core.metrics.service as service

    h = Host()
    source = object()
    close = SimpleNamespace(
        story=18,
        generation=1,
        attempt=None,
        content=b"native-aggregate",
        disposition="delivered",
        workflow=SimpleNamespace(terminal=True),
    )

    def read(installation, story):
        assert installation is source and story == 18
        return SimpleNamespace(close=close)

    monkeypatch.setattr(service, "read_aggregate_close", read)
    h.binding = h.binding.model_copy(update=dict(proof=digest(close.content)))
    h.evidence.add(h.binding.pin)
    h.service = replace(h.service, binding=h.binding, native=lambda: source)
    h.ready()
    h.events.pop()
    h.fact("verification", 27, payload=h.binding.proof)
    assert h.service.reconcile().state == "sealed"


def test_optional_provider_failure_preserves_timing_and_hides_private_data():
    h = Host()
    h.ready()

    def unavailable():
        raise OSError("private-path")

    h.service = replace(h.service, usage=unavailable)
    done = h.service.reconcile()
    measures = h.report(done)
    assert measures["actual"]["verified"] == 18000000
    assert measures["new"]["coverage"] == "unknown"
    assert b"private-path" not in h.service.export(done.digest)[1]


def test_untrusted_usage_watermark_and_conflicting_original_never_publish():
    h = Host()
    h.ready()
    add_usage(h, "1")
    h.usage = h.usage.model_copy(update={"cutoff_ms": 100})
    result = h.report(h.service.reconcile())
    assert "verified" not in result["billed"]
    original, call, amounts = h.usage.rows[0]
    h.usage = h.usage.model_copy(
        update={"rows": (*h.usage.rows, (original, call, amounts[:1]))}
    )
    h.evidence.add(h.usage.pin(h.binding))
    result = h.report(h.service.recover())
    assert "verified" not in result["new"]
    assert result["effort"]["verified"] == 8


def test_competing_recovery_reads_same_intent_and_publishes_one_revision(monkeypatch):
    import uuid
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    from aitm_core.metrics.store import Store

    db = "file:" + uuid.uuid4().hex + "?mode=memory&cache=shared"
    h = Host()
    h.store = Store(sqlite3.connect(db, uri=True))
    h.service = replace(h.service, store=h.store)
    h.ready()
    h.lost = True
    assert h.service.reconcile().state == "pending"
    gate = Barrier(2)

    def run(_):
        with sqlite3.connect(db, uri=True) as conn:
            service = replace(h.service, store=Store(conn))
            gate.wait(timeout=10)
            return service.recover()

    with ThreadPoolExecutor(2) as pool:
        results = list(pool.map(run, range(2)))
    final = h.service.recover()
    assert final.state == "sealed" and h.sent == 1
    assert all(result == final or result.state == "pending" for result in results)
    assert "predecessor" not in json.loads(h.service.export(final.digest)[0])["report"]


def test_shared_child_gap_preserves_root_and_prohibits_duplicate_attribution():
    h = Host()
    h.scope = h.scope.model_copy(update={"parents": ((19, 18), (20, 18))})
    owner = h.plan.assignments[0].model_copy(update={"exclusive": False})
    h.plan = h.plan.model_copy(update={"assignments": (owner,), "scope": h.scope})
    h.enroll(encode_record(h.plan))
    pin = Pin(plan=h.plan, accepted_ms=0, digest=digest(encode_record(h.plan)))
    h.binding = h.binding.model_copy(
        update={
            "strategies": (Strategy(pickup_ms=10, revisions=(pin,)),),
            "consumers": (("e2", (19, 20)),),
        }
    )
    h.evidence.add(h.binding.pin)
    h.service = replace(h.service, binding=h.binding)
    h.ready()
    done = h.service.reconcile()
    assert h.report(done)["effort"]["verified"] == 8
    report, manifest = map(json.loads, h.service.export(done.digest))
    assert (
        manifest["allocation_gaps"]["19"]
        == manifest["allocation_gaps"]["20"]
        == ["unallocated_shared"]
    )
    assert (
        next(
            m
            for m in report["report"]["measures"]
            if m.get("view") == "shared" and m["basis"] == "effort"
        )["verified"]
        == 8
    )


def test_missing_predecessor_assignment_cannot_authorize_dispatch():
    h = Host()
    h.service.enroll()
    h.fact("pickup", 10)
    orphan = h.fact(
        "release",
        12,
        actor="worker",
        assignment="one",
        attempt="a",
        operation="abandon",
    )
    previous = h.plan.assignments[0]
    new = previous.model_copy(
        update=dict(assignment="two", attempt="b", predecessors=("one",))
    )
    revise(
        h,
        h.plan.model_copy(
            update=dict(
                effective_ms=16,
                revision="e" * 64,
                predecessor=h.plan.revision,
                assignments=(previous, new),
            )
        ),
    )
    proposed = h.fact(
        "assignment",
        17,
        assignment="two",
        actor="worker",
        attempt="b",
        save=False,
        causes=(orphan.event,),
        operation="retry",
    )
    with pytest.raises(ValueError):
        h.service.dispatch(proposed.occurrence)


def test_active_revision_enrollment_cannot_be_skipped_or_reverted():
    h = Host()
    h.ready()
    original = h.service
    revise(
        h,
        h.plan.model_copy(
            update=dict(effective_ms=28, revision="e" * 64, predecessor=h.plan.revision)
        ),
    )
    assert original.reconcile().state == "held"
    with pytest.raises(ValueError):
        original.enroll()
    assert h.sent == 0


def test_missing_range_cannot_become_complete_and_owned_for_v1():
    h = Host()
    h.ready()
    read = h.checkpoint

    def ahead(plan, producer):
        cp = decode_record(read(plan, producer), Checkpoint)
        return encode_record(
            cp.model_copy(update={"sequence": cp.sequence + 2, "head": "f" * 64})
        )

    h.checkpoint = ahead
    done = h.service.reconcile()
    assert h.store.owns("sample", 18)
    assert "missing_range" in h.report(done)["actual"]["reasons"]
    manifest = json.loads(h.service.export(done.digest)[1])
    stream = manifest["streams"][0]
    assert stream["expected"] == stream["observed"] + 2
    assert stream["expected_head"] == "f" * 64


def test_previous_publication_cannot_be_repromoted_as_a_correction():
    h = Host()
    h.ready()
    add_usage(h, "1")
    first = h.service.reconcile()
    add_usage(h, "2")
    second = h.service.reconcile()
    add_usage(h, "1")
    assert h.service.recover().state == "held"
    assert h.report(first)["billed"]["verified"] == "1"
    assert h.report(second)["billed"]["verified"] == "2"
    assert h.sent == 1


def test_authenticated_journal_note_survives_crash_before_send():
    h = Host()
    h.ready()
    h.lookup_state = "unknown"
    assert h.service.reconcile().state == "pending"
    key = h.binding.key
    raw = h.store.intent(key)
    note = h.fact("notification", 30, operation=key, route="inbox", payload=digest(raw))

    def send_once(operation, body):
        assert operation == key and body == raw
        h.sent += 1
        h.ack = encode_record(
            h.fact(
                "channel_ack",
                120,
                operation=key,
                route="inbox",
                payload=digest(raw),
                causes=(note.event,),
            )
        )
        h.lookup_state = "present"
        return h.ack

    h.send = send_once
    h.lookup_state = "absent"
    done = h.service.recover()
    assert h.report(done)["actual"]["verified"] == 110 and h.sent == 1


def test_prepare_lists_dispositions_and_sanitized_gate_inputs_before_effect():
    h = Host()
    h.ready()
    add_usage(h, "1")
    preview = h.service.prepare()
    assert {row["basis"] for row in preview["dispositions"]} == set(Basis)
    assert preview["expected_invocations"] == h.usage.expected
    assert preview["observed"]["release"] == ["one"]
    assert (
        next(row for row in preview["dispositions"] if row["basis"] == "actual")[
            "decision"
        ]
        == "pending_ack"
    )
    assert h.sent == 0 and h.store.intent(h.binding.key) is None


def test_dispatch_after_verified_delivery_is_refused_even_for_new_owner():
    h = Host()
    h.ready()
    h.service.reconcile()
    old = h.plan.assignments[0]
    new = old.model_copy(update=dict(assignment="new", attempt="b"))
    revise(
        h,
        h.plan.model_copy(
            update=dict(
                effective_ms=20000000,
                revision="e" * 64,
                predecessor=h.plan.revision,
                assignments=(old, new),
            )
        ),
    )
    f = h.fact(
        "assignment",
        20000001,
        assignment="new",
        actor="worker",
        attempt="b",
        save=False,
    )
    with pytest.raises(ValueError):
        h.service.dispatch(f.occurrence)


def test_provider_preview_waits_for_terminal_and_preserves_direct_amount():
    h = Host()
    h.ready()
    add_usage(h, "1")
    preview = h.service.prepare()
    assert (
        next(row for row in preview["dispositions"] if row["basis"] == "billed")[
            "decision"
        ]
        == "pending_ack"
    )
    done = h.service.reconcile()
    report = json.loads(h.service.export(done.digest)[0])["report"]
    assert (
        next(
            row
            for row in report["measures"]
            if row.get("view") == "direct" and row["basis"] == "billed"
        )["verified"]
        == "1"
    )


def test_delayed_absent_receipt_requires_another_lookup():
    h = Host()
    h.ready()
    send = h.send

    def delayed(key, raw):
        send(key, raw)
        h.lookup_state = "unknown"
        return None

    h.send = delayed
    assert h.service.reconcile().state == "pending"
    h.lookup_state = "present"
    assert h.service.recover().state == "sealed" and h.sent == 1


def test_independent_expected_release_gap_requires_pre_send_disposition():
    h = Host()
    h.service.enroll()
    h.fact("pickup", 10)
    h.fact("assignment", 11, actor="worker", assignment="one", attempt="a")
    gates(h, 22)
    h.binding = h.binding.model_copy(
        update={"accept_gaps": tuple(b for b in Basis if b != Basis.EFFORT)}
    )
    h.evidence.add(h.binding.pin)
    h.service = replace(h.service, binding=h.binding)
    assert h.service.reconcile().state == "held" and h.sent == 0


def test_stale_writer_cannot_replace_current_with_a_competing_initial_report():
    from aitm_core.metrics.store import population

    h = Host()
    h.ready()
    done = h.service.reconcile()
    competitor = Host()
    competitor.ready()
    add_usage(competitor, "4")
    alternative = competitor.service.reconcile()
    raw, manifest = competitor.service.export(alternative.digest)
    assert not h.store.seal(population(h.scope), None, raw, manifest)
    assert h.store.current(population(h.scope)) == h.service.export(done.digest)[0]


def test_cli_records_proposed_assignment_before_permitting_dispatch_once():
    h = Host()
    h.service.enroll()
    h.fact("pickup", 10)
    proposed = h.fact(
        "assignment", 11, actor="worker", assignment="one", attempt="a", save=False
    )
    cli = build_cli(metrics=h.service)
    args = ["metrics", "dispatch", proposed.occurrence]
    assert CliRunner().invoke(cli, args).exit_code == 0
    assert CliRunner().invoke(cli, args).exit_code != 0
    assert h.events.count(proposed) == 1


def test_changed_terminal_head_is_held_even_if_the_time_matches():
    h = Host()
    h.ready()
    h.terminal = lambda p, producer: encode_record(
        decode_record(h.checkpoint(p, producer), Checkpoint).model_copy(
            update={"head": "f" * 64}
        )
    )
    assert h.service.reconcile().state == "held"
    assert h.sent == 1
    assert h.store.receipt(h.binding.key) is None


def authorize_policy(h, **changes):
    h.binding = h.binding.model_copy(update=changes)
    h.evidence.add(h.binding.pin)
    h.service = replace(h.service, binding=h.binding)


def test_unapproved_missing_diagnostic_blocks_before_send_then_exact_preview_suffices():
    h = Host()
    h.ready()
    preview = h.service.prepare()
    gaps = {
        r["basis"] for r in preview["dispositions"] if r["decision"] == "accept_gap"
    }
    assert {"approval", "board", "post_merge", "tool"} <= gaps
    assert "actual" not in gaps
    assert not any(f.kind == "channel_ack" for f in h.events)
    authorize_policy(h, accept_gaps=tuple(b for b in Basis if b in gaps - {"approval"}))
    assert h.service.reconcile().state == "held" and h.sent == 0
    authorize_policy(h, accept_gaps=tuple(b for b in Basis if b in gaps))
    done = h.service.reconcile()
    assert done.state == "sealed" and h.sent == 1
    manifest = json.loads(h.service.export(done.digest)[1])
    assert {
        r["basis"] for r in manifest["dispositions"] if r["decision"] == "accept_gap"
    } == gaps


def test_late_gap_reauthorization_is_bound_to_delivery_and_frozen_intent():
    h = Host()
    h.ready()
    authorize_policy(h, accept_gaps=tuple(b for b in Basis if b != Basis.ACTUAL))
    add_usage(h, "7")
    h.terminal_live = False
    held = h.service.reconcile()
    assert held.state == "held" and held.delivered and held.undisposed == ("actual",)
    assert held.owner == "worker" and held.recovery == "authorize_gaps"
    frozen = h.store.intent(h.binding.key)
    authorize_policy(h, accept_gaps=tuple(Basis), recovery_for="f" * 64)
    assert h.service.recover().state == "held"
    authorize_policy(h, recovery_for=digest(frozen), currency="EUR")
    assert h.service.recover().state == "held"
    authorize_policy(h, currency="USD")
    h.evidence.remove(h.binding.pin)
    assert h.service.recover().state == "held"
    h.evidence.add(h.binding.pin)
    result = h.service.recover()
    values = h.report(result)
    assert values["billed"]["verified"] == "7" and "verified" not in values["actual"]
    assert h.service.recover() == result and h.sent == 1
    assert h.store.intent(h.binding.key) == frozen


@pytest.mark.parametrize("change", ["usage", "checkpoint", "fact", "policy"])
def test_recover_after_pre_send_growth_without_overwriting_frozen_evidence(change):
    h = Host()
    h.ready()
    h.lookup_state = "unknown"
    assert h.service.reconcile().state == "pending"
    frozen = h.store.intent(h.binding.key)
    if change == "usage":
        add_usage(h, "2")
    elif change == "fact":
        h.fact("issue_close", 28)
    elif change == "policy":
        authorize_policy(
            h,
            recovery_for=digest(frozen),
            accept_gaps=tuple(b for b in Basis if b != Basis.ACTUAL),
        )
    else:
        read = h.checkpoint

        def newer(plan, producer):
            cp = decode_record(read(plan, producer), Checkpoint)
            return encode_record(cp.model_copy(update={"cutoff_ms": cp.cutoff_ms + 1}))

        h.checkpoint = newer
    h.lookup_state = "absent"
    done = h.service.recover()
    assert done.state == "sealed" and h.sent == 1
    assert h.store.intent(h.binding.key) == frozen


def test_missing_terminal_timing_preserves_verified_independent_usage():
    h = Host()
    h.ready()
    add_usage(h, "3")
    h.terminal_live = False
    result = h.report(h.service.reconcile())
    assert "verified" not in result["actual"]
    assert result["new"]["verified"] == "10" and result["billed"]["verified"] == "3"


def test_verified_post_merge_validation_rerun_after_closed_issue():
    h = Host()
    h.ready()
    h.events.pop()
    h.fact("validation_start", 27, operation="postmerge")
    h.fact("validation_end", 28, operation="postmerge", payload="e" * 64)
    h.fact("verification", 29, payload=h.raw.digest)
    authorize_policy(h, validations=(*h.binding.validations, ("postmerge", "e" * 64)))
    done = h.service.reconcile()
    assert done.state == "sealed" and h.service.recover() == done and h.sent == 1
    assert "postmerge" in json.loads(h.service.export(done.digest)[1])["gates"]


def test_price_reversion_requires_independently_authorized_superseding_revision():
    h = Host()
    h.ready()
    add_usage(h, "1")
    first = h.service.reconcile()
    add_usage(h, "2")
    second = h.service.recover()
    add_usage(h, "1")
    h.usage = h.usage.model_copy(update={"supersedes": second.digest})
    h.evidence.add(h.usage.pin(h.binding))
    third = h.service.recover()
    assert third.state == "sealed" and third != first and h.sent == 1
    assert (
        json.loads(h.service.export(third.digest)[0])["report"]["predecessor"]
        == second.digest
    )
    assert h.report(third)["billed"]["verified"] == "1"
    assert h.service.recover() == third


def test_independent_pinned_snapshot_rejects_self_attested_terminal_or_journal_edits():
    h = Host()
    h.ready()
    h.lost = True
    assert h.service.reconcile().state == "pending"
    rows = tuple(encode_record(f) for f in h.events)
    plan = encode_record(h.plan)
    original = encode_record(
        Checkpoint(
            scope=h.scope,
            cycle="cycle",
            producer="host",
            plan=h.plan.revision,
            sequence=13,
            head=digest(rows[12]),
            cutoff_ms=18000010,
        )
    )
    pinned = frozenset((*rows, plan, h.binding.pin))

    class FixedAuthority:
        def authorize(self, raw):
            return raw in pinned

        def checkpoint(self, raw, producer):
            return original if raw == plan and producer == "host" else None

    class IndependentObserver:
        def terminal(self, raw, producer):
            return h.checkpoint(raw, producer)

    h.service = replace(
        h.service, authority=FixedAuthority(), observer=IndependentObserver()
    )
    h.fact("issue_close", 18000010)
    assert h.service.recover().state == "held"
    h.events.pop()
    assert h.report(h.service.recover())["effort"]["verified"] == 8


def test_concurrent_absent_lookup_and_send_are_serialized(tmp_path):
    from aitm_core.metrics.store import Store

    path = tmp_path / "close.sqlite"
    h = Host()
    h.store = Store(sqlite3.connect(path))
    h.service = replace(h.service, store=h.store)
    h.ready()
    h.lookup_state = "unknown"
    assert h.service.reconcile().state == "pending"
    h.lookup_state = "absent"
    original = h.send
    competitor = replace(h.service, store=Store(sqlite3.connect(path, timeout=0)))

    def overlapping_send(key, frozen):
        # Interleave the second recovery after lookup and before the effect.
        # A zero busy timeout makes the lock outcome deterministic.
        h.send = original
        assert competitor.recover().state == "pending"
        return original(key, frozen)

    h.send = overlapping_send
    done = h.service.recover()
    assert done.state == "sealed" and competitor.recover() == done
    assert h.sent == 1


def test_preview_exposes_unaccepted_gaps_and_cli_provides_the_recovery_owner():
    h = Host()
    h.ready()
    authorize_policy(
        h,
        owners=((Basis.APPROVAL, "operator"),),
        accept_gaps=tuple(b for b in Basis if b != Basis.APPROVAL),
    )
    preview = h.service.prepare()
    approval = next(
        row for row in preview["dispositions"] if row["basis"] == "approval"
    )
    assert approval["decision"] == "undisposed" and approval["owner"] == "operator"
    result = CliRunner().invoke(build_cli(metrics=h.service), ["metrics", "reconcile"])
    assert (
        result.exit_code
        and "approval" in result.output
        and "operator" in result.output
        and "authorize_gaps" in result.output
    )
    assert h.sent == 0


def test_terminal_omission_shows_original_delivery_in_cli():
    h = Host()
    h.ready()
    authorize_policy(h, accept_gaps=tuple(b for b in Basis if b != Basis.ACTUAL))
    h.terminal_live = False
    result = CliRunner().invoke(build_cli(metrics=h.service), ["metrics", "reconcile"])
    assert (
        result.exit_code
        and "acknowledged" in result.output
        and "actual" in result.output
    )
    assert h.sent == 1


def test_existing_capture_gap_changes_preview_before_any_effect():
    h = Host()
    h.ready()
    authorize_policy(
        h,
        capture_gaps=("capture_lost",),
        accept_gaps=tuple(b for b in Basis if b != Basis.GROSS),
    )
    assert h.service.reconcile().state == "held" and h.sent == 0


def test_no_repricing_an_unrelated_initial_delivery():
    h = Host()
    h.ready()
    add_usage(h, "3")
    h.usage = h.usage.model_copy(update={"supersedes": "a" * 64})
    h.evidence.add(h.usage.pin(h.binding))
    assert h.service.reconcile().state == "held" and h.sent == 0


def test_optional_usage_failure_and_absence_have_distinct_recovery_reasons():
    h = Host()
    h.ready()
    assert (
        "unsupported_usage"
        in next(
            row for row in h.service.prepare()["dispositions"] if row["basis"] == "new"
        )["reasons"]
    )

    def unavailable():
        raise OSError("private")

    h.service = replace(h.service, usage=unavailable)
    assert "provider_unavailable" in h.report(h.service.reconcile())["new"]["reasons"]


def test_pinned_earlier_tree_stays_exportable_only_with_authorized_lineage():
    h = Host()
    h.ready()
    first = h.service.reconcile()
    previous = h.service.export(first.digest)
    h.scope = h.scope.model_copy(update={"tree": "b" * 64, "parents": ((19, 18),)})
    revise(
        h,
        h.plan.model_copy(
            update=dict(
                scope=h.scope, effective_ms=20000000, revision="e" * 64, cycle="next"
            )
        ),
        reopen=True,
    )
    assert h.service.export(first.digest) == previous
    h.evidence.remove(h.binding.pin)
    with pytest.raises(ValueError):
        h.service.export(first.digest)


def test_persisted_ack_remains_a_delivery_when_endpoint_later_unavailable():
    h = Host()
    h.ready()
    first = h.service.reconcile()
    h.lookup_state, h.ack = "unknown", None
    pending = h.service.recover()
    assert pending.state == "pending" and pending.delivered
    assert h.report(first)["actual"]["verified"] == 18000000 and h.sent == 1
