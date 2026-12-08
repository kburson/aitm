import json
from pathlib import Path
from unittest.mock import Mock

import planning_relay
import pytest
from github_transport import GhTransport, GitHubTransportError
from test_github_transport import Runner, response

REPO = "kburson/aitm"
REPO_ID = 1450406435
PLANNING = "refs/heads/planning"
EVENT = "aitm-planning-dependencies-changed"
ENV = {
    "GITHUB_ACTIONS": "true",
    "GITHUB_EVENT_NAME": "push",
    "GITHUB_REPOSITORY": REPO,
    "GITHUB_REPOSITORY_ID": str(REPO_ID),
    "GITHUB_REF": PLANNING,
    "GITHUB_SERVER_URL": "https://github.com",
    "GH_TOKEN": "fixture-token",
    "GITHUB_TOKEN": "ambient-credential",
}
TARGET = response(json.dumps({"id": REPO_ID, "full_name": REPO}).encode())


def test_relay_sends_only_the_existing_event_after_exact_identity(monkeypatch, capsys):
    monkeypatch.setattr(planning_relay.shutil, "which", lambda name: "/fixture/gh")
    runner = Runner(TARGET, response(b"", status=204))
    assert planning_relay.main(ENV, runner=runner) == 0
    assert capsys.readouterr().out == "Planning relay dispatch accepted.\n"
    [identity, dispatch] = runner.calls
    assert identity[0] == (
        "/fixture/gh",
        "api",
        "--hostname",
        "github.com",
        "--include",
        "--method",
        "GET",
        "--",
        "repos/kburson/aitm",
    )
    assert identity[1] is None
    assert dispatch[0] == (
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
        "repos/kburson/aitm/dispatches",
    )
    assert json.loads(dispatch[1]) == {"event_type": EVENT}
    assert (
        identity[2]
        == dispatch[2]
        == {
            "GH_HOST": "github.com",
            "GH_PROMPT_DISABLED": "1",
            "GH_TOKEN": "fixture-token",
        }
    )
    assert 0 < dispatch[3] <= identity[3] <= 30
    assert 0 < dispatch[4] < identity[4] == 65536


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("GITHUB_ACTIONS", "false"),
        ("GITHUB_EVENT_NAME", "pull_request"),
        ("GITHUB_REPOSITORY", "fork/aitm"),
        ("GITHUB_REPOSITORY_ID", "1234"),
        ("GITHUB_REF", "refs/heads/trunk"),
        ("GITHUB_SERVER_URL", "https://github.example.invalid"),
        ("GH_TOKEN", ""),
    ],
)
def test_relay_rejects_wrong_context_or_missing_explicit_token(
    monkeypatch, capsys, field, value
):
    selected = Mock(
        side_effect=AssertionError("CLI selected before validating the push")
    )
    monkeypatch.setattr(planning_relay.shutil, "which", selected)
    runner = Runner()
    assert planning_relay.main(ENV | {field: value}, runner=runner) == 2
    assert not runner.calls
    selected.assert_not_called()
    assert "fixture-token" not in capsys.readouterr().err


def test_relay_transport_refuses_an_unpinned_target_before_any_request():
    for repository, repo_id, ref in (
        ("other/aitm", REPO_ID, PLANNING),
        (REPO, None, PLANNING),
        (REPO, REPO_ID, "refs/heads/trunk"),
    ):
        runner = Runner()
        github = GhTransport(
            "/fixture/gh",
            repository,
            "fixture-token",
            repository_id=repo_id,
            runner=runner,
        )
        with pytest.raises(GitHubTransportError, match="invalid planning relay target"):
            github.dispatch_planning_relay(ref)
        assert not runner.calls


@pytest.mark.parametrize("bad", ({"id": float(REPO_ID)}, {"full_name": "other/aitm"}))
def test_relay_refuses_wrong_repository_metadata_before_mutating(bad):
    metadata = {"id": REPO_ID, "full_name": REPO} | bad
    runner = Runner(response(json.dumps(metadata).encode()))
    client = GhTransport(
        "/fixture/gh", REPO, "fixture-token", repository_id=REPO_ID, runner=runner
    )
    with pytest.raises(GitHubTransportError, match="repository identity"):
        client.dispatch_planning_relay(PLANNING)
    assert len(runner.calls) == 1


@pytest.mark.parametrize(
    ("reply", "kind"),
    [
        (response(b"{}", status=200), "invalid-response"),
        (response(b"unexpected body", status=204), "invalid-response"),
        (response(b'"private reply"', status=422, returncode=1), "provider"),
    ],
)
def test_relay_requires_empty_204_and_never_retries(reply, kind):
    runner = Runner(TARGET, reply)
    client = GhTransport(
        "/fixture/gh", REPO, "fixture-token", repository_id=REPO_ID, runner=runner
    )
    with pytest.raises(GitHubTransportError) as caught:
        client.dispatch_planning_relay(PLANNING)
    assert caught.value.kind == kind
    assert len(runner.calls) == 2
    assert "private reply" not in str(caught.value)


def test_relay_workflow_uses_only_reviewed_checkout_and_step_token():
    project = Path(__file__).resolve().parents[3]
    template = (project / "tools/board_sync/planning-relay.yml").read_text()
    assert template.count("__LANDED_RELAY_COMMIT__") == 1
    checkout, invoke = template.split("      - name: Dispatch to the default branch\n")
    assert "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1" in checkout
    assert "ref: __LANDED_RELAY_COMMIT__" in checkout
    assert "persist-credentials: false" in checkout
    assert "path: trusted-relay" in checkout
    assert "github.repository_id == '1450406435'" in checkout
    assert "github.ref == 'refs/heads/planning'" in checkout
    assert "contents: write" in checkout
    assert "GH_TOKEN:" not in checkout
    assert "GH_TOKEN: ${{ github.token }}" in invoke
    assert "python3 trusted-relay/tools/ci/planning_relay.py" in invoke
    assert "gh api" not in template
