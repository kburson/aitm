import json
import os
import stat
import sys
import tarfile
from dataclasses import replace
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZipInfo

import pytest
from github_transport import (
    GhTransport,
    GitHubTransportError,
    ProcessOutput,
    run_bounded,
)

from tools.ci import gh_release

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


DISPATCH_NONCE = "ab" * 32
DISPATCH_CANDIDATE = {"candidate_commit": "ab" * 20, "candidate_tree": "cd" * 20}
DISPATCH_RECEIPT = {
    "workflow_run_id": 48786783169,
    "run_url": "https://api.github.com/repos/example/project/actions/runs/48786783169",
    "html_url": "https://github.com/example/project/actions/runs/48786783169",
}


def test_delivery_dispatch_sends_typed_single_request():
    runner = Runner(response(json.dumps(DISPATCH_RECEIPT).encode()))
    assert (
        transport(runner).dispatch_delivery_workflow(
            419159241, "codex/candidate", DISPATCH_NONCE, **DISPATCH_CANDIDATE
        )
        == 48786783169
    )
    [(argv, body, credentials, _, _)] = runner.calls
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
        "repos/example/project/actions/workflows/419159241/dispatches",
    )
    assert json.loads(body) == {
        "ref": "codex/candidate",
        "inputs": {"dispatch_value": DISPATCH_NONCE, **DISPATCH_CANDIDATE},
        "return_run_details": True,
    }
    assert credentials["GH_TOKEN"] == TOKEN
    assert TOKEN not in argv and DISPATCH_NONCE not in argv


def test_delivery_dispatch_rejects_invalid_request():
    runner = Runner()
    client = transport(runner)
    invalid_requests = [
        (True, "trunk", DISPATCH_NONCE),
        (0, "trunk", DISPATCH_NONCE),
        (2**63, "trunk", DISPATCH_NONCE),
        (419159241, "trunk\n", DISPATCH_NONCE),
        (419159241, "-trunk", DISPATCH_NONCE),
        (419159241, "branch//trunk", DISPATCH_NONCE),
        (419159241, "branch/../trunk", DISPATCH_NONCE),
        (419159241, "branch/.hidden", DISPATCH_NONCE),
        (419159241, "branch.lock/trunk", DISPATCH_NONCE),
        (419159241, "branch/", DISPATCH_NONCE),
        (419159241, "a" * 256, DISPATCH_NONCE),
        (419159241, "trunk", DISPATCH_NONCE.upper()),
        (419159241, "trunk", DISPATCH_NONCE[:-1]),
        (419159241, "trunk", DISPATCH_NONCE + "\n"),
    ]
    for request in invalid_requests:
        with pytest.raises(GitHubTransportError) as raised:
            client.dispatch_delivery_workflow(*request, **DISPATCH_CANDIDATE)
        assert raised.value.kind == "configuration"
    for field in DISPATCH_CANDIDATE:
        for malformed in ("ab" * 19, "AB" * 20, "g" * 40):
            with pytest.raises(GitHubTransportError) as raised:
                client.dispatch_delivery_workflow(
                    419159241,
                    "trunk",
                    DISPATCH_NONCE,
                    **{**DISPATCH_CANDIDATE, field: malformed},
                )
            assert raised.value.kind == "configuration"
    assert runner.calls == []


def test_delivery_dispatch_refuses_unverified_receipt():
    altered_details = (
        {"workflow_run_id": True},
        {"workflow_run_id": "48786783169"},
        {"workflow_run_id": 48786783169.0},
        {"workflow_run_id": 0},
        {
            "workflow_run_id": 9223372036854775808,
            "run_url": "https://api.github.com/repos/example/project/actions/runs/9223372036854775808",
            "html_url": "https://github.com/example/project/actions/runs/9223372036854775808",
        },
        {"run_url": "https://api.github.com/repos/example/project/actions/runs/51"},
        {
            "run_url": "https://api.github.com/repos/example/other/actions/runs/48786783169",
        },
        {
            "run_url": "https://api.github.com.invalid/repos/example/project/actions/runs/48786783169",
        },
        {
            "html_url": "https://github.com/example/project/actions/runs/48786783169?attempt=1",
        },
    )
    invalid_responses = [
        response(b"", status=204),
        response(json.dumps(DISPATCH_RECEIPT).encode(), status=201),
        response(b'{"message":"private provider response"}', status=422, returncode=1),
        response(b"[]"),
        response(b'{"workflow_run_id":1,"workflow_run_id":2}'),
        response(b'{"workflow_run_id":48786783169}'),
    ]
    invalid_responses.extend(
        response(json.dumps(DISPATCH_RECEIPT | details).encode())
        for details in altered_details
    )
    for receipt in invalid_responses:
        runner = Runner(receipt)
        with pytest.raises(GitHubTransportError) as raised:
            transport(runner).dispatch_delivery_workflow(
                419159241, "trunk", DISPATCH_NONCE, **DISPATCH_CANDIDATE
            )
        assert raised.value.kind in {"invalid-response", "provider"}
        assert "private provider response" not in str(raised.value)
        assert len(runner.calls) == 1


def test_delivery_dispatch_propagates_lost_acknowledgment_without_retry():
    calls = []

    def timeout(*args, **kwargs):
        calls.append((args, kwargs))
        raise GitHubTransportError("timeout", "GitHub command timed out")

    with pytest.raises(GitHubTransportError) as raised:
        transport(timeout).dispatch_delivery_workflow(
            419159241, "trunk", DISPATCH_NONCE, **DISPATCH_CANDIDATE
        )
    assert raised.value.kind == "timeout"
    assert len(calls) == 1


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


def test_sweep_issue_update_replays_only_the_bound_body_and_reads_it_back():
    import scheduled_sweep_flag as sweep

    binding = {"issue_number": 999, "issue_id": 1000, "activation_floor": sweep.FLOOR}
    initial = sweep.render_body(None)
    record = {
        "schema": sweep.SCHEMA,
        "state": "active",
        "run": {
            "repository_id": sweep.REPO_ID,
            "workflow_id": sweep.WORKFLOW_ID,
            "run_id": 42,
            "run_number": 5,
            "run_attempt": 1,
            "head_sha": "a" * 40,
            "conclusion": "failure",
            "result_at": "2026-11-21T04:07:11Z",
        },
    }
    revised = sweep.render_body(record)

    def issue(body):
        return response(
            json.dumps(
                {
                    "data": {
                        "repository": {
                            "nameWithOwner": sweep.REPO,
                            "databaseId": sweep.REPO_ID,
                            "issue": {
                                "number": 999,
                                "databaseId": 1000,
                                "state": "OPEN",
                                "title": sweep.TITLE,
                                "body": body,
                                "lastEditedAt": None,
                                "editor": {"__typename": "Bot", "databaseId": 222},
                            },
                        }
                    }
                }
            ).encode()
        )

    github_responses = Runner(issue(initial), response(b"{}"), issue(revised))
    github = sweep.SweepGitHub(
        "/fixture/gh", sweep.REPO, TOKEN, runner=github_responses
    )
    store = sweep.IssueStore(github, binding, writable=True)
    assert store.read() == sweep.Snapshot(initial, None, 222, None)
    store.write(revised)
    assert store.read() == sweep.Snapshot(revised, None, 222, record)

    assert [(argv[6], argv[7:]) for argv, *_ in github_responses.calls] == [
        ("POST", ("--input", "-", "--", "graphql")),
        ("PATCH", ("--input", "-", "--", "repos/kburson/aitm/issues/999")),
        ("POST", ("--input", "-", "--", "graphql")),
    ]
    payloads = [json.loads(body) for _, body, *_ in github_responses.calls]
    assert payloads == [
        {"query": sweep.ISSUE_QUERY, "variables": {"number": 999}},
        {"body": revised},
        {"query": sweep.ISSUE_QUERY, "variables": {"number": 999}},
    ]
    assert all(reply[-1] == 65536 for reply in github_responses.calls)


@pytest.mark.parametrize(
    ("provider_reply", "expected"),
    [
        (response(b'{"id":42}'), {"id": 42}),
        (response(status=404, returncode=1), None),
        (response(status=404), "hold"),
        (response(b"{}" * 32768, status=404, returncode=1), "hold"),
        (response(status=403, returncode=1), "hold"),
        (response(b'{"id":42}', status=201), "hold"),
        (response(b"[]"), "hold"),
        (ProcessOutput(1, b"not an HTTP reply"), "hold"),
    ],
)
def test_sweep_original_attempt_distinguishes_missing_from_unexpected_replies(
    provider_reply, expected
):
    import scheduled_sweep_flag as sweep

    runner = Runner(provider_reply)
    github = sweep.SweepGitHub("/fixture/gh", sweep.REPO, TOKEN, runner=runner)
    if expected == "hold":
        with pytest.raises(sweep.Hold, match="cached attempt unavailable"):
            github.optional_attempt(42)
    else:
        assert github.optional_attempt(42) == expected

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
        "repos/kburson/aitm/actions/runs/42/attempts/1",
    )
    assert body is None
    assert credentials["GH_TOKEN"] == TOKEN and TOKEN not in argv
    assert 0 < timeout <= 30 and limit == 65536


def test_sweep_issue_read_refuses_partial_graphql_and_check_has_no_writer():
    import scheduled_sweep_flag as sweep

    runner = Runner(response(b'{"data":{},"errors":[{"message":"partial"}]}'))
    github = sweep.SweepGitHub("/fixture/gh", sweep.REPO, TOKEN, runner=runner)
    store = sweep.IssueStore(github, {"issue_number": 999})
    with pytest.raises(sweep.Hold, match="advisory issue query failed"):
        store.read()
    with pytest.raises(sweep.Hold, match="advisory write is unavailable"):
        store.write("body")
    assert len(runner.calls) == 1


def test_sweep_named_reads_pin_workflow_history_jobs_and_checks():
    import scheduled_sweep_flag as sweep

    start = sweep.utc_timestamp("2026-11-21T04:00:00Z")
    end = sweep.utc_timestamp("2026-11-21T05:00:00Z")
    routes = (
        "actions/workflows/425235652/runs"
        "?event=schedule&branch=trunk"
        "&created=2026-11-21T04%3A00%3A00Z..2026-11-21T05%3A00%3A00Z"
    )
    history_page = f"{routes}&per_page=100"
    contents = f"contents/.github/workflows/category-full-sweep.yml?ref={'a' * 40}"
    runner = Runner(
        response(b'{"id":1450406435}'),
        response(b'{"id":425235652}'),
        response(b'{"total_count":2}'),
        response(
            b'{"total_count":2,"workflow_runs":[{"id":41}]}',
            headers=(
                (
                    "Link",
                    f'<https://api.github.com/repositories/1450406435/{history_page}&page=2>; rel="next"',
                ),
            ),
        ),
        response(b'{"total_count":2,"workflow_runs":[{"id":42}]}'),
        response(b'{"id":42}'),
        response(b'{"type":"file"}'),
        response(b'{"total_count":1,"jobs":[{"id":50}]}'),
        response(b'{"id":16}'),
        response(b'{"id":50}'),
    )
    github = sweep.SweepGitHub("/fixture/gh", sweep.REPO, TOKEN, runner=runner)
    assert github.repository() == {"id": 1450406435}
    assert github.workflow() == {"id": 425235652}
    assert github.history_count(start, end) == 2
    assert github.history_runs(start, end) == [{"id": 41}, {"id": 42}]
    assert github.original_attempt(42) == {"id": 42}
    assert github.workflow_content("a" * 40) == {"type": "file"}
    assert github.attempt_jobs(42) == [{"id": 50}]
    assert github.check_suite(16) == {"id": 16}
    assert github.check_run(50) == {"id": 50}

    assert [call[0][-1] for call in runner.calls] == [
        "repos/kburson/aitm",
        *[
            f"repos/kburson/aitm/{endpoint}"
            for endpoint in (
                "actions/workflows/425235652",
                f"{routes}&per_page=1",
                history_page,
                f"{history_page}&page=2",
                "actions/runs/42/attempts/1",
                contents,
                "actions/runs/42/attempts/1/jobs?per_page=100",
                "check-suites/16",
                "check-runs/50",
            )
        ],
    ]
    assert all(
        call[0][6:8] == ("GET", "--") and call[1] is None for call in runner.calls
    )


def test_sweep_refuses_wrong_repo_target_and_unconfirmed_update():
    import scheduled_sweep_flag as sweep

    runner = Runner(response(b'{"message":"private"}', status=503, returncode=1))
    with pytest.raises(sweep.Hold, match="repository binding disagrees"):
        sweep.SweepGitHub("/fixture/gh", REPOSITORY, TOKEN, runner=runner)
    assert not runner.calls

    github = sweep.SweepGitHub("/fixture/gh", sweep.REPO, TOKEN, runner=runner)
    with pytest.raises(sweep.Hold, match="update could not be confirmed") as error:
        github.update_issue_body(999, "revised")
    assert "private" not in str(error.value)
    assert len(runner.calls) == 1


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


def release_archive(asset, executable, *, kind="regular"):
    raw = BytesIO()
    name = asset.member
    if asset.name.endswith(".zip"):
        with ZipFile(raw, "w") as archive:
            if kind != "missing":
                entry = ZipInfo(name)
                entry.create_system = 3
                mode = stat.S_IFLNK if kind == "link" else stat.S_IFREG
                entry.external_attr = (mode | 0o755) << 16
                archive.writestr(entry, executable)
            archive.writestr("../outside", b"never materialize this member")
    else:
        with tarfile.open(fileobj=raw, mode="w:gz") as archive:
            if kind != "missing":
                entry = tarfile.TarInfo(name)
                if kind == "link":
                    entry.type = tarfile.SYMTYPE
                    entry.linkname = "../outside"
                    archive.addfile(entry)
                else:
                    entry.size = len(executable)
                    entry.mode = 0o755
                    archive.addfile(entry, BytesIO(executable))
            entry = tarfile.TarInfo("../outside")
            payload = b"never materialize this member"
            entry.size = len(payload)
            archive.addfile(entry, BytesIO(payload))
    return raw.getvalue()


def select_release(monkeypatch, key, body, *, match=True):
    reviewed = gh_release._ASSETS[key]
    digest = sha256(body).hexdigest() if match else reviewed.sha256
    monkeypatch.setitem(gh_release._ASSETS, key, replace(reviewed, sha256=digest))
    monkeypatch.setattr(gh_release.platform, "system", lambda: key[0])
    monkeypatch.setattr(gh_release.platform, "machine", lambda: key[1])
    return reviewed


@pytest.mark.parametrize(
    "key", [("Linux", "x86_64"), ("Darwin", "arm64")], ids=["linux", "darwin"]
)
def test_release_bootstrap_installs_only_exact_executable_and_probes_same_path(
    tmp_path, monkeypatch, key
):
    executable = b"fixture executable bytes\x00\xff"
    body = release_archive(gh_release._ASSETS[key], executable)
    asset = select_release(monkeypatch, key, body)
    for key in (
        "GH_TOKEN",
        "GITHUB_TOKEN",
        "GH_CONFIG_DIR",
        "HOME",
        "XDG_STATE_HOME",
        "XDG_CACHE_HOME",
        "XDG_CONFIG_HOME",
    ):
        monkeypatch.setenv(key, "ambient-fixture")
    runner = Runner(
        ProcessOutput(0, body),
        ProcessOutput(0, b"gh version 2.97.0 (fixture)\n"),
    )
    result = gh_release.GhReleaseBootstrap(runner=runner).install(tmp_path)

    assert result.is_absolute() and result.parent.parent == tmp_path.resolve()
    assert result.name == "gh" and result.read_bytes() == executable
    assert stat.S_IMODE(result.stat().st_mode) == 0o700
    assert list(result.parent.iterdir()) == [result]
    assert not (tmp_path / "outside").exists()
    downloaded, version = runner.calls
    download_argv, request_body, credentials, deadline, limit = downloaded
    assert download_argv[0] == "/usr/bin/curl" and download_argv[1] == "--disable"
    assert (
        download_argv[-1]
        == f"https://github.com/cli/cli/releases/download/v2.97.0/{asset.name}"
    )
    assert request_body is None and credentials == {"PATH": os.defpath}
    assert deadline > 0 and len(body) <= limit
    assert version[0] == (str(result), "--version")
    assert version[2] == {
        "PATH": os.defpath,
        "HOME": str(result.parent),
        "XDG_STATE_HOME": str(result.parent / "state"),
        "XDG_CACHE_HOME": str(result.parent / "cache"),
        "XDG_CONFIG_HOME": str(result.parent / "config"),
    }


@pytest.mark.parametrize(
    ("key", "fault", "reason"),
    [
        (("Linux", "x86_64"), "checksum", "checksum"),
        (("Linux", "x86_64"), "link", "regular executable"),
        (("Darwin", "arm64"), "link", "regular executable"),
        (("Darwin", "arm64"), "missing", "one executable"),
        (("Linux", "x86_64"), "truncated", "archive"),
        (("Darwin", "arm64"), "truncated", "archive"),
    ],
    ids=[
        "checksum",
        "tar-link",
        "zip-link",
        "missing",
        "tar-truncated",
        "zip-truncated",
    ],
)
def test_release_bootstrap_refuses_unverified_or_unsafe_archives(
    tmp_path, monkeypatch, key, fault, reason
):
    asset = gh_release._ASSETS[key]
    raw = release_archive(asset, b"release fixture", kind=fault)
    if fault == "checksum":
        raw = b"invalid archive that must never be parsed"
    elif fault == "truncated":
        raw = raw[:-8]
    select_release(monkeypatch, key, raw, match=fault != "checksum")
    runner = Runner(ProcessOutput(0, raw))
    with pytest.raises(gh_release.ReleaseError, match=reason):
        gh_release.GhReleaseBootstrap(runner=runner).install(tmp_path)
    assert len(runner.calls) == 1
    assert list(tmp_path.iterdir()) == []


def test_release_bootstrap_failed_version_never_leaves_install(tmp_path, monkeypatch):
    key = ("Linux", "x86_64")
    raw = release_archive(gh_release._ASSETS[key], b"release fixture")
    select_release(monkeypatch, key, raw)
    runner = Runner(ProcessOutput(0, raw), ProcessOutput(0, b"gh version 0.0.0\n"))
    with pytest.raises(gh_release.ReleaseError, match="version"):
        gh_release.GhReleaseBootstrap(runner=runner).install(tmp_path)
    selected = Path(runner.calls[-1][0][0])
    assert not selected.exists()
    assert list(tmp_path.iterdir()) == []


def test_release_bootstrap_refuses_unsupported_host_without_a_download(
    tmp_path, monkeypatch
):
    monkeypatch.setattr(gh_release.platform, "system", lambda: "Windows")
    runner = Runner()
    with pytest.raises(gh_release.ReleaseError, match="unsupported"):
        gh_release.GhReleaseBootstrap(runner=runner).install(tmp_path)
    assert not runner.calls
