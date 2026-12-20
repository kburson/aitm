"""Synthetic planning objects. No Git, network or working tree."""

import hashlib
import json
from dataclasses import replace
from pathlib import Path
from unittest.mock import Mock

import pytest

from aitm_core.local_checks import resolve as m
from aitm_core.local_checks.inputs import (
    Build,
    Conflict,
    HostedFacts,
    Issue,
    Observation,
    Selection,
)

BODY = "Scope · Rank 8 · M\n## Acceptance\npass"


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def path(n, event=False):
    return f".aitm/stories/000/{n}/" + ("events.jsonl" if event else "story.md")


@pytest.fixture
def graph(monkeypatch):
    files = {"aitm.user.toml": b"policy"}

    def issue(n):
        url = f"https://github.com/kburson/aitm/issues/{n}"
        parent = None if n == 5 else 5
        data = dict(
            schema="aitm.story/v0",
            id=n,
            title="Title",
            issue=url,
            state="backlog",
            parent=parent,
            children=[6, 7] if n == 5 else [],
            blocking=[7] if n == 6 else [],
            priority="P3",
            rank=8,
            estimate={"size": "M", "agent-hours": 3},
        )
        data["blocked-by"] = [6] if n == 7 else []
        files[path(n)] = f"---\n{json.dumps(data)}\n---\n\n# Title\n\n{BODY}\n".encode()

        def event(kind, **kw):
            return json.dumps(dict(v=0, type="core." + kind, story=n, data=kw)) + "\n"

        files[path(n, True)] = (
            event("story.graduated", issue=url, parent=parent, **{"from": "draft"})
            + event("state.entered", state="backlog", rank=4)
        ).encode()
        return Issue(n, 100 + n, url, "Title", "open", sha(BODY), sha("pass"))

    s = Selection(
        Path("/repo"),
        Build(Path("/build"), "manifest", "python", "launcher"),
        "project",
        22,
        "base",
        "plan",
        "candidate",
        "tree",
    )
    h = HostedFacts(
        22,
        "base",
        "plan",
        9,
        issue(6),
        issue(5),
        issue(7),
        12,
        tuple(
            dict(status="Backlog", priority="P3", size="M", rank=8, estimate=3).items()
        ),
    )
    repo = Mock()
    repo.tree_path_names_under.side_effect = lambda *_: tuple(files)
    repo.has_regular_blob.side_effect = lambda tree, p: p in files
    repo.read_blobs.side_effect = lambda tree, paths: {p: files.get(p) for p in paths}
    monkeypatch.setattr(m, "ReadRepository", lambda *a, **kw: repo)
    return Observation(s, h), files


def test_identity_and_relevant_pins(graph):
    o, files = graph
    before = files.copy()
    a = m.resolve(o)
    assert len(a.files) == 6 and a.target == o.hosted.target
    other = replace(
        o,
        selection=replace(o.selection, planning="next"),
        hosted=replace(o.hosted, planning="next"),
    )
    b = m.resolve(other)
    assert a.planning != b.planning and a.fingerprint == b.fingerprint
    assert before == files
    for key in files:
        files[key] += b" " if key == "aitm.user.toml" else b"\n"
        if key.endswith("events.jsonl") or key == path(6):
            files[key] = before[key].replace(b'": ', b'":  ', 1)
        assert m.resolve(o).fingerprint != a.fingerprint
        files[key] = before[key]
    for key in ("candidate", "tree", "build"):
        value = (
            replace(o.selection.build, manifest_digest="new")
            if key == "build"
            else "new"
        )
        assert (
            m.resolve(
                replace(o, selection=replace(o.selection, **{key: value}))
            ).fingerprint
            != a.fingerprint
        )


@pytest.mark.parametrize(
    "field,value",
    [
        ("repository_id", 23),
        ("planning", "other"),
        ("fields", ()),
        ("identity", 105),
        ("url", "https://github.com/other/aitm/issues/6"),
        ("title", "changed"),
        ("state", "closed"),
        ("body_digest", sha(BODY + "!")),
        ("acceptance_digest", sha("Pass")),
    ],
)
def test_wrong_host(graph, field, value):
    o, files = graph
    h = o.hosted
    if hasattr(h, field):
        h = replace(h, **{field: value})
    else:
        h = replace(h, target=replace(h.target, **{field: value}))
    before = files.copy()
    with pytest.raises(Conflict):
        m.resolve(replace(o, hosted=h))
    assert before == files


@pytest.mark.parametrize(
    "n,old,new",
    [
        (5, b"[6, 7]", b"[7]"),
        (6, b'"parent": 5', b'"parent": 7'),
        (7, b"[6]", b"[]"),
        (6, b'"blocked-by": []', b'"blocked-by": [7]'),
        (6, b"pass", b"Pass"),
        (6, b'"id": 6', b'"id": 7'),
        (6, b"Scope", b"scope"),
        (6, b'"rank": 8', b'"rank": 9'),
    ],
)
def test_wrong_record(graph, n, old, new):
    o, files = graph
    files[path(n)] = files[path(n)].replace(old, new)
    before = files.copy()
    with pytest.raises(Conflict):
        m.resolve(o)
    assert before == files


def test_missing_hint_keeps_declaration(graph):
    o, files = graph
    files[path(6)] = files[path(6)].replace(b"[7]", b"[]")
    before = files.copy()
    with pytest.raises(Conflict, match="6 blocks 7"):
        m.resolve(o)
    assert before == files


def test_missing_or_ambiguous(graph):
    o, files = graph
    files[path(6).replace("000", "002")] = files[path(6)]
    with pytest.raises(Conflict):
        m.resolve(o)
    del files[path(6).replace("000", "002")]
    del files[path(7, True)]
    with pytest.raises(Conflict):
        m.resolve(o)


def test_separate_review_and_drift(graph):
    o, files = graph
    files[path(5, True)] = (
        b'{"v":0,"type":"core.draft.created","story":null,"data":{"draft":"draft"}}\n'
        + files[path(5, True)]
    )
    h = o.hosted
    o = replace(
        o,
        hosted=replace(
            h,
            target=replace(h.target, body_digest=sha(BODY.replace("Rank 8", "Rank 4"))),
        ),
    )
    with pytest.raises(m.ReviewRequired) as exc:
        m.resolve(o)
    reasons = exc.value.differences
    assert len(reasons) == 2
    for partial in (reasons[:1], reasons[1:], reasons + reasons):
        with pytest.raises(Conflict):
            m.resolve(o, partial)
    assert m.resolve(o, reasons).target == o.hosted.target
    files[path(5, True)] = b" " + files[path(5, True)]
    with pytest.raises(m.ReviewRequired):
        m.resolve(o, reasons)
    files[path(5, True)] = files[path(5, True)].replace(b"null", b"6")
    with pytest.raises(Conflict):
        m.resolve(o, reasons)


@pytest.mark.parametrize(
    "n,old,new",
    [
        (5, b'"story": 5', b'"story": null'),
        (5, b'"v": 0', b'"v": false'),
        (6, b'"state": "backlog"', b'"state": "done"'),
        (6, b'"parent": 5', b'"parent": 5, "parent": 5'),
        (7, b'"parent": 5', b'"parent": 6'),
    ],
)
def test_corrupt_history(graph, n, old, new):
    o, files = graph
    key = path(n, True)
    files[key] = files[key].replace(old, new)
    with pytest.raises(Conflict):
        m.resolve(o)


def test_matching_stale_rank_prose(graph):
    o, files = graph
    files[path(6)] = files[path(6)].replace(b"Rank 8", b"Rank 4")
    target = replace(o.hosted.target, body_digest=sha(BODY.replace("Rank 8", "Rank 4")))
    with pytest.raises(Conflict):
        m.resolve(replace(o, hosted=replace(o.hosted, target=target)))
