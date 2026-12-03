import json
import os
import sys

import pytest
from github_transport import (
    GhTransport,
    GitHubTransportError,
    ProcessOutput,
    run_bounded,
)

REPOSITORY = "example/project"
TOKEN = "test-credential"


def response(body=b"{}", *, status=200, headers=(), returncode=0):
    raw = f"HTTP/2 {status} status\r\n".encode()
    raw += b"".join(f"{name}: {value}\r\n".encode() for name, value in headers)
    return ProcessOutput(returncode, raw + b"\r\n" + body)


class Runner:
    def __init__(self, *responses):
        self.responses = iter(responses)
        self.calls = []

    def __call__(self, argv, *, body, credentials, timeout, limit):
        self.calls.append((argv, body, credentials, timeout, limit))
        return next(self.responses)


def transport(runner, **limits):
    return GhTransport("/fixture/gh", REPOSITORY, TOKEN, runner=runner, **limits)


def test_rest_binary_is_host_and_repository_bound(monkeypatch):
    monkeypatch.setenv("GITHUB_TOKEN", "ambient-credential")
    monkeypatch.setenv("GH_HOST", "foreign.invalid")
    runner = Runner(response(b"\x00archive\xff"))
    assert transport(runner, max_bytes=1000).rest("actions/artifacts/12/zip") == (
        b"\x00archive\xff"
    )
    [(argv, body, credentials, timeout, limit)] = runner.calls
    assert argv == (
        "/fixture/gh",
        "api",
        "--hostname",
        "github.com",
        "--include",
        "--method",
        "GET",
        "--",
        "repos/example/project/actions/artifacts/12/zip",
    )
    assert body is None
    assert credentials == {
        "GH_HOST": "github.com",
        "GH_PROMPT_DISABLED": "1",
        "GH_TOKEN": TOKEN,
    }
    assert 0 < timeout <= 90
    assert limit == 1000
    assert TOKEN not in argv


def test_rest_pages_keep_path_and_reduce_byte_budget():
    runner = Runner(
        response(
            b'{"items":[1]}',
            headers=(
                (
                    "Link",
                    '<https://api.github.com/repos/example/project/issues?page=2>; rel="next"',
                ),
            ),
        ),
        response(b'{"items":[2]}'),
    )
    pages = transport(runner, max_bytes=1000).rest_pages("issues?page=1")
    assert pages == ({"items": [1]}, {"items": [2]})
    assert [call[0][-1] for call in runner.calls] == [
        "repos/example/project/issues?page=1",
        "repos/example/project/issues?page=2",
    ]
    assert 0 < runner.calls[1][-1] < runner.calls[0][-1]


def test_rest_pages_accept_pinned_numeric_link_on_original_path():
    first = response(
        b"[1]",
        headers=(
            (
                "Link",
                '<https://api.github.com/repositories/1300192/issues?page=2>; rel="next"',
            ),
        ),
    )
    runner = Runner(first, response(b"[2]"))
    client = transport(runner, repository_id=1300192, max_bytes=1000, max_pages=2)
    assert client.rest_pages("issues?page=1") == ([1], [2])
    assert [call[0][-1] for call in runner.calls] == [
        "repos/example/project/issues?page=1",
        "repos/example/project/issues?page=2",
    ]
    assert runner.calls[1][-1] == 1000 - len(first.stdout)


@pytest.mark.parametrize(
    ("repository_id", "target"),
    [
        (None, "https://api.github.com/repositories/1300192/issues?page=2"),
        (14, "https://api.github.com/repositories/1300192/issues?page=2"),
        (1300192, "https://api.github.com/repositories/1300192/pulls?page=2"),
        (1300192, "https://foreign.invalid/repositories/1300192/issues?page=2"),
        (1300192, "https://api.github.com/repositories/1300192/issues?page=1"),
    ],
    ids=["missing-pin", "wrong-pin", "different-resource", "foreign-host", "loop"],
)
def test_rest_pages_refuse_unbound_numeric_link(repository_id, target):
    runner = Runner(response(headers=(("Link", f'<{target}>; rel="next"'),)))
    limits = {"repository_id": repository_id} if repository_id is not None else {}
    with pytest.raises(GitHubTransportError, match="pagination"):
        transport(runner, **limits).rest_pages("issues?page=1")
    assert len(runner.calls) == 1


@pytest.mark.parametrize(
    "target",
    [
        "https://foreign.invalid/repos/example/project/issues?page=2",
        "https://api.github.com/repos/example/other/issues?page=2",
        "https://api.github.com/repos/example/project/issues?page=1",
    ],
    ids=["foreign-host", "different-repository", "loop"],
)
def test_rest_pages_refuse_unsafe_next_link(target):
    runner = Runner(response(headers=(("Link", f'<{target}>; rel="next"'),)))
    with pytest.raises(GitHubTransportError, match="pagination"):
        transport(runner).rest_pages("issues?page=1")
    assert len(runner.calls) == 1


def test_rest_pages_refuse_page_limit():
    runner = Runner(
        response(
            headers=(
                (
                    "Link",
                    '<https://api.github.com/repos/example/project/issues?page=2>; rel="next"',
                ),
            )
        )
    )
    with pytest.raises(GitHubTransportError, match="page limit"):
        transport(runner, max_pages=1).rest_pages("issues")
    assert len(runner.calls) == 1


@pytest.mark.parametrize(
    "endpoint",
    [
        "https://foreign.invalid",
        "/repos/other/project",
        "../other",
        "branches/%2e%2e/other",
    ],
    ids=["absolute-url", "absolute-path", "traversal", "encoded-traversal"],
)
def test_rest_refuses_endpoints_outside_the_bound_repository(endpoint):
    runner = Runner()
    with pytest.raises(GitHubTransportError, match="invalid endpoint"):
        transport(runner).rest(endpoint)
    assert runner.calls == []


def test_graphql_sends_typed_variables_in_stdin():
    runner = Runner(response(b'{"data":{"repository":{"id":"node"}}}'))
    query = "# fixture\nquery ($cursor:String) { repository { id } }"
    assert transport(runner).graphql(query, {"cursor": None, "page": 12}) == (
        {"repository": {"id": "node"}}
    )
    [(argv, body, _, _, _)] = runner.calls
    assert argv == (
        "/fixture/gh",
        "api",
        "--hostname",
        "github.com",
        "--include",
        "--method",
        "POST",
        "--input",
        "-",
        "--",
        "graphql",
    )
    assert json.loads(body) == {
        "query": query,
        "variables": {"cursor": None, "page": 12},
    }


@pytest.mark.parametrize(
    "payload",
    [
        b'{"data":{},"errors":[{"message":"private response"}]}',
        b'{"data":null}',
        b'{"data":{},"data":{}}',
        b'{"data":{"count":NaN}}',
    ],
    ids=["partial-errors", "missing-data", "duplicate-key", "nonfinite"],
)
def test_graphql_refuses_partial_or_invalid_data(payload):
    with pytest.raises(GitHubTransportError) as raised:
        transport(Runner(response(payload))).graphql("{ viewer { login } }")
    assert raised.value.kind in {"graphql", "invalid-response"}
    assert "private response" not in str(raised.value)


def test_graphql_refuses_mutation_before_runner():
    runner = Runner()
    with pytest.raises(GitHubTransportError, match="read-only GraphQL query"):
        transport(runner).graphql("# comment\nmutation { updateIssue { id } }")
    assert runner.calls == []


@pytest.mark.parametrize(
    ("status", "headers", "kind"),
    [
        (401, (), "authentication"),
        (403, (), "authorization"),
        (403, (("x-ratelimit-remaining", "0"),), "rate-limit"),
        (429, (("retry-after", "1"),), "rate-limit"),
        (404, (), "not-found"),
        (503, (), "provider"),
    ],
    ids=[
        "unauthenticated",
        "forbidden",
        "rate-header",
        "rate-status",
        "missing",
        "server",
    ],
)
def test_http_failures_keep_typed_reason_without_provider_body(status, headers, kind):
    runner = Runner(
        response(b"private response", status=status, headers=headers, returncode=1)
    )
    with pytest.raises(GitHubTransportError) as raised:
        transport(runner).rest()
    assert raised.value.kind == kind
    assert raised.value.status == status
    assert "private response" not in str(raised.value)


def test_transport_rechecks_limit_and_process_failure():
    with pytest.raises(GitHubTransportError, match="byte limit"):
        transport(Runner(response(b"body")), max_bytes=12).rest()
    with pytest.raises(GitHubTransportError, match="command failed"):
        transport(Runner(ProcessOutput(1, b""))).rest()
    with pytest.raises(GitHubTransportError, match="invalid HTTP response"):
        transport(Runner(ProcessOutput(0, b"bad response"))).rest()


@pytest.mark.skipif(os.name != "posix", reason="bounded runner uses POSIX pipes")
def test_bounded_process_reads_stdin_without_network_and_uses_only_explicit_env():
    result = run_bounded(
        (
            sys.executable,
            "-c",
            "import os,sys; sys.stdout.buffer.write(os.environb[b'EXPLICIT'] + sys.stdin.buffer.read())",
        ),
        body=b"data",
        credentials={"EXPLICIT": "fixture-"},
        timeout=5,
        limit=30,
    )
    assert result == ProcessOutput(0, b"fixture-data")


@pytest.mark.skipif(os.name != "posix", reason="bounded runner uses POSIX pipes")
@pytest.mark.parametrize(
    ("program", "timeout", "kind"),
    [
        ("import time; time.sleep(5)", 0.02, "timeout"),
        ("print('x'*64)", 5, "byte-limit"),
    ],
    ids=["timeout", "oversize"],
)
def test_bounded_process_stops_on_timeout_or_byte_limit(program, timeout, kind):
    with pytest.raises(GitHubTransportError) as raised:
        run_bounded(
            (sys.executable, "-c", program),
            body=None,
            credentials={},
            timeout=timeout,
            limit=10,
        )
    assert raised.value.kind == kind


def test_pagination_understands_next_relation_with_other_parameters():
    runner = Runner(
        response(
            headers=(
                (
                    "Link",
                    '<https://api.github.com/repos/example/project/issues?page=2>; title="page two"; rel=next',
                ),
            )
        ),
        response(),
    )
    assert transport(runner).rest_pages("issues") == ({}, {})


def test_rest_rejects_gh_repository_placeholders():
    runner = Runner()
    with pytest.raises(GitHubTransportError, match="invalid endpoint"):
        transport(runner).rest("issues?ref={branch}")
    assert runner.calls == []


def test_paginated_deadline_applies_across_requests(monkeypatch):
    clock = iter((10, 11, 21))
    monkeypatch.setattr("github_transport.time.monotonic", lambda: next(clock))
    runner = Runner(
        response(
            headers=(
                (
                    "Link",
                    '<https://api.github.com/repos/example/project/issues?page=2>; rel="next"',
                ),
            )
        )
    )
    with pytest.raises(GitHubTransportError, match="timed out"):
        transport(runner, timeout=10).rest_pages("issues")
    assert len(runner.calls) == 1


def test_cli_binding_uses_current_token_precedence_and_keychain(monkeypatch):
    import github_transport as module

    monkeypatch.setattr(
        module.shutil, "which", lambda executable: "/fixture/" + executable
    )
    monkeypatch.setenv("GH_HOST", "foreign.invalid")
    monkeypatch.setenv("GH_TOKEN", "first-token")
    monkeypatch.setenv("GITHUB_TOKEN", "second-token")
    calls = []

    def saved_token(argv, *, body, credentials, timeout, limit):
        calls.append(argv)
        assert body is None and timeout <= 90 and limit <= 4096
        assert credentials["GH_HOST"] == "github.com"
        assert credentials["GH_PROMPT_DISABLED"] == "1"
        return ProcessOutput(0, b"saved-token\n")

    monkeypatch.setattr(module, "run_bounded", saved_token)
    runner = Runner(response(), response(), response())
    GhTransport.from_cli(REPOSITORY, runner=runner).rest()
    monkeypatch.delenv("GH_TOKEN")
    GhTransport.from_cli(REPOSITORY, runner=runner).rest()
    monkeypatch.delenv("GITHUB_TOKEN")
    GhTransport.from_cli(REPOSITORY, runner=runner).rest()
    assert [call[2]["GH_TOKEN"] for call in runner.calls] == [
        "first-token",
        "second-token",
        "saved-token",
    ]
    assert calls == [("/fixture/gh", "auth", "token", "--hostname", "github.com")]
