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
    assert result.registration.backlog_factory is not None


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
    return Reader(replace(selection, **changes), _get=get), calls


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
    from aitm_github.source import digest, verify_receipt

    scan, _ = fixture()
    proof = scan.receipt("1" * 40, "2" * 64, "4" * 40)
    assert "Timing Log\\r" not in json.dumps(proof)
    assert "private-canary" not in str(proof)
    for version in ("0.1.0", "0.3.0"):
        original = proof | dict(version=version)
        args = (
            original,
            digest(original),
            scan.selection,
            "1" * 40,
            "2" * 64,
            "4" * 40,
        )
        assert not verify_receipt(*args)
        assert verify_receipt(*args, expected_version=version) == (version == "0.1.0")
    trusted = sha256(rfc8785.dumps(proof)).hexdigest()
    assert verify_receipt(proof, trusted, scan.selection, "1" * 40, "2" * 64, "4" * 40)
    assert not verify_receipt(
        proof, trusted, scan.selection, "1" * 40, "3" * 64, "4" * 40
    )
    assert not verify_receipt(
        proof,
        trusted,
        replace(scan.selection, cutoff=AFTER),
        "1" * 40,
        "2" * 64,
        "4" * 40,
    )
    from aitm_github.source import digest

    assert not verify_receipt(
        proof, "0" * 64, scan.selection, "1" * 40, "2" * 64, "4" * 40
    )
    assert not verify_receipt(
        proof, trusted, scan.selection, "9" * 40, "2" * 64, "4" * 40
    )
    proof["pages"][1]["page"] = 3
    assert not verify_receipt(
        proof, digest(proof), scan.selection, "1" * 40, "2" * 64, "4" * 40
    )
    proof["pages"].pop()
    assert not verify_receipt(
        proof, trusted, scan.selection, "1" * 40, "2" * 64, "4" * 40
    )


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


def test_no_rate_delay_for_permission(monkeypatch):
    import time

    monkeypatch.setattr(time, "time", lambda: 100)
    for headers, delay, cause in [
        (
            {"x-ratelimit-reset": "200", "x-ratelimit-remaining": "9"},
            None,
            "permission",
        ),
        ({"x-ratelimit-reset": "200", "x-ratelimit-remaining": "0"}, 100, "rate-limit"),
        ({"retry-after": "Thu, 01 Jan 1970 00:03:20 GMT"}, 100, "rate-limit"),
    ]:
        r = start(response({}, status=403, **headers))[0].collect()
        assert (r.retry_after, r.reason) == (delay, cause)
    r, calls = start(response({}, status=502), response({}, status=503))
    assert r.collect().reason == "transport" and len(calls) == 2
    with pytest.raises(ValueError):
        start(repository_id=1)
    assert (
        start(response(REPO | dict(full_name="x/y")))[0].collect().reason == "identity"
    )


def test_cutoff_counts_and_independent_filters():
    from aitm_github.source import Predicate

    for body, predicate in [
        ("Timing Log", dict(start=AFTER)),
        ("a", dict(prefix=("b",))),
        ("a", dict(contains=("b",))),
        (None, {}),
        ("", {}),
    ]:
        pred = Predicate(
            "p",
            **(
                predicate
                if "start" not in predicate
                else predicate | dict(prefix=("T",))
            )
            if predicate
            else dict(contains=("a",)),
        )
        scan, _ = start(
            response(REPO),
            response(ISSUE | dict(comments=1)),
            response([COMMENT | dict(body=body)]),
            cutoff=AFTER,
            predicate=pred,
        )
        assert scan.collect().pages[-1]["selected"] == 0
    scan, _ = start(response(REPO), response(ISSUE | dict(created_at=AFTER)))
    result = scan.collect()
    assert result.pages[0]["post_cutoff"] == result.pages[0]["rows"] == 1
    with pytest.raises(ValueError):
        start(cutoff="2999-01-01T00:00:00Z")


def test_public_transport_only_get(monkeypatch):
    from unittest.mock import Mock

    from aitm_github import source

    factory = Mock()
    monkeypatch.setattr(source, "HTTPSConnection", factory)
    reply = factory.return_value.getresponse.return_value
    reply.status = 302
    reply.read.return_value = b""
    reply.getheaders.return_value = [("Location", "https://example.invalid")]
    assert source._public_get(ROOT).status == 302
    call = factory.return_value.request.call_args
    assert call.args == ("GET", ROOT)
    assert set(call.kwargs["headers"]) == {
        "User-Agent",
        "Accept",
        "X-GitHub-Api-Version",
    }
    assert factory.return_value.request.call_count == 1
    reply.read.return_value = b"x" * (source.MAX_BYTES + 1)
    with pytest.raises(ValueError):
        source._public_get(ROOT)


def test_disabled_and_doctor():
    from aitm_core.ext.discovery import mount_extension_command
    from typer.testing import CliRunner

    for enabled in [(), ("github",)]:
        policy = SimpleNamespace(
            config=SimpleNamespace(extensions=ExtensionConfig(enabled=enabled))
        )
        selected = mount_extension_command(discover_installed(policy), "github")
        if not enabled:
            assert selected.registration is None
        else:
            assert (
                "legacy-source/v1"
                in CliRunner().invoke(selected.registration, ["doctor"]).stdout
            )


def test_fixed_receipt_and_response_digests():
    from aitm_github.source import digest

    proof = fixture()[0].receipt("1" * 40, "2" * 64, "4" * 40)
    assert (
        proof["pages"][1]["response_sha256"]
        == "db48bd4495908859fae8884cfce14bd27c93dc7c02567e532098f588e9710237"
    )
    assert (
        proof["request_sha256"]
        == "62a00d62d5b67f94c2746d21b98c4855931876707905eb7f18c7d100864c28bf"
    )
    assert (
        proof["pages"][0]["predicate_sha256"]
        == "e381abcdb0d80644690e536963401d62a45cb7ce117cce4f29048c08af2c0cd7"
    )
    assert (
        digest(proof | dict(version="0.1.0", acquired_at="2026-01-03T00:00:00+00:00"))
        == "d84d8660eee66313218a160dee06d5db29b94751f04eb323996d3b4a5f73baab"
    )


def test_unbound_host_has_no_implicit_authority():
    from typer.testing import CliRunner

    from aitm_github import commands, extension

    manifest = extension()
    assert manifest.version == "0.2.0"
    with pytest.raises(RuntimeError):
        manifest.githost_factory()
    text = CliRunner().invoke(commands(), ["doctor"]).stdout
    assert (
        "unbound" in text
        and "governed writes disabled" in text
        and "live qualification unknown" in text
    )
