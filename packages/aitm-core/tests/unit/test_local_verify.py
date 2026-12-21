"""Independent observations and disposable receipts only."""

from dataclasses import replace
from unittest.mock import Mock
from uuid import uuid4

import pytest

from aitm_core.local_checks import verify as v
from aitm_core.local_checks.inputs import (
    Build,
    Conflict,
    HostedFacts,
    Issue,
    Observation,
    Selection,
    Unavailable,
)
from aitm_core.local_checks.journal import Execution, Journal
from aitm_core.local_checks.resolve import Snapshot
from aitm_core.local_checks.runner import _receipt, specification


@pytest.fixture
def case(tmp_path, monkeypatch):
    root = tmp_path.resolve()
    for name in ("data", "pin"):
        (root / name).mkdir(mode=0o700)
    project = str(uuid4())
    base = Selection(
        root,
        Build(root / "manifest", "m", "p", "l"),
        project,
        10,
        "trunk",
        "base",
        "commit",
        "tree",
    )

    def issue(n):
        return Issue(n, n + 100, "url", "title", "open", "a" * 64, "b" * 64)

    hosted = HostedFacts(
        10, "trunk", "base", 8, issue(2), issue(1), issue(3), 4, (("rank", 1),)
    )
    files = tuple((str(i), "c" * 64) for i in range(6))
    snap = Snapshot(
        project,
        10,
        hosted.target,
        hosted.parent,
        hosted.dependent,
        4,
        hosted.fields,
        files,
        "policy",
        "trunk",
        "commit",
        "tree",
        ("m", "p", "l"),
        "base",
        (),
    )
    db = Journal(root / "data", root / "pin", project)
    db.create()
    spec = specification(snap, "identity", base, None)
    request = v.Request(
        base, (), snap.fingerprint, "identity", str(uuid4()), spec, None, db
    )
    repo = Mock()
    repo.require_direct_ref.return_value = "base"
    repo.is_ancestor.return_value = True
    monkeypatch.setattr(v, "ReadRepository", lambda *a, **k: repo)
    reads = []

    def reader():
        obj = Mock()
        obj.read.return_value = replace(
            hosted, planning=repo.require_direct_ref.return_value
        )
        reads.append(obj)
        return obj

    def observe(s, r):
        return Observation(s, r.read())

    def resolve(o, acks):
        h = o.hosted
        return replace(
            snap,
            planning=o.selection.planning,
            candidate=o.selection.candidate,
            target=h.target,
            fields=h.fields,
        )

    monkeypatch.setattr(v, "observe", observe)
    monkeypatch.setattr(v, "resolve", resolve)
    monkeypatch.setattr(v, "_preflight", Mock())

    def finish(revision="base"):
        a = db.reserve(snap, request.cycle, "identity", spec)
        e = Execution(
            planning=revision,
            specification=spec,
            invocation=spec,
            started=1,
            ended=2,
            status=0,
            failure=None,
            stdout="d" * 64,
            stderr="d" * 64,
            report=None,
            passes=0,
        )
        return db.finish(a, _receipt(request.cycle, "identity", spec, a.challenge, e))

    return request, reader, reads, finish, repo, snap


def test_repeated_verify_and_comment_only_metadata(case):
    req, reader, reads, finish, repo, snap = case
    recorded = finish()

    def state():
        return [
            (p.stat().st_mtime_ns, p.read_bytes())
            for d in (req.journal.root, req.journal.enrollment)
            for p in d.iterdir()
        ]

    before = state()

    def commented():
        obj = reader()
        obj.updated_at = len(reads)
        return obj

    for i in range(2):
        assert v.assess(req, recorded.receipt, commented).status == "current"
    assert len(reads) == 4 and all(r.read.call_count == 1 for r in reads)
    assert state() == before


@pytest.mark.parametrize(
    "change",
    [
        "closure",
        "board",
        "parent",
        "dependency",
        "base",
        "timeout",
        "partial",
        "missing",
    ],
)
def test_second_read_holds(case, change, monkeypatch):
    req, reader, reads, finish, repo, snap = case
    finish()
    original = v.resolve

    def resolve(o, acks):
        result = original(o, acks)
        if change == "parent":
            return replace(result, files=(("parent", "edited"), *result.files[1:]))
        return result

    monkeypatch.setattr(v, "resolve", resolve)

    def factory():
        r = reader()
        if len(reads) == 2:
            if change == "board":
                r.read.return_value = replace(
                    r.read.return_value, fields=(("rank", 2),)
                )
            elif change in ("timeout", "partial", "missing"):
                r.read.side_effect = Unavailable("private")
            elif change != "parent":
                r.read.side_effect = Conflict(change)
        return r

    result = v.assess(req, None, factory)
    assert result.status == (
        "unavailable" if change in ("timeout", "partial", "missing") else "stale"
    )
    assert len(reads) == 2


def test_motion_then_stable_descendant(case):
    req, reader, reads, finish, repo, snap = case
    finish()

    def moving():
        obj = reader()
        repo.require_direct_ref.return_value = "next"
        return obj

    assert v.assess(req, None, moving).status == "stale"
    assert v.assess(req, None, reader).status == "current"
    repo.is_ancestor.return_value = False
    assert v.assess(req, None, reader).status == "stale"
    repo.is_ancestor.return_value = None
    assert v.assess(req, None, reader).status == "unavailable"


def test_receipt_ancestry_not_just_profile_base(case):
    req, reader, reads, finish, repo, snap = case
    finish(revision="lost")
    repo.is_ancestor.side_effect = lambda a, b: a != "lost"
    assert v.assess(req, None, reader).status == "stale"


def test_no_reuse_or_caller_evidence(case):
    req, reader, reads, finish, repo, snap = case
    one = reader()
    assert v.assess(req, None, lambda: one).status == "unavailable"
    assert v.assess(req, None, reader).status == "unavailable"
    receipt = finish().receipt
    assert (
        v.assess(req, receipt.model_copy(update={"challenge": "0" * 64}), reader).status
        == "stale"
    )


def test_post_run_closure_keeps_receipt_and_blocks_retry(case, monkeypatch):
    req, reader, reads, finish, repo, snap = case
    launch = Mock(side_effect=lambda *a: finish())
    monkeypatch.setattr(v, "run_check", launch)

    def closing():
        r = reader()
        if len(reads) > 2:
            r.read.side_effect = Conflict("closed")
        return r

    assert v.check(req, closing).status == "stale"
    assert req.journal.verify(snap, req.cycle, "identity", req.expected).receipt.passed
    assert v.check(req, closing).status == "stale"
    assert launch.call_count == 1


def test_check_and_replay_each_reobserve(case, monkeypatch):
    req, reader, reads, finish, repo, snap = case
    d = finish()
    monkeypatch.setattr(v, "run_check", Mock(side_effect=[d, replace(d, replay=True)]))
    assert v.check(req, reader).status == "current"
    assert v.check(req, reader).replay
    assert len(reads) == 8


def test_reject_same_facts_object_from_distinct_readers(case):
    req, reader, reads, finish, repo, snap = case
    finish()
    cached = reader().read()

    def reused():
        r = reader()
        r.read.return_value = cached
        return r

    assert v.assess(req, None, reused).status == "unavailable"


def test_failure_never_verifies_as_success(case, monkeypatch):
    req, reader, reads, finish, repo, snap = case
    req = replace(req, check="core-unit", expected="a" * 64)
    monkeypatch.setattr(v, "specification", lambda *a: req.expected)
    a = req.journal.reserve(snap, req.cycle, req.check, req.expected)
    e = Execution(
        planning="base",
        specification=req.expected,
        invocation="b" * 64,
        started=1,
        ended=2,
        status=1,
        failure=None,
        stdout="d" * 64,
        stderr="d" * 64,
        report=None,
        passes=0,
    )
    d = req.journal.finish(
        a, _receipt(req.cycle, req.check, req.expected, a.challenge, e)
    )
    assert v.assess(req, None, reader).status == "failed"
    monkeypatch.setattr(v, "run_check", Mock(return_value=replace(d, replay=True)))
    assert v.check(req, reader).status == "failed"


def test_stale_proof_after_matching_profile_refresh(case):
    req, reader, reads, finish, repo, snap = case
    finish()
    new = replace(snap, candidate="new")
    sel = replace(req.selection, candidate="new")
    req = replace(
        req,
        selection=sel,
        inspected=new.fingerprint,
        expected=specification(new, "identity", sel, None),
    )
    assert v.assess(req, None, reader).status == "stale"


def test_cannot_supply_cached_snapshot_instead_of_reader(case):
    req, reader, reads, finish, repo, snap = case
    finish()
    assert v.assess(req, None, lambda: snap).status == "unavailable"
