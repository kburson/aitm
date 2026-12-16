import copy

import pytest
from aitm_github.source import NAME, REPO_ID, ROOT

from aitm_history import intake as a

STAMP = "2026-01-01T00:00:00Z"
END = "2026-01-01T02:00:00Z"
CUT = "2026-01-02T00:00:00Z"


def raw(n=1):
    return dict(
        id=n + 100,
        number=n,
        user=dict(id=7),
        title="private title",
        body="Plan Estimate: published 2h",
        state="closed",
        state_reason="completed",
        closed_at=END,
        created_at=STAMP,
        updated_at=STAMP,
        comments=1,
        labels=[],
        html_url=f"https://github.com/{NAME}/issues/{n}",
    )


def sample():
    issue = raw()
    note = dict(
        id=300,
        user=dict(id=7),
        body="Timing Log",
        created_at=END,
        updated_at=END,
        issue_url=f"https://api.github.com{ROOT}/issues/1",
        html_url=issue["html_url"] + "#issuecomment-300",
    )
    inv = [
        {k: issue[k] for k in ("id", "number", "comments", "created_at", "updated_at")}
        | dict(pr=False)
    ]

    def get(path):
        return (
            dict(id=REPO_ID, full_name=NAME, private=False)
            if path == ""
            else [note]
            if "comments" in path
            else [issue]
        ), dict(path=path, sha256="f" * 64, more=False)

    return a.capture(CUT, inv, get), inv, {"1": dict(issue_id=101, total=1, ids=[300])}


def test_coverage():
    data, inv, cross = sample()
    bundle = a.combine(data, inv, cross)
    assert a.validate(bundle) == []
    assert bundle["comments"]["1"][0]["records"][0]["body"] == "Timing Log"
    for key, value in [("title", "changed"), ("actor_id", 0), ("number", 2)]:
        bad = copy.deepcopy(bundle)
        bad["pages"][0]["records"][0]["meta"][key] = value
        with pytest.raises(ValueError):
            a.validate(bad)


@pytest.mark.parametrize(
    "what",
    [
        "missing",
        "duplicated",
        "body",
        "path",
        "identity",
        "cross",
        "count",
        "after",
        "link",
        "shape",
        "inventory",
    ],
)
def test_fail_closed(what):
    data, inv, cross = sample()
    page = data["comments"]["1"][0]
    if what == "missing":
        data["comments"].clear()
    if what == "duplicated":
        page["ids"] *= 2
    if what == "body":
        page["records"][0]["body"] = "changed"
    if what == "path":
        page["proof"]["path"] = "foreign"
    if what == "identity":
        data["identity"]["id"] = 3
    if what == "cross":
        cross["1"]["ids"] = [46]
    if what == "count":
        cross["1"]["total"] = 2
    if what == "after":
        inv[0]["updated_at"] = END
    if what == "link":
        page["proof"]["more"] = True
    if what == "shape":
        data["pages"][0]["records"].clear()
    if what == "inventory":
        inv.clear()
    with pytest.raises(ValueError):
        a.combine(data, inv, cross)


def test_bad_pins():
    with pytest.raises(ValueError):
        a.handoff({}, b"bad", b"bad")


def test_exhaustive_bulk_and_summary_drift():
    issue = raw() | dict(comments=102)
    inv = [
        {k: issue[k] for k in ("id", "number", "comments", "created_at", "updated_at")}
        | dict(pr=False)
    ]

    def note(i):
        return dict(
            id=i,
            created_at=END,
            updated_at=END,
            user=dict(id=7),
            body="Timing Log" if i == 301 else "unselected-text",
            issue_url=f"https://api.github.com{ROOT}/issues/1",
            html_url=issue["html_url"] + f"#issuecomment-{i}",
        )

    def get(path):
        p = dict(path=path, sha256="a" * 64, more=False)
        if not path:
            return dict(id=REPO_ID, full_name=NAME, private=False), p
        if "comments" not in path:
            return [issue], p
        if path.endswith("page=1"):
            return [note(i) for i in range(201, 301)], p | dict(more=True)
        return [note(301)], p

    data = a.capture(CUT, inv, get)
    bundle = a.combine(
        data, inv, {"1": dict(issue_id=101, total=101, ids=list(range(201, 302)))}
    )
    assert a.validate(bundle) == [1]
    assert "unselected-text" not in str(bundle)
    assert len(bundle["comments"]["1"]) == 2
    from aitm_history.archive import pin, preview

    assert preview(bundle, pin(bundle))["counts"]["reasons"]["summary-count-drift"] == 1


def test_cutoff_and_inaccessible():
    data, inv, cross = sample()
    later = inv[0] | dict(
        id=501,
        number=4,
        created_at="2026-01-03T00:00:00Z",
        updated_at="2026-01-03T00:00:00Z",
    )
    assert a.validate(a.combine(data, inv + [later], cross)) == []

    def denied(path):
        raise PermissionError

    with pytest.raises(PermissionError):
        a.capture(CUT, inv, denied)


def test_scope_drift_during_listing():
    _, inv, cross = sample()
    pr = inv[0] | dict(number=2, id=102, pr=True)
    later = raw(3) | dict(
        created_at="2026-01-04T00:00:00Z", updated_at="2026-01-04T00:00:00Z"
    )

    def get(path):
        p = dict(path=path, sha256="f" * 64, more=False)
        if not path:
            return dict(id=REPO_ID, full_name=NAME, private=False), p
        if "comments" in path:
            return [], p
        return [
            raw(),
            raw(2) | dict(pull_request={}, updated_at=END, comments=10),
            later,
        ], p

    data = a.capture(CUT, inv + [pr], get)
    bundle = a.combine(
        data,
        inv + [pr | dict(updated_at=END)],
        {"1": dict(issue_id=101, total=0, ids=[])},
    )
    from aitm_history.archive import pin, preview

    assert preview(bundle, pin(bundle))["counts"]["excluded_issues"] == 1
    data["pages"][0]["inventory"][1]["id"] = 123
    with pytest.raises(ValueError):
        a.combine(data, inv + [pr], cross)


@pytest.mark.parametrize("edited", [False, True])
def test_bulk_parity_with_pinned_reader(edited):
    import json

    from aitm_github.source import Reader, Response, Selection

    issue = raw()
    note = dict(
        id=300,
        user=dict(id=7),
        body="Timing Log\r\n",
        created_at=END,
        updated_at=END,
        issue_url=f"https://api.github.com{ROOT}/issues/1",
        html_url=issue["html_url"] + "#issuecomment-300",
    )
    if edited:
        issue["updated_at"] = note["updated_at"] = "2026-02-01T00:00:00Z"

    def get(path):
        if path == ROOT:
            value = dict(id=REPO_ID, full_name=NAME)
        elif path == ROOT + "/issues/1":
            value = issue
        else:
            assert path == ROOT + "/issues/1/comments?per_page=100&page=1"
            value = [note]
        return Response(200, json.dumps(value).encode(), {})

    selection = Selection(
        NAME, REPO_ID, (1,), CUT, a.PRED, page_size=100, include_actor=True
    )
    result = Reader(selection, _get=get).collect()
    assert result.status == "complete" and len(result.records) == 2
    for observed, source in zip(result.records, [issue, note], strict=True):
        retained = a.record(source, 1, 101, source is note, CUT)
        assert retained["meta"] == observed.metadata
        assert retained["digest"] == observed.digest
        assert retained["body"].encode() == observed.body
        assert retained["meta"]["after_cutoff"] is edited
