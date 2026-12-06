"""Verify native validation failure semantics with fake planning and provider data."""

import hashlib
import json
from io import BytesIO
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock
from zipfile import ZipFile

import pytest
from test_native_validation import REQUEST, RUN, TESTED

from tools.ci import native_validation as native

ATTEMPT = native.Attempt(RUN, 1)
SELECTOR = "darwin-filesystem"


@pytest.mark.parametrize(
    ("overrides", "message"),
    [
        ({"registered_at": "2026-12-04T05:45:50+01:00"}, "must use UTC"),
        ({"owner": ""}, "invalid deferred request"),
        ({"checks": [SELECTOR, SELECTOR]}, "invalid deferred request"),
    ],
)
def test_deferral_requires_valid_exact_utc_request(overrides, message):
    with pytest.raises(ValueError, match=message):
        native.valid_request(REQUEST | overrides)


def test_deferral_rejects_an_incomplete_request():
    incomplete = REQUEST.copy()
    del incomplete["checks"]
    with pytest.raises(ValueError, match="incomplete deferred request"):
        native.valid_request(incomplete)


@pytest.mark.parametrize("details", ["declaration", "unknown-root"])
def test_pytest_xml_rejects_invalid_document_scope(details):
    report = (
        b"<!DOCTYPE testsuite><testsuite/>"
        if details == "declaration"
        else b"<artifact/>"
    )
    with pytest.raises(
        ValueError, match="unsupported XML declaration|unexpected native test report"
    ):
        native.pytest_result(report)


def test_windows_report_rejects_a_different_tested_revision():
    body = native.canonical(
        {
            "schema": "aitm.windows-git-processes/v1",
            "source": {"commit": "1" * 40},
            "status": "calibrated",
        }
    )
    assert native.windows_observer_result(body, TESTED) is None


@pytest.mark.parametrize("entries", [[], [{"total_count": 2, "workflow_runs": []}]])
def test_recent_attempts_never_accept_truncated_provider_history(entries):
    transport = Mock()
    transport.rest_pages.return_value = entries
    with pytest.raises(ValueError, match="run history is incomplete"):
        native.Sweep(transport).recent(REQUEST["registered_at"])
    assert transport.rest_pages.call_args.kwargs == {
        "repository_id": native.REPOSITORY_ID
    }


@pytest.mark.parametrize("valid", [False, True])
def test_ancestry_refuses_symbolic_refs_and_reuses_exact_prior_comparison(valid):
    transport = Mock()
    transport.rest.return_value = native.canonical(
        {"status": "ahead", "merge_base_commit": {"sha": REQUEST["landed"]}}
    )
    sweep = native.Sweep(transport)
    if valid:
        assert sweep.ancestor(REQUEST["landed"], TESTED)
        assert sweep.ancestor(REQUEST["landed"], TESTED)
        transport.rest.assert_called_once_with(
            f"compare/{REQUEST['landed']}...{TESTED}?per_page=1"
        )
    else:
        with pytest.raises(ValueError, match="complete Git object IDs"):
            sweep.ancestor("trunk", TESTED)
        transport.rest.assert_not_called()


@pytest.mark.parametrize(
    "mutation",
    [
        "missing-row",
        "duplicate-row",
        "expired",
        "missing-member",
        "oversize-member",
        "inconclusive",
    ],
)
def test_native_report_requires_exact_archive_metadata_and_usable_test_member(
    mutation, monkeypatch
):
    member = "irrelevant.xml" if mutation == "missing-member" else "native-macos.xml"
    with BytesIO() as buffer:
        with ZipFile(buffer, "w") as archive:
            archive.writestr(member, b"<testsuite/>")
        body = buffer.getvalue()
    artifact = {
        "id": 9,
        "name": f"native-macos-{TESTED}-a1",
        "expired": mutation == "expired",
        "size_in_bytes": len(body),
        "digest": "sha256:" + hashlib.sha256(body).hexdigest(),
        "workflow_run": {
            "id": RUN,
            "repository_id": native.REPOSITORY_ID,
            "head_repository_id": native.REPOSITORY_ID,
            "head_sha": TESTED,
        },
    }
    transport = Mock()
    rows = {"missing-row": [], "duplicate-row": [artifact, artifact]}.get(
        mutation, [artifact]
    )
    transport.rest_pages.return_value = [{"artifacts": rows}]
    transport.rest.return_value = body
    if mutation == "oversize-member":
        file_info = SimpleNamespace(filename=member, file_size=native.MAX_ARTIFACT + 1)
        archive = Mock()
        archive.__enter__ = Mock(return_value=archive)
        archive.__exit__ = Mock(return_value=None)
        archive.infolist.return_value = [file_info]
        monkeypatch.setattr(native, "ZipFile", Mock(return_value=archive))
    operation = native.Sweep(transport).artifact_report
    refusal = {
        "duplicate-row": "ambiguous native sweep report",
        "expired": "metadata does not match",
        "oversize-member": "invalid native report ZIP member",
    }.get(mutation)
    if refusal:
        with pytest.raises(ValueError, match=refusal):
            operation(ATTEMPT, TESTED, SELECTOR)
    else:
        assert operation(ATTEMPT, TESTED, SELECTOR) is None
    if mutation in {"missing-row", "duplicate-row", "expired"}:
        transport.rest.assert_not_called()
    else:
        transport.rest.assert_called_once_with(
            "actions/artifacts/9/zip", max_body=len(body)
        )


@pytest.mark.parametrize(
    ("state", "conclusion"),
    [
        ("foreign-history", "success"),
        ("job-source", "success"),
        ("timeout", "timed_out"),
    ],
)
def test_inspection_rejects_foreign_sources_and_records_infrastructure(
    state, conclusion
):
    provider = Mock()
    provider.rest.return_value = native.canonical({"object": {"sha": TESTED}})
    sweep = native.Sweep(provider)
    sweep.ancestor = Mock(return_value=state != "foreign-history")
    sweep.reads = Mock()
    sweep.reads.attempt.return_value = {
        "head_sha": TESTED,
        "workflow_id": native.WORKFLOW_ID,
        "path": native.WORKFLOW,
        "head_branch": "trunk",
        "event": "workflow_dispatch",
        "repository": {"id": native.REPOSITORY_ID},
        "head_repository": {"id": native.REPOSITORY_ID},
        "created_at": REQUEST["registered_at"],
        "updated_at": REQUEST["slot"],
        "status": "completed",
        "conclusion": conclusion,
    }
    sweep.reads.jobs.return_value = [{"head_sha": REQUEST["landed"]}]
    if state == "timeout":
        assert sweep.inspect(REQUEST, ATTEMPT)["checks"] == {
            name: {"state": "infrastructure"} for name in REQUEST["checks"]
        }
    else:
        with pytest.raises(
            ValueError, match="outside the current trunk history|jobs disagree"
        ):
            sweep.inspect(REQUEST, ATTEMPT)
    if state == "job-source":
        sweep.reads.jobs.assert_called_once_with(ATTEMPT)
    else:
        sweep.reads.jobs.assert_not_called()


@pytest.mark.parametrize("case", ["duplicate-job", "inconclusive-step"])
def test_job_inspection_rejects_ambiguous_or_unqualified_steps(case):
    job, step, _, _ = native.CHECKS[SELECTOR]
    conclusion = "success" if case == "duplicate-job" else "timed_out"
    info = {
        "name": job,
        "conclusion": conclusion,
        "steps": [{"name": step, "conclusion": conclusion}],
    }
    report = Mock()
    if case == "duplicate-job":
        with pytest.raises(ValueError, match="ambiguous native sweep"):
            native.inspect_jobs([info, info], [SELECTOR], report)
    else:
        assert native.inspect_jobs([info], [SELECTOR], report) == {
            SELECTOR: {"state": "infrastructure"}
        }
    report.assert_not_called()


@pytest.mark.parametrize("kind", ["not-found", "connection"])
def test_workflow_blob_lookup_only_treats_an_authoritative_404_as_absence(kind):
    port = Mock()
    failure_type = native.GitHubTransportError
    port.rest.side_effect = failure_type(
        kind, "fake response", status=404 if kind == "not-found" else None
    )
    sweep = native.Sweep(port)
    if kind == "not-found":
        assert sweep.workflow_matches(native.WORKFLOW, TESTED) is False
    else:
        with pytest.raises(failure_type):
            sweep.workflow_matches(native.WORKFLOW, TESTED)


@pytest.fixture
def cli_ports(monkeypatch):
    ledger = Mock()
    ledger.stories.is_dir.return_value = True
    ledger.requests.return_value = [REQUEST]
    ledger.register.return_value = "request recorded"
    ledger.observe.return_value = "observation recorded"
    ledger.status.return_value = {"hold": []}
    sweep = Mock()
    transport = Mock()
    filesystem = Mock()
    filesystem.read.return_value = native.canonical(REQUEST)
    monkeypatch.setattr(native, "Ledger", Mock(return_value=ledger))
    monkeypatch.setattr(native, "Sweep", Mock(return_value=sweep))
    monkeypatch.setattr(native, "GhTransport", transport)
    monkeypatch.setattr(native, "RECEIPT_FILESYSTEM", filesystem)
    return ledger, sweep, transport, filesystem


@pytest.mark.parametrize(
    "command", ["register", "reconcile", "status", "admit-held", "missing-checkout"]
)
def test_native_cli_preserves_scope_and_does_not_fabricate_observations(
    cli_ports, monkeypatch, capsys, command
):
    ledger, sweep, transport, filesystem = cli_ports
    arguments = ["--planning", "/planning"]
    if command == "register":
        assert native.main(arguments + ["register", "/request.json"]) == 0
        filesystem.read.assert_called_once_with(Path("/request.json"))
        ledger.register.assert_called_once_with(REQUEST)
        assert capsys.readouterr().out == "request recorded\n"
    elif command == "reconcile":
        assert (
            native.main(
                arguments
                + [
                    "reconcile",
                    str(REQUEST["story"]),
                    REQUEST["id"],
                    str(RUN),
                    "1",
                    "--repair",
                    TESTED,
                ]
            )
            == 0
        )
        sweep.inspect.assert_called_once_with(REQUEST, ATTEMPT)
        ledger.observe.assert_called_once_with(
            REQUEST, sweep.inspect.return_value, ancestor=sweep.ancestor, repair=TESTED
        )
    elif command == "status":
        assert native.main(arguments + ["status"]) == 0
        assert json.loads(capsys.readouterr().out) == {"hold": []}
        transport.from_cli.assert_not_called()
    elif command == "admit-held":
        monkeypatch.setattr(native, "refresh", Mock(return_value=[]))
        ledger.status.return_value = {"hold": ["failed native contract"]}
        assert native.main(arguments + ["admit", "ordinary"]) == 1
        assert json.loads(capsys.readouterr().out) == {
            "hold": ["failed native contract"]
        }
        transport.from_cli.assert_called_once_with(native.REPOSITORY)
        native.refresh.assert_called_once_with(ledger, sweep)
    else:
        ledger.stories.is_dir.return_value = False
        assert native.main(arguments + ["status"]) == 2
        assert (
            "planning checkout containing .aitm/stories is required"
            in capsys.readouterr().err
        )
        ledger.status.assert_not_called()
