"""Independent REST fixtures. No live credential, repository or subprocess."""

import json
import subprocess
from pathlib import Path
from unittest.mock import Mock

import pytest
from aitm_core.local_checks.inputs import Conflict, Unavailable

from aitm_github import local_inputs as m

BASE = "https://api.github.com/repos/kburson/aitm"


def issue(n):
    return dict(
        id=n + 100,
        number=n,
        repository_url=BASE,
        html_url=f"https://github.com/kburson/aitm/issues/{n}",
        state="open",
        title="Title",
        body="Intro\n## Acceptance\ncheck",
    )


@pytest.fixture
def data():
    parent, target, dependent = map(issue, [1, 2, 3])
    parent["sub_issues_summary"] = {"total": 1}
    target.update(
        parent_issue_url=BASE + "/issues/1",
        issue_dependencies_summary=dict(total_blocking=1, total_blocked_by=0),
    )
    dependent["issue_dependencies_summary"] = dict(total_blocked_by=1)
    fields = [
        dict(
            name=name,
            id=i,
            data_type="number" if type(v) is int else "single_select",
            value=v if type(v) is int else {"name": {"raw": v}},
        )
        for name, i, v in [
            ("Status", 441111003, "Backlog"),
            ("Priority", 441112050, "P3"),
            ("Size", 441112051, "M"),
            ("Rank", 441171765, 330),
            ("Estimate", 441112053, 4),
        ]
    ]
    return dict(
        actor={"id": 7},
        repo=dict(id=42, full_name="kburson/aitm", default_branch="trunk"),
        board=dict(
            node_id="PVT_kwHOABCEY84Bq1hZ",
            number=24,
            owner=dict(login="kburson"),
            state="open",
        ),
        fields=fields,
        item=[
            dict(
                id=91,
                content_type="Issue",
                archived_at=None,
                content=target.copy(),
                project_url="https://api.github.com/users/kburson/projectsV2/24",
                fields=[f.copy() for f in fields],
            )
        ],
        parent=parent,
        target=target,
        dependent=dependent,
        children=[target.copy()],
        incoming=[],
        blocking=[dependent.copy()],
        blocked=[target.copy()],
        trunk=dict(ref="refs/heads/trunk", object=dict(type="commit", sha="a" * 40)),
        planning=dict(
            ref="refs/heads/planning", object=dict(type="commit", sha="b" * 40)
        ),
    )


@pytest.fixture
def access(tmp_path):
    cli = tmp_path / "gh"
    cli.write_text("approved")
    return m.Access(
        cli,
        m.digest(cli),
        tmp_path,
        7,
        42,
        91,
        m.Key(1, 101),
        m.Key(2, 102),
        m.Key(3, 103),
    )


def source(access, data):
    paths = m.routes(access)

    def reply(args, **kwargs):
        name = next(k for k, path in paths.items() if path == args[-1])
        return subprocess.CompletedProcess(
            args, 0, b"HTTP/2.0 200 OK\r\n\r\n" + json.dumps(data[name]).encode()
        )

    return Mock(side_effect=reply)


def test_single_use_fixed_gets(access, data, monkeypatch):
    monkeypatch.setenv("GH_TOKEN", "never-inherit")
    transport = source(access, data)
    r = m.LocalGitHubReader(access, transport, lambda: 0)
    facts = r.read()
    assert (
        facts.target.identity == 102
        and facts.parent.number == 1
        and facts.dependent.number == 3
    )
    assert dict(facts.fields) == dict(
        status="Backlog", priority="P3", size="M", rank=330, estimate=4
    )
    with pytest.raises(Unavailable):
        r.read()
    assert transport.call_count == 15
    for args, kw in transport.call_args_list:
        assert list(args[0][:-1]) == [
            str(access.cli),
            "api",
            "--hostname",
            "github.com",
            "--method",
            "GET",
            "--include",
            "-H",
            "Cache-Control: no-cache",
        ]
        assert "GH_TOKEN" not in kw["env"] and kw["env"]["HOME"] == str(access.home)
        assert kw["timeout"] == 15 and kw["stdin"] == subprocess.DEVNULL
        assert Path(kw["cwd"]) == Path("/")
    assert (
        transport.call_args_list[0].args[0][-1]
        == transport.call_args_list[-1].args[0][-1]
        == "user"
    )
    assert any(
        "fields=441111003,441112050,441112051,441171765,441112053" in a.args[0][-1]
        for a in transport.call_args_list
    )


@pytest.mark.parametrize(
    "method,name,body",
    [
        ("POST", "repo", None),
        ("PUT", "repo", None),
        ("PATCH", "repo", None),
        ("DELETE", "repo", None),
        ("GET", "graphql", None),
        ("GET", "repo", {}),
        ("GET", "https://example.org", None),
    ],
)
def test_no_write_or_caller_path(access, method, name, body):
    transport = Mock()
    with pytest.raises(Conflict):
        m.LocalGitHubReader(access, transport).request(name, method, body)
    transport.assert_not_called()


@pytest.mark.parametrize("status", [301, 401, 403, 429, 503])
def test_http_error(access, status):
    transport = Mock(
        return_value=subprocess.CompletedProcess(
            [], 1, f"HTTP/2.0 {status} error\n\nprivate".encode()
        )
    )
    with pytest.raises(Unavailable) as e:
        m.LocalGitHubReader(access, transport).read()
    assert "private" not in str(e.value)


@pytest.mark.parametrize(
    "raw",
    [
        b"HTTP/2.0 200 OK\nLink: more\n\n{}",
        b"HTTP/2.0 200 OK\n\n{",
        b'HTTP/2.0 200 OK\n\n{"data":{},"errors":[{}]}',
    ],
)
def test_partial_response(access, raw):
    with pytest.raises(Unavailable):
        m.LocalGitHubReader(
            access, Mock(return_value=subprocess.CompletedProcess([], 0, raw))
        ).read()


@pytest.mark.parametrize(
    "change",
    [
        lambda x: x["fields"].pop(),
        lambda x: x["item"][0]["fields"].pop(),
        lambda x: x["item"][0]["fields"][1].update(data_type="wrong"),
        lambda x: x["item"].clear(),
        lambda x: x["item"].append(x["item"][0]),
        lambda x: x["item"][0].update(archived_at="yesterday"),
        lambda x: x["item"][0]["content"].update(id=5),
        lambda x: x["target"].update(parent_issue_url="other"),
        lambda x: x["actor"].update(id=True),
        lambda x: x["actor"].update(id=8),
        lambda x: x["repo"].update(id=4),
        lambda x: x["children"].clear(),
        lambda x: x["blocked"].clear(),
        lambda x: x["blocking"][0].update(repository_url="wrong"),
        lambda x: x["incoming"].append({}),
        lambda x: x["board"].update(node_id="wrong"),
        lambda x: x["planning"]["object"].update(sha="short"),
    ],
)
def test_no_partial_observation(access, data, change):
    change(data)
    with pytest.raises((Conflict, Unavailable)):
        m.LocalGitHubReader(access, source(access, data)).read()


def test_expiry_and_account_switch(access, data):
    calls = source(access, data)
    with pytest.raises(Unavailable):
        m.LocalGitHubReader(access, calls, iter([0, 61]).__next__).read()
    calls.assert_not_called()
    with pytest.raises(Unavailable):
        m.LocalGitHubReader(access, calls, iter([0, 0, 61]).__next__).read()
    assert calls.call_count == 1

    def switch(*a, **kw):
        response = calls(*a, **kw)
        data["actor"]["id"] = 8
        return response

    with pytest.raises(Conflict):
        m.LocalGitHubReader(access, switch).read()


def test_wrong_cli_or_missing_home(access):
    transport = Mock()
    access.cli.write_text("replacement")
    with pytest.raises(Conflict):
        m.LocalGitHubReader(access, transport).read()
    transport.assert_not_called()


def test_deny_even_during_live_sequence(access, data):
    double = source(access, data)
    attempted = False

    def transport(*args, **kwargs):
        nonlocal attempted
        if not attempted:
            attempted = True
            with pytest.raises(Conflict):
                reader.request("repo", "POST")
            with pytest.raises(Conflict):
                reader.request("other")
            with pytest.raises(Conflict):
                reader.request("item", body={})
        return double(*args, **kwargs)

    reader = m.LocalGitHubReader(access, transport)
    reader.read()
    assert attempted and double.call_count == 15


def test_missing_login_home(access):
    from dataclasses import replace

    transport = Mock()
    with pytest.raises(Unavailable):
        m.LocalGitHubReader(
            replace(access, home=access.home / "missing"), transport
        ).read()
    transport.assert_not_called()


def test_no_deadline_extension_on_last_response(access, data):
    calls = source(access, data)
    now = [0]

    def transport(*args, **kwargs):
        value = calls(*args, **kwargs)
        if calls.call_count == 15:
            now[0] = 60
        return value

    with pytest.raises(Unavailable):
        m.LocalGitHubReader(access, transport, lambda: now[0]).read()


def test_transport_timeout_is_sanitized(access):
    transport = Mock(side_effect=subprocess.TimeoutExpired("private", 1))
    with pytest.raises(Unavailable) as exc:
        m.LocalGitHubReader(access, transport).read()
    assert "private" not in str(exc.value)


def test_missing_response_data(access, data):
    data["item"][0]["fields"][0]["value"] = {"name": {"raw": " "}}
    with pytest.raises(Unavailable):
        m.LocalGitHubReader(access, source(access, data)).read()


def test_no_cross_project_composition(access):
    with pytest.raises(Conflict):
        m.observe_installed(Mock(repository_id=1), access)


def test_comment_metadata_does_not_change_observation(access, data):
    def observe():
        return m.LocalGitHubReader(access, source(access, data), lambda: 0).read()

    initial = observe()
    data["target"].update(comments=3, updated_at="2026-12-20T12:00:00Z")
    assert observe() == initial
    data["target"]["body"] = data["target"]["body"].replace("check", "Check")
    assert observe().target.acceptance_digest != initial.target.acceptance_digest
