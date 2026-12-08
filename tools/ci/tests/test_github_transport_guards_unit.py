"""Exercise GitHub transport refusal behavior without a network or executable."""

from types import SimpleNamespace

import pytest

from tools.ci import github_transport as github


def _unused(*args, **kwargs):
    pytest.fail("attempted GitHub launch before checking local constraints")


@pytest.mark.parametrize(
    ("updates", "message"),
    [
        ({"executable": "gh"}, "absolute"),
        ({"repository": "example/.."}, "repository"),
        ({"repository_id": True}, "repository ID"),
        ({"token": "fixture token"}, "explicitly supplied"),
        ({"timeout": float("inf")}, "limits"),
    ],
)
def test_github_transport_requires_exact_configuration(updates, message):
    arguments = {
        "executable": "/fixture/gh",
        "repository": "example/aitm",
        "token": "fixture",
    }
    with pytest.raises(ValueError, match=message):
        github.GhTransport(**(arguments | updates), runner=_unused)


def test_github_cli_reports_missing_executable_before_credential_lookup(monkeypatch):
    monkeypatch.setattr(github, "shutil", SimpleNamespace(which=lambda name: None))
    monkeypatch.setattr(github, "run_bounded", _unused)
    with pytest.raises(github.GitHubTransportError) as error:
        github.GhTransport.from_cli("example/aitm", runner=_unused)
    assert error.value.kind == "command"


@pytest.mark.parametrize(
    ("reported", "kind"),
    [
        (github.ProcessOutput(1, b"private detail"), "authentication"),
        (github.ProcessOutput(0, b"\xff"), "authentication"),
        (github.ProcessOutput(0, b"contains whitespace\n"), "configuration"),
    ],
)
def test_invalid_keychain_result_never_starts_provider_command(
    monkeypatch, reported, kind
):
    monkeypatch.delenv("GH_TOKEN", raising=False)
    monkeypatch.delenv("GITHUB_TOKEN", raising=False)
    monkeypatch.setattr(
        github, "shutil", SimpleNamespace(which=lambda name: "/fixture/gh")
    )

    def auth(argv, *, body, credentials, timeout, limit):
        assert argv == ("/fixture/gh", "auth", "token", "--hostname", "github.com")
        assert body is None and credentials["GH_PROMPT_DISABLED"] == "1"
        assert 0 < limit <= 4096
        return reported

    monkeypatch.setattr(github, "run_bounded", auth)
    with pytest.raises(github.GitHubTransportError) as error:
        github.GhTransport.from_cli("example/aitm", runner=_unused)
    assert error.value.kind == kind
    assert "private detail" not in str(error.value)


def test_github_does_not_run_for_unparseable_endpoint_or_nonpositive_body_budget():
    transport = github.GhTransport(
        "/fixture/gh", "example/aitm", "fixture", runner=_unused
    )
    with pytest.raises(github.GitHubTransportError, match="invalid endpoint"):
        transport.rest("https://[missing-bracket")
    with pytest.raises(ValueError, match="invalid GitHub body limit"):
        transport.rest("issues", max_body=0)


@pytest.mark.parametrize(
    "arguments",
    [
        {"endpoint": "issues", "repository_id": 5},
        {"endpoint": "issues?page=1&page=2"},
        {"endpoint": "issues?page=-2"},
    ],
)
def test_github_pagination_refuses_noncanonical_initial_scope(arguments):
    transport = github.GhTransport(
        "/fixture/gh", "example/aitm", "fixture", repository_id=91, runner=_unused
    )
    with pytest.raises(github.GitHubTransportError) as error:
        transport.rest_pages(**arguments)
    assert error.value.kind == "pagination"


@pytest.mark.parametrize(
    "link",
    [
        "unexpected",
        "<https://api.github.com/repos/example/aitm/issues?page=2>; malformed",
        '<https://api.github.com/repos/example/aitm/issues?page=2>; rel="next", <https://api.github.com/repos/example/aitm/issues?page=2>; rel="next"',
        '<https://[malformed?page=2>; rel="next"',
    ],
)
def test_invalid_pagination_metadata_cannot_start_second_request(link):
    commands = []

    def provider(argv, **kwargs):
        commands.append(argv)
        return github.ProcessOutput(
            0, f"HTTP/1.1 200 OK\r\nLink: {link}\r\n\r\n[]".encode()
        )

    transport = github.GhTransport(
        "/fixture/gh", "example/aitm", "fixture", runner=provider
    )
    with pytest.raises(github.GitHubTransportError) as error:
        transport.rest_pages("issues")
    assert error.value.kind == "pagination"
    assert [argv[-1] for argv in commands] == ["repos/example/aitm/issues"]


@pytest.mark.parametrize(
    ("stdout", "status", "kind"),
    [
        (b"HTTP/1.1 200 OK\nMalformed header\n\n{}", 0, "invalid-response"),
        (b"HTTP/1.1 200 OK\n\nprivate detail", 1, "command"),
    ],
)
def test_github_rest_refuses_malformed_headers_or_failed_provider_command(
    stdout, status, kind
):
    result = github.ProcessOutput(status, stdout)
    transport = github.GhTransport(
        "/fixture/gh", "example/aitm", "fixture", runner=lambda argv, **kwargs: result
    )
    with pytest.raises(github.GitHubTransportError) as error:
        transport.rest("issues")
    assert error.value.kind == kind
    assert "private detail" not in str(error.value)
