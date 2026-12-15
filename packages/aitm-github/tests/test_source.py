"""Pinned raw Markdown fixtures. No network access."""

import json
from dataclasses import replace
from hashlib import sha256
from types import SimpleNamespace

import pytest
import rfc8785
from aitm_core.ext.discovery import discover_installed
from aitm_core.models.config import ExtensionConfig

NAME = "kburson/ai-task-manager"
ROOT = "/repos/" + NAME
URL = "https://github.com/" + NAME + "/issues/7"
AT = "2026-01-01T00:00:00Z"
AFTER = "2026-01-02T00:00:00Z"
REPO = {"id": 1229884288, "full_name": NAME}
ISSUE = dict(
    id=42,
    number=7,
    html_url=URL,
    created_at=AT,
    updated_at=AFTER,
    closed_at=None,
    title="test",
    state="open",
    state_reason=None,
    labels=[dict(name="one")],
    comments=2,
    body=None,
    user=dict(id=9),
)
COMMENT = dict(
    id=100,
    html_url=URL + "#issuecomment-100",
    issue_url="https://api.github.com" + ROOT + "/issues/7",
    created_at=AT,
    updated_at=AFTER,
    body="Timing Log\r\né",
    user=dict(id=9),
)
SKIP = COMMENT | dict(id=101, html_url=URL + "#issuecomment-101", body="private-canary")
LINK = '<https://api.github.com/repositories/1229884288/issues/7/comments?per_page=1&page=2>; rel="next"'


def test_discovery():
    policy = SimpleNamespace(
        config=SimpleNamespace(extensions=ExtensionConfig(enabled=("github",)))
    )
    result = discover_installed(policy).extension_status("github")
    assert result.status == "enabled"
    assert result.registration.backlog_factory is None


def response(value, link="", status=200, **headers):
    from aitm_github.source import Response

    return Response(status, json.dumps(value).encode(), {"link": link, **headers})


def start(*pages, **changes):
    from aitm_github.source import Predicate, Reader, Selection

    calls = []

    def get(path):
        calls.append(path)
        return pages[len(calls) - 1]

    selection = Selection(
        NAME,
        1229884288,
        (7,),
        AT,
        Predicate("timing-log", contains=("Timing Log",)),
        page_size=1,
    )
    return Reader(replace(selection, **changes), get), calls


def fixture():
    return start(
        response(REPO), response(ISSUE), response([COMMENT], LINK), response([SKIP])
    )


def test_exact_pages_and_privacy():
    scan, calls = fixture()
    result = scan.collect()
    assert result.status == "complete"
    assert len(calls) == 4
    issue, comment = result.records
    assert issue.body is None and issue.metadata["body_sha256"] is None
    assert comment.body == b"Timing Log\r\n\xc3\xa9"
    assert comment.metadata["body_sha256"] == sha256(comment.body).hexdigest()
    assert issue.metadata["after_cutoff"] and comment.metadata["after_cutoff"]
    assert "actor_id" not in comment.metadata
    assert (
        comment.digest
        == "d886378f71bcec1317569e28089fab9659a415a91359931347653e1a7b707bd5"
    )
    assert comment.digest == sha256(rfc8785.dumps(comment.metadata)).hexdigest()
    assert "private-canary" not in repr(result)
    assert [(p["evaluated"], p["selected"]) for p in result.pages] == [
        (0, 0),
        (1, 1),
        (1, 0),
    ]
    assert (
        result.pages[1]["response_sha256"]
        == sha256(json.dumps([COMMENT]).encode()).hexdigest()
    )


def test_unavailable_incomplete_empty_and_pr():
    cases = [
        ([response(REPO, status=403)], "unavailable"),
        ([response(REPO | {"id": 1})], "unavailable"),
        ([response(REPO), response(ISSUE), response([])], "incomplete"),
        (
            [
                response(REPO),
                response(ISSUE),
                response([COMMENT], LINK.replace("page=2", "page=3")),
            ],
            "incomplete",
        ),
        (
            [
                response(REPO),
                response(ISSUE),
                response([COMMENT], LINK),
                response([], status=404),
            ],
            "incomplete",
        ),
        (
            [
                response(REPO),
                response(
                    ISSUE
                    | {
                        "pull_request": {},
                        "html_url": URL.replace("/issues/", "/pull/"),
                    }
                ),
            ],
            "complete",
        ),
    ]
    for pages, status in cases:
        scan, calls = start(*pages)
        result = scan.collect()
        assert result.status == status and len(calls) == len(pages)
    assert result.records == () and result.pages[0]["excluded_pr"] == 1
    scan, calls = start(
        response(REPO), response(ISSUE | {"comments": 0, "body": ""}), response([])
    )
    (record,) = scan.collect().records
    assert (
        record.body == b"" and record.metadata["body_sha256"] == sha256(b"").hexdigest()
    )


def test_wrong_scope_cursor_and_retry():
    with pytest.raises(ValueError):
        start(repository="elsewhere/name")
    scan, calls = fixture()
    first = scan.read()
    assert first.cursor and len(calls) == 2
    second = scan.read(first.cursor)
    assert second.cursor != first.cursor
    assert scan.read(first.cursor).status == "incomplete" and len(calls) == 3
    other, calls = fixture()
    assert other.read(second.cursor).status == "incomplete" and not calls
    scan, calls = start(response({}, status=429, **{"retry-after": "42"}))
    result = scan.collect()
    assert (
        result.status == "unavailable" and result.retry_after == 42 and len(calls) == 1
    )
    scan, calls = start(
        response({}, status=503),
        response(REPO),
        response(ISSUE),
        response([], status=403),
    )
    assert scan.collect().status == "incomplete" and len(calls) == 4


@pytest.mark.parametrize(
    "changes",
    [
        dict(version=2),
        dict(regex=".*"),
        dict(callback=print),
        dict(contains=()),
        dict(contains=("é" * 129,)),
        dict(actors=tuple(range(1, 18))),
        dict(end=AFTER),
    ],
)
def test_invalid_predicate(changes):
    from aitm_github.source import Predicate

    with pytest.raises((ValueError, TypeError)):
        start(predicate=Predicate("p", **({"contains": ("a",)} | changes)))


def test_predicate_and_hidden_author():
    from aitm_github.source import Predicate

    for actors, expected in [((1, 9), 2), ((1,), 1)]:
        pred = Predicate(
            "p", actors=actors, start=AT, end=AT, prefix=("Timing",), contains=("Log",)
        )
        scan, _ = start(
            response(REPO),
            response(ISSUE),
            response([COMMENT], LINK),
            response([SKIP]),
            predicate=pred,
        )
        result = scan.collect()
        assert len(result.records) == expected
        assert "actor_id" not in repr(result.records)


def test_sanitized_handoff_and_replay():
    from aitm_github.source import verify_receipt

    scan, _ = fixture()
    proof = scan.receipt("1" * 40, "2" * 64)
    assert "Timing Log\\r" not in json.dumps(proof)
    assert "private-canary" not in str(proof)
    trusted = sha256(rfc8785.dumps(proof)).hexdigest()
    assert verify_receipt(proof, trusted, scan.selection, "1" * 40, "2" * 64)
    assert not verify_receipt(proof, trusted, scan.selection, "1" * 40, "3" * 64)
    assert not verify_receipt(
        proof, trusted, replace(scan.selection, cutoff=AFTER), "1" * 40, "2" * 64
    )
    proof["pages"].pop()
    assert not verify_receipt(proof, trusted, scan.selection, "1" * 40, "2" * 64)


def test_privacy_and_upper_bound():
    scan, _ = start(
        response(REPO),
        response(ISSUE),
        response([COMMENT], LINK),
        response([SKIP | dict(created_at=AFTER, body="Timing Log")]),
        include_actor=True,
    )
    result = scan.collect()
    assert result.status == "complete" and len(result.records) == 2
    assert result.records[1].metadata["actor_id"] == 9
    assert result.pages[-1]["evaluated"] == 0
    scan, calls = start(response(REPO), response(ISSUE), comment_limit=1)
    assert scan.collect().status == "incomplete" and len(calls) == 2


def test_interrupted_page_has_no_partial_comment_leak():
    bad = SKIP | dict(issue_url="https://api.github.com/repos/foreign/issues/7")
    scan, _ = start(
        response(REPO), response(ISSUE), response([COMMENT, bad]), page_size=2
    )
    result = scan.collect()
    assert result.status == "incomplete" and len(result.records) == 1


def test_contradictory_last_and_wrong_pr_locator_are_incomplete():
    bad = LINK.replace('rel="next"', 'rel="last"').replace("page=2", "page=3")
    for rows in [
        (response(ISSUE), response([COMMENT], LINK + ", " + bad)),
        (
            response(
                ISSUE
                | dict(
                    html_url="https://github.com/foreign/repo/pull/7", pull_request={}
                )
            ),
        ),
    ]:
        result = start(response(REPO), *rows)[0].collect()
        assert result.status == "incomplete"
