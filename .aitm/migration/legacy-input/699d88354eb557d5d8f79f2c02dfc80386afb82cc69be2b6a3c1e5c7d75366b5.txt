"""Private evidence reader for Core #2. Run with assertions enabled."""

import json
import re
import subprocess
import sys
import zipfile
from dataclasses import replace
from datetime import datetime, timedelta
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import aitm_core
from aitm_core.activity import ActivityObservation, ingest_activity
from aitm_core.rules.timing import _covered
from aitm_core.store.objects import Repository
from aitm_core.store.refs import GitRefAdapter, RefIdentity, RefUpdate
from tools.story_dashboard.attribution import resolve_timing
from tools.story_dashboard.evidence import read_tree
from tools.story_dashboard.tests.test_timing import event, observation, project, tree
from tools.story_dashboard.timing import project_timing

from tests.integration.test_c47 import legacy_repository
from tests.integration.test_c48 import migrate
from tests.unit.test_c23_activity import producer
from tests.unit.test_c25_timing import _turn, timing


def digest(raw):
    return sha256(raw).hexdigest()


def git(path, *args):
    return subprocess.check_output(["git", "-C", str(path), *args])


def gaps(observations):
    from collections import Counter

    return dict(Counter(r["kind"] for r in observations if r["kind"] != "agent-turn"))


def resolve_scopes(alias, items):
    from tools.story_dashboard.attribution import _resolve_identity

    def canonical(o):
        if isinstance(o.scope.story, str):
            return replace(o, scope=replace(o.scope, story=alias(o.scope.story)))
        return o

    return _resolve_identity([canonical(o) for o in items])


def fixed():
    import os

    checkout = Path(os.environ.get("READER", "reader")).resolve()

    if not __debug__:
        raise RuntimeError("Assertions required")
    wheel = Path(sys.prefix).parent / "aitm_core-0.1.0-py3-none-any.whl"
    assert (
        digest(wheel.read_bytes())
        == "83e7037f18c4bcfda2c46bb99d60a0b618dd56f6afc503018e9555c4c44ee0df"
    )
    site = Path(aitm_core.__file__).parent.parent
    assert site.is_relative_to(sys.prefix)
    with zipfile.ZipFile(wheel) as z:
        for name in z.namelist():
            if name.endswith(".py"):
                assert (site / name).read_bytes() == z.read(name)
    assert Path(read_tree.__code__.co_filename).resolve().is_relative_to(checkout)
    assert (
        git(checkout, "rev-parse", "HEAD").strip()
        == b"bc8063b66522ed3a27c95d1bb0546f1e73249612"
    )
    assert not git(checkout, "status", "--porcelain")


fixed()


def one(items):
    (item,) = items
    return item


def adopted(path, story):
    tip, stamp = {
        181: ("3a28d392ad0c5782b1898b387a4ecbc8e694ecb1", "2026-11-11T05:33:20Z"),
        111: ("17761cc1928fd916cf32a9c078d4a742bfcb32b8", "2026-11-11T04:23:16Z"),
    }[story]
    repo = Repository(path.resolve(), "refs/heads/planning")
    rev = git(path, "rev-parse", "planning").decode().strip()
    assert repo.commit_header_parents(rev) == (tip,)
    current = repo.read_tree(rev)

    def load(p):
        return json.loads(repo.read_blobs(current.tree, (p,))[p])

    receipt = load(".aitm/migration-receipt.json")
    assert receipt["input_tip"] == tip
    index = load(".aitm/migration/legacy-input/index.json")["files"]
    hashes = receipt["input_hashes"]
    assert len(hashes) == (1776 if story == 181 else 1368)
    sources = {p: index.get(p, {}).get("copy", p) for p in hashes}
    blobs = repo.read_blobs(current.tree, tuple(set(sources.values())))
    old = repo.read_blobs(repo.read_tree(tip).tree, tuple(hashes))
    assert all(
        blobs[sources[p]] == old[p] and digest(old[p]) == h for p, h in hashes.items()
    )

    def alias(draft):
        events = (
            json.loads(line)
            for p, raw in old.items()
            if p.endswith("/events.jsonl") and p.startswith(".aitm/stories/")
            for line in raw.splitlines()
        )
        n = one(
            e["story"]
            for e in events
            if e["type"] == "core.story.graduated" and e["data"].get("from") == draft
        )
        origin = load(f".aitm/stories/{n // 100:03}/{n}/evidence/migration/origin.json")
        assert (
            origin["legacy_source_id"] == draft
            and origin["source_binding_basis"] == "pinned-graduation-occurrence"
        )
        return n

    t = read_tree(path.resolve(), tip, datetime.fromisoformat(stamp))
    f = resolve_timing(t)
    rows = project_timing(t, f)
    if story == 111:
        assert rows[111].all_phase_elapsed.milliseconds is None
    else:
        assert rows[181].direct_actual.milliseconds == 13754
    return SimpleNamespace(tree=t, facts=f, rows=rows, alias=alias)


def native(path):
    pin = "1b3963104c0083693d4b9e6a78f2abaf4c640a38"
    repo = Repository(path.resolve(), "refs/heads/planning")
    snap = repo.read_tree(pin)
    t = read_tree(path.resolve(), pin, datetime.fromisoformat("2026-11-30T14:38:26Z"))
    facts = resolve_timing(t)
    rows = project_timing(t, facts)
    report = {}
    contract = producer.__wrapped__()["measured"]
    for n, expected in [
        (483, 733118),
        (50, 659247),
        (58, 282151),
        (63, 694717),
        (64, 427800),
    ]:
        root = f".aitm/stories/{n // 100:03}/{n}/"
        journal = root + "events.jsonl"
        events = map(
            json.loads, repo.read_blobs(snap.tree, (journal,))[journal].splitlines()
        )
        claim = one(
            e["data"]
            for e in events
            if e["type"] == "core.evidence.recorded"
            and e["data"].get("kind") == "story-timing-receipt"
        )
        file = root + claim["path"]
        raw = repo.read_blobs(snap.tree, (file,))[file]
        assert digest(raw) == claim["sha256"] and claim["scope"]["story"] == n
        doc = json.loads(raw)
        assert (
            doc["subject"] == n
            and doc["source"]["ref"] == "codex-native-sanitized-story-scope"
            and re.fullmatch("[0-9a-f]{64}", doc["source"]["sha256"])
        )
        work = []
        for r in doc["observations"]:
            if r["kind"] != "agent-turn":
                continue
            assert (
                r["coverage"] == "complete"
                and r["basis"] == "verified-native-model-items"
                and r["actor"] == "codex-coordinator"
            )
            a, b = map(datetime.fromisoformat, (r["start_utc"], r["end_utc"]))
            work.append(
                ActivityObservation(
                    r["observation_id"],
                    r["actor"],
                    "agent",
                    r["turn"],
                    r["attempt"],
                    1,
                    str(n),
                    a,
                    datetime.fromisoformat(doc["recorded_at_utc"]),
                    b,
                    (claim["sha256"],),
                )
            )
        batch = ingest_activity(contract, work)
        assert len(batch.records) == len(work) and all(
            x.qualified for x in batch.records
        )
        intervals = [(x.observed_at, x.ended_at) for x in work]
        assert _covered(intervals) // timedelta(milliseconds=1) == expected
        row = rows[n]
        assert (
            row.direct_actual.milliseconds == expected
            and row.actual.coverage == "partial"
        )
        entry = {
            k: [getattr(row, k).milliseconds, getattr(row, k).coverage]
            for k in (
                "actual",
                "direct_actual",
                "working_wall",
                "owner_wait",
                "all_phase_elapsed",
                "implementation_elapsed",
            )
        }
        entry.update(
            path=file,
            digest=digest(raw),
            turns=len(work),
            non_turn_counts=gaps(doc["observations"]),
            source=doc["source"],
            parts=[
                [
                    c.scope.story,
                    c.scope.actor,
                    c.scope.phase,
                    c.scope.attempt,
                    c.milliseconds,
                ]
                for c in row.contributions
            ],
        )
        report[str(n)] = entry
    assert report["483"]["actual"] == [2797033, "partial"]
    return report


if __name__ == "__main__":
    print(json.dumps(native(Path(sys.argv[1])), sort_keys=True, indent=2))


def exercise_publication(source, tmp):
    """Apply simulated assignment proofs to one real checkpoint on a local ref."""
    import pytest

    raw = one(
        o
        for o in source.facts.observations
        if o.identity[-1] == "checkpoint:4bb3dbef137534516dd8d89c"
    )
    assert raw.end_ms - raw.start_ms == 9843
    origin = raw.sources[0].receipt_sha256
    assert origin == "33f3dcd05062ed1ed9bb6922be65525539287b8630da8e8971167d518243f47a"
    w = tmp / "local"
    w.mkdir()
    git(w, "init", "-q", "-b", "fixture")
    ref = RefIdentity("refs/heads/qualification")
    repo = Repository(w, ref.name)
    adapter = GitRefAdapter(repo)
    root = repo.create_empty_root("Disposable assignment evidence")
    adapter.apply_transaction([RefUpdate(ref, root.revision, None)])

    def encode(x):
        return json.dumps(x, sort_keys=True).encode()

    # Independent synthetic owner evidence for this specific qualification history.
    proof = {1: [[181, 0, 4000], [186, 4000, 9843]], 2: [[186, 0, 9843]]}

    def batch(number, previous, parts):
        return {
            "schema": "qualification/1",
            "source": raw.identity[-1],
            "receipt": origin,
            "revision": number,
            "supersedes": previous,
            "assignments": parts,
        }

    first = batch(1, origin, proof[1])
    second = batch(2, digest(encode(first)), proof[2])

    def files(b):
        key = f"revisions/{b['revision']}/"
        return {
            key + "manifest.json": encode(b),
            **{
                key + str(n) + ".json": encode(
                    {
                        "manifest": digest(encode(b)),
                        "spans": [s for s in b["assignments"] if s[0] == n],
                    }
                )
                for n in (181, 186)
            },
        }

    def read(store, pin):
        chain = []
        while pin != root.revision:
            chain.append(pin)
            pin = one(store.commit_header_parents(pin))
        prior = origin
        parts = [[181, 0, 9843]]
        for number, commit in enumerate(reversed(chain), 1):
            if number not in proof:
                raise ValueError("unknown revision")
            expected = batch(number, prior, proof[number])
            required = files(expected)
            retained = store.read_blobs(store.read_tree(commit).tree, tuple(required))
            if retained != required:
                raise ValueError("unproven or incomplete revision")
            record = json.loads(retained[f"revisions/{number}/manifest.json"])
            parts = record["assignments"]
            prior = digest(encode(record))
        revised = [
            replace(
                raw,
                identity=(*raw.identity, str(a), str(b)),
                scope=replace(raw.scope, story=n),
                start_ms=raw.start_ms + a,
                end_ms=raw.start_ms + b,
            )
            for n, a, b in parts
        ]
        facts = replace(
            source.facts,
            observations=tuple(o for o in source.facts.observations if o != raw)
            + tuple(revised),
        )
        rows = project_timing(source.tree, facts)
        assert (
            rows[181].actual.coverage == "partial"
            and rows[181].actual.milliseconds == 10605711
        )
        return (
            prior,
            rows[181].direct_actual.milliseconds,
            rows[186].direct_actual.milliseconds,
        )

    def publish(b, stop=None):
        tip = adapter.revision(ref)
        prior, *_ = read(repo, tip)
        if prior == digest(encode(b)):
            return tip
        if b["supersedes"] != prior:
            raise ValueError("stale")
        writes = files(b)
        if stop == "partial":
            writes.popitem()
        candidate = repo.create_commit(
            repo.read_tree(tip), writes, digest(encode(b))
        ).revision
        read(repo, candidate)
        if stop == "before":
            raise InterruptedError
        adapter.apply_transaction([RefUpdate(ref, candidate, tip)])
        if stop == "after":
            raise InterruptedError
        return candidate

    for bad in (
        batch(1, origin, [[181, 0, 5000], [186, 4000, 9843]]),
        batch(1, origin, [[181, 0, 9843]]),
        dict(first, source="unlinked"),
    ):
        with pytest.raises(ValueError):
            publish(bad)
    with pytest.raises(ValueError):
        publish(first, "partial")
    with pytest.raises(InterruptedError):
        publish(first, "before")
    assert adapter.revision(ref) == root.revision
    with pytest.raises(InterruptedError):
        publish(first, "after")
    mid = adapter.revision(ref)
    assert publish(first) == mid
    end = publish(second)
    assert publish(second) == end
    with pytest.raises(ValueError):
        publish(first)
    assert adapter.revision(ref) == end
    fresh = tmp / "fresh"
    git(tmp, "clone", "-q", "--no-local", "-b", "qualification", str(w), str(fresh))
    for store in (repo, Repository(fresh, ref.name)):
        assert read(store, root.revision)[1:] == (13754, 4087308)
        assert read(store, mid)[1:] == (7911, 4093151)
        assert read(store, end)[1:] == (3911, 4097151)
    unbound = tmp / "unbound"
    _, tip = legacy_repository(unbound)
    git(unbound, "switch", "trunk")
    refused = migrate(unbound, "--apply", "--expected-tip", tip)
    assert (
        refused.returncode
        and git(unbound, "rev-parse", "planning").strip().decode() == tip
    )
    print("Unbound apply refused:", refused.stderr.strip())


def controls():
    from tools.story_dashboard.tests.test_timing import stamp

    o = observation

    def epic(*items):
        return project(tree(), *items)[181]

    start = o("start", 0, None, story=181, kind="workflow-start", phase="all-phase")
    end = o("end", None, 165, story=181, kind="workflow-delivered", phase="all-phase")
    work = [
        o("a", 0, 90),
        o("b", 30, 120, story=187, actor="b"),
        o("direct", 150, 165, story=181, actor="c"),
    ]
    row = epic(
        *work,
        o("duplicate", 0, 90),
        o("tool", 10, 12, kind="tool"),
        o("unattended", 180, 190, kind="tool"),
        start,
        end,
    )
    assert (
        row.actual.milliseconds,
        row.working_wall.milliseconds,
        row.all_phase_elapsed.milliseconds,
    ) == (11700000, 8100000, 9900000)
    assert (
        row.direct_actual.milliseconds == 900000
        and row.implementation_elapsed.milliseconds is None
    )
    child = [replace(x, scope=replace(x.scope, story=186)) for x in (start, end)]
    assert epic(*child).all_phase_elapsed.milliseconds is None
    child_clock = project(
        tree(
            states={181: "done", 186: "done", 187: "done"},
            events=(event(186, 10, "develop"), event(186, 20, "done")),
        ),
        start,
        end,
    )
    assert child_clock[186].implementation_elapsed.milliseconds == 600000
    assert child_clock[181].all_phase_elapsed.milliseconds == 9900000
    wait = epic(
        o("turn", 0, 40),
        o("ask", 10, None, kind="owner-request", turn="r"),
        o("answer", None, 20, kind="owner-response", turn="r"),
        o("idle", 20, 30, kind="idle"),
    )
    assert (wait.actual.milliseconds, wait.owner_wait.milliseconds) == (1200000, 600000)
    pending = epic(o("open", 10, None, kind="owner-request", turn="r"))
    assert (
        pending.owner_wait.milliseconds is None and pending.actual.milliseconds is None
    )
    checkpoint = epic(
        o("pending", 10, None, kind="pending-wait", checkpoint=15, coverage="partial")
    )
    assert (
        checkpoint.owner_wait.pending
        and checkpoint.owner_wait.milliseconds == 300000
        and checkpoint.owner_wait.coverage == "partial"
    )
    turn = _turn(0, 1)
    turn = turn.model_copy(
        update={
            "started_at": stamp(20).isoformat(),
            "submitted_at": stamp(25).isoformat(),
        }
    )
    review = timing.summarize_review_timing(
        [timing.TurnTimingEvidence(turn, covered=((stamp(20), stamp(25)),))]
    )
    assert review.actor_time == timedelta(minutes=5)
    handoff = epic(
        o("plan", 0, 10, phase="plan"),
        o("implement", 10, 20, story=187, attempt="attempt-b"),
        o(
            "review",
            20,
            25,
            story=187,
            actor="peer",
            phase="review",
            role="reviewer",
            attempt="attempt-b",
        ),
    )
    assert handoff.actual.milliseconds == 1500000
    assert {
        (c.scope.story, c.scope.phase, c.scope.attempt, c.milliseconds)
        for c in handoff.contributions
    } == {
        (186, "plan", "attempt-a", 600000),
        (187, "implement", "attempt-b", 600000),
        (187, "review", "attempt-b", 300000),
    }
    return True


def draft_and_usage(source):
    from tools.story_dashboard.evidence import USAGE_SCHEMA

    t = source.tree
    sample = one(
        x
        for x in t.receipts
        if x.registration.sha256
        == "33f3dcd05062ed1ed9bb6922be65525539287b8630da8e8971167d518243f47a"
    )
    unverified = replace(
        sample,
        registration=replace(
            sample.registration, kind="story-usage-receipt", sha256="f" * 64
        ),
        schema=USAGE_SCHEMA,
        observations=(),
        verification=None,
    )
    extra = replace(t, receipts=(*t.receipts, unverified))
    assert resolve_timing(extra) == source.facts
    draft = ".aitm/drafts/2026-11/20261108-1310-core"
    first = observation("draft-turn", 0, 10, story=draft, phase="plan")
    same = replace(first, scope=replace(first.scope, story=2))
    switched = observation(
        "next-turn", 10, 20, story=1, phase="implement", attempt="attempt-b"
    )
    assert first.scope.story != same.scope.story
    conflict = replace(same, scope=replace(same.scope, story=1))
    accepted, rejected, reasons = resolve_scopes(source.alias, [first, conflict])
    assert (
        not accepted
        and len(rejected) == 2
        and {g.code for g in reasons} == {"identity-conflict"}
    )
    admitted, held, gaps = resolve_scopes(source.alias, [first, same, switched])
    assert not held and not gaps and len(admitted) == 2
    rows = project(t, *admitted)
    assert (
        rows[2].direct_actual.milliseconds == 600000
        and rows[1].direct_actual.milliseconds == 600000
    )
    assert rows[1].actual.milliseconds == 1200000
    return rows[1].actual.milliseconds
