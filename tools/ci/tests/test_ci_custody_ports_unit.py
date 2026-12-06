"""Verify custody failures and commands with an injected Actions transport."""

import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from tools.ci import ci_artifact_custody as custody

ATTEMPT = custody.Attempt(10, 2)
DIGEST = "1" * 64
OID = "a" * 40
KEY = f"pr-16-full-v2-{OID}-{DIGEST}-{DIGEST}"


@pytest.fixture
def provider():
    transport = Mock(spec=custody.ActionsTransport)
    return custody.ActionsReads(transport, 12), transport


def test_boolean_id_is_refused_for_attempt_and_repository():
    with pytest.raises(custody.CustodyError, match="run or attempt"):
        custody.Attempt(True, 2)
    with pytest.raises(custody.CustodyError, match="repository ID"):
        custody.ActionsReads(Mock(), True)


@pytest.mark.parametrize(
    ("document", "message"),
    [(b"null", "invalid Actions document"), (b"{", "document unavailable")],
)
def test_rejects_unusable_actions_documents(provider, document, message):
    reads, transport = provider
    transport.rest.return_value = document
    with pytest.raises(custody.CustodyError, match=message):
        reads.attempt(ATTEMPT)
    transport.rest.assert_called_once_with(ATTEMPT.route)


def test_invalid_artifact_pins_do_not_read_provider(provider):
    reads, transport = provider
    with pytest.raises(custody.CustodyError, match="invalid artifact receipt"):
        reads.authorize(ATTEMPT, "base", 15, "not-a-digest")
    transport.rest.assert_not_called()


def test_archive_refusal_does_not_return_partial_body(provider):
    reads, transport = provider
    transport.rest.side_effect = [
        json.dumps(
            {
                "id": 15,
                "name": "aitm-ci-base-a2",
                "digest": f"sha256:{DIGEST}",
                "expired": False,
                "size_in_bytes": 10,
                "workflow_run": {
                    "id": 10,
                    "repository_id": 12,
                    "head_repository_id": 12,
                },
            }
        ),
        RuntimeError("provider unavailable"),
    ]
    with pytest.raises(custody.CustodyError, match="archive unavailable"):
        reads.archive(ATTEMPT, "base", 15, DIGEST)
    assert transport.rest.call_args.args == ("actions/artifacts/15/zip",)
    assert transport.rest.call_args.kwargs == {"max_body": 10}


@pytest.mark.parametrize("pages", [(), [{"total_count": 2, "jobs": []}]])
def test_rejects_truncated_jobs_pagination(provider, pages):
    reads, transport = provider
    transport.rest_pages.return_value = pages
    with pytest.raises(custody.CustodyError, match="job pages|provider jobs"):
        reads.jobs(ATTEMPT)
    transport.rest_pages.assert_called_once_with(
        f"{ATTEMPT.route}/jobs?per_page=100", repository_id=12
    )


@pytest.mark.parametrize(
    ("key", "payload", "message"),
    [
        ("wrong-key", {}, "invalid full-suite stamp key"),
        (KEY, {"artifacts": {}}, "invalid full-suite stamp inventory"),
        (KEY, {"artifacts": [None]}, "invalid full-suite stamp artifact"),
    ],
)
def test_rejects_invalid_stamp_lookup_response(provider, key, payload, message):
    reads, transport = provider
    transport.rest.return_value = json.dumps(payload)
    with pytest.raises(custody.CustodyError, match=message):
        reads.stamp_candidates(key)
    if key == KEY:
        transport.rest.assert_called_once_with(
            f"actions/artifacts?name={KEY}&per_page=20"
        )
    else:
        transport.rest.assert_not_called()


def test_deduplicates_stamp_candidates_without_accepting_expired_or_fork_runs(provider):
    reads, transport = provider

    def artifact(run, *, expired=False, repository=12):
        return {
            "name": KEY,
            "expired": expired,
            "workflow_run": {
                "id": run,
                "repository_id": 12,
                "head_repository_id": repository,
            },
        }

    transport.rest.return_value = json.dumps(
        {
            "artifacts": [
                artifact(20),
                artifact(21, repository=8),
                artifact(20),
                artifact(22, expired=True),
                artifact(23),
            ]
        }
    )
    assert reads.stamp_candidates(KEY) == (20, 23)


def test_rejects_invalid_prior_revision_and_blob(provider):
    reads, transport = provider
    with pytest.raises(custody.CustodyError, match="invalid prior workflow revision"):
        reads.workflow_blob("previous")
    transport.rest.assert_not_called()
    transport.rest.return_value = json.dumps({"sha": "moving-ref"})
    with pytest.raises(custody.CustodyError, match="invalid prior workflow blob"):
        reads.workflow_blob(OID)
    transport.rest.assert_called_once_with(
        f"contents/.github/workflows/ci.yml?ref={OID}"
    )


@pytest.mark.parametrize(
    ("jobs", "message"),
    [
        ([{"name": "python"}, {"name": "python"}], "ambiguous Python lane"),
        ([{"name": "python", "started_at": "2026-01-01"}], "invalid provider timing"),
    ],
)
def test_custody_timing_refuses_unverifiable_python_job(provider, jobs, message):
    reads, transport = provider
    transport.rest.return_value = json.dumps({"id": 10, "run_attempt": 2})
    transport.rest_pages.return_value = [
        {
            "total_count": len(jobs),
            "jobs": [job | {"run_id": 10, "run_attempt": 2} for job in jobs],
        }
    ]
    with pytest.raises(custody.CustodyError, match=message):
        custody.provider_timing(reads, ATTEMPT)


def test_stamp_rejects_mismatched_pull_and_fails_closed_on_candidate_error(provider):
    reads, transport = provider
    options = {
        "key": KEY,
        "current_run": 24,
        "pull": 16,
        "base": OID,
        "target": "trunk",
        "branch": "story",
        "workflow": OID,
    }
    with pytest.raises(
        custody.CustodyError, match="invalid full-suite stamp coordinates"
    ):
        custody.restored_stamp(reads, **(options | {"pull": 17}))
    transport.rest.assert_not_called()
    transport.rest.side_effect = RuntimeError("provider unavailable")
    assert custody.restored_stamp(reads, **options) is None


@pytest.fixture
def cli_dependencies(monkeypatch):
    for name, value in {
        "GITHUB_REPOSITORY_ID": "12",
        "GITHUB_REPOSITORY": "repo/project",
        "GH_TOKEN": "fake-token",
        "GITHUB_RUN_ID": "10",
        "GITHUB_RUN_ATTEMPT": "2",
    }.items():
        monkeypatch.setenv(name, value)
    transport = Mock()
    pinned = Mock(return_value=SimpleNamespace(GhTransport=transport))
    reads = Mock(spec=custody.ActionsReads)
    reads_constructor = Mock(return_value=reads)
    monkeypatch.setattr(custody, "pinned_transport", pinned)
    monkeypatch.setattr(custody, "ActionsReads", reads_constructor)
    return pinned, transport, reads_constructor, reads


def test_authorize_cli_routes_repository_attempt_and_artifact(cli_dependencies, capsys):
    pinned, transport, construct, reads = cli_dependencies
    reads.authorize.return_value = custody.Artifact(15, DIGEST, 20)

    assert (
        custody.main(["--transport-sha256", DIGEST, "authorize", "base", "15", DIGEST])
        == 0
    )

    assert pinned.call_args.args[0].name == "github_transport.py"
    assert pinned.call_args.args[1] == DIGEST
    transport.assert_called_once_with(
        "/usr/bin/gh", "repo/project", "fake-token", repository_id=12
    )
    construct.assert_called_once_with(transport.return_value, 12)
    reads.authorize.assert_called_once_with(ATTEMPT, "base", 15, DIGEST)
    assert json.loads(capsys.readouterr().out) == {
        "id": 15,
        "digest": DIGEST,
        "size": 20,
    }


@pytest.mark.parametrize("restored", [None, custody.Attempt(8, 1)])
def test_restore_cli_distinguishes_stamp_hits_from_absence(
    cli_dependencies, monkeypatch, capsys, restored
):
    _, _, _, reads = cli_dependencies
    restore = Mock(return_value=restored)
    monkeypatch.setattr(custody, "restored_stamp", restore)

    assert (
        custody.main(
            [
                "--transport-sha256",
                DIGEST,
                "restore-stamp",
                KEY,
                "16",
                OID,
                "trunk",
                "story",
                OID,
            ]
        )
        == 0
    )

    restore.assert_called_once_with(
        reads,
        key=KEY,
        current_run=10,
        pull=16,
        base=OID,
        target="trunk",
        branch="story",
        workflow=OID,
    )
    expected = (
        {"hit": False} if restored is None else {"hit": True, "run": 8, "attempt": 1}
    )
    assert json.loads(capsys.readouterr().out) == expected


@pytest.mark.parametrize("valid", [True, False])
def test_timing_cli_keeps_provider_failure_out_of_stdout(
    cli_dependencies, monkeypatch, capsys, valid
):
    _, _, _, reads = cli_dependencies
    report = {"hosted_seconds": 33, "queue": None}
    timing = Mock(
        return_value=report,
        side_effect=None if valid else custody.CustodyError("fake provider response"),
    )
    monkeypatch.setattr(custody, "provider_timing", timing)

    assert custody.main(["--transport-sha256", DIGEST, "timing"]) == (0 if valid else 1)

    timing.assert_called_once_with(reads, ATTEMPT)
    output = capsys.readouterr()
    if valid:
        assert json.loads(output.out) == report
        assert output.err == ""
    else:
        assert output.out == ""
        assert output.err == "GitHub Actions custody could not be verified.\n"


def test_prior_run_rejects_an_invalid_id_before_provider_read(provider):
    reads, transport = provider
    with pytest.raises(custody.CustodyError, match="invalid Actions run"):
        reads.prior_run(False)
    transport.rest.assert_not_called()
