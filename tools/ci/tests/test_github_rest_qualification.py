import json
import subprocess
from copy import deepcopy
from dataclasses import replace
from hashlib import sha256
from io import BytesIO
from zipfile import ZipFile

import pytest
from github_rest_qualification import (
    MAX_READ,
    TOKEN_ENV,
    AdvisorySnapshot,
    main,
    rehearse_advisory,
)
from github_transport import GitHubTransportError, ProcessOutput

REPOSITORY = "fixture-owner/rest-qualification"
REPOSITORY_ID = 137
ORIGINAL = "An existing private advisory body."
archive = BytesIO()
with ZipFile(archive, "w") as zipped:
    zipped.writestr("record.txt", "fixture archive bytes")
ARTIFACT = archive.getvalue()


def digest(data):
    return sha256(data).hexdigest()


@pytest.fixture
def setup(tmp_path, monkeypatch):
    gh = tmp_path / "gh"
    gh.write_bytes(b"selected executable")
    gh.chmod(0o700)
    path = tmp_path / "approved.json"
    scope = {
        "schema": "aitm.github-rest-fixtures/v1",
        "repository": REPOSITORY,
        "repository_id": REPOSITORY_ID,
        "gh_sha256": digest(gh.read_bytes()),
        "workflow_id": 13,
        "run_id": 11,
        "attempt": 1,
        "head_sha": "a" * 40,
        "job_ids": [16, 17],
        "artifact_id": 18,
        "archive_sha256": digest(ARTIFACT),
        "issue_number": 19,
        "issue_id": 90,
        "issue_body_sha256": digest(ORIGINAL.encode()),
        "missing_issue_number": 20,
    }
    monkeypatch.setenv(TOKEN_ENV, "fixture-only-token")

    def no_process(*_args, **_kwargs):
        pytest.fail("credentialless replay attempted to start a real process")

    monkeypatch.setattr(subprocess, "Popen", no_process)

    def args():
        raw = json.dumps(scope).encode()
        path.write_bytes(raw)
        return ["--scope", str(path), "--scope-sha256", digest(raw), "--gh", str(gh)]

    return scope, args


class Provider:
    def __init__(self):
        self.calls = []
        self.response = None

    def __call__(self, argv, *, body, credentials, timeout, limit):
        assert body is None and timeout > 0
        if argv[1:] == ("--version",):
            assert "GH_TOKEN" not in credentials
            return ProcessOutput(0, b"gh version 2.97.0\n")
        assert credentials["GH_TOKEN"] == "fixture-only-token"
        assert argv[1:-1] == (
            "api",
            "--hostname",
            "github.com",
            "--include",
            "--method",
            "GET",
            "--",
        )
        route = argv[-1]
        assert route == f"repos/{REPOSITORY}" or route.startswith(
            f"repos/{REPOSITORY}/"
        )
        path = route.removeprefix(f"repos/{REPOSITORY}").lstrip("/")
        self.calls.append(path)
        if path == "actions/artifacts/18/zip":
            assert limit == MAX_READ
        result, status, headers = self.document(path)
        if self.response is not None:
            result, status, headers = self.response(path, result, status, headers)
        raw = result if isinstance(result, bytes) else json.dumps(result).encode()
        return ProcessOutput(
            int(status >= 400),
            f"HTTP/2 {status}\r\n{headers}\r\n".encode() + raw,
        )

    def document(self, path):
        repository = {"id": REPOSITORY_ID, "full_name": REPOSITORY}
        run = {"head_sha": "a" * 40, "id": 11}
        if not path:
            return {**repository, "private": True}, 200, ""
        if path == "actions/runs/11/attempts/1":
            return (
                {
                    **run,
                    "workflow_id": 13,
                    "run_attempt": 1,
                    "repository": repository,
                    "head_repository": repository,
                },
                200,
                "",
            )
        if path.startswith("actions/runs/11/attempts/1/jobs?"):
            if "page=2" in path:
                job_id = 17
                link = ""
            else:
                job_id = 16
                link = (
                    f"Link: <https://api.github.com/repositories/{REPOSITORY_ID}/"
                    f'{path}&page=2>; rel="next"\r\n'
                )
            job = {
                "id": job_id,
                "head_sha": run["head_sha"],
                "run_id": 11,
                "run_attempt": 1,
            }
            return {"total_count": 2, "jobs": [job]}, 200, link
        if path == "actions/runs/11/artifacts?per_page=100":
            artifact = {
                "id": 18,
                "expired": False,
                "size_in_bytes": len(ARTIFACT),
                "digest": "sha256:" + digest(ARTIFACT),
                "workflow_run": {
                    **run,
                    "repository_id": REPOSITORY_ID,
                    "head_repository_id": REPOSITORY_ID,
                },
            }
            return {"total_count": 1, "artifacts": [artifact]}, 200, ""
        if path == "actions/artifacts/18/zip":
            return ARTIFACT, 200, ""
        if path == "issues/19":
            return (
                {
                    "id": 90,
                    "number": 19,
                    "state": "open",
                    "repository_url": f"https://api.github.com/repos/{REPOSITORY}",
                    "body": ORIGINAL,
                },
                200,
                "",
            )
        if path == "issues/20":
            return {"message": "private absent resource evidence"}, 404, ""
        raise AssertionError(path)


def test_exact_read_qualification_never_claims_live_write(setup, capsys):
    _, args = setup
    provider = Provider()
    assert main(args(), runner=provider) == 2
    output = capsys.readouterr().out
    report = json.loads(output)
    assert report["status"] == "unqualified"
    assert report["read_status"] == "passed"
    assert report["advisory_write"] == "pending-approval"
    assert report["permission_denial"] == "unqualified"
    assert report["cleanup"] == "not-needed"
    assert report["checks"] == [
        "repository",
        "attempt",
        "pagination",
        "archive",
        "advisory",
        "missing",
    ]
    assert report["runtime"]["gh"] == "2.97.0"
    assert report["scope_sha256"] in args()
    assert ORIGINAL not in output and "fixture-only-token" not in output
    assert "fixture archive bytes" not in output and "private absent" not in output
    assert provider.calls[-2:] == ["issues/19", "issues/20"]
    assert len(provider.calls) == 8


@pytest.mark.parametrize(
    "fault", ["production-name", "production-id", "digest", "token", "substituted-cli"]
)
def test_unapproved_scope_does_not_start_selected_cli(
    setup, monkeypatch, capsys, fault
):
    scope, args = setup
    if fault == "production-name":
        scope["repository"] = "kburson/AITM"
    if fault == "production-id":
        scope["repository_id"] = 1450406435
    if fault == "substituted-cli":
        scope["gh_sha256"] = "f" * 64
    command = args()
    if fault == "digest":
        command[3] = "f" * 64
    if fault == "token":
        monkeypatch.delenv(TOKEN_ENV)
        monkeypatch.setenv("GH_TOKEN", "ambient-token")

    def forbidden(*_args, **_kwargs):
        pytest.fail("local preflight started a provider process")

    assert main(command, runner=forbidden) == 2
    assert json.loads(capsys.readouterr().out)["read_status"] == "blocked"


@pytest.mark.parametrize(
    "fault", ["wrong-id", "public", "truncated", "archive", "issue", "denied"]
)
def test_provider_evidence_refuses_without_exposing_payload(setup, capsys, fault):
    _, args = setup
    provider = Provider()

    def substitute(path, body, status, headers):
        if fault == "wrong-id" and not path:
            body["id"] += 1
        if fault == "public" and not path:
            body["private"] = False
        if fault == "truncated" and "/jobs?" in path:
            headers = ""
        if fault == "archive" and path.endswith("/zip"):
            body = b"private substituted bytes"
        if fault == "issue" and path == "issues/19":
            body["pull_request"] = {}
        if fault == "denied" and path == "issues/20":
            status = 403
        return body, status, headers

    provider.response = substitute
    assert main(args(), runner=provider) == 2
    output = capsys.readouterr().out
    report = json.loads(output)
    assert report["read_status"] == "refused"
    assert report["cleanup"] == "not-needed"
    assert "private" not in output
    if fault in {"wrong-id", "public"}:
        assert provider.calls == [""]
    if fault == "denied":
        assert report["reason"] == "authorization"


class Advisory:
    def __init__(self, initial, fault=None):
        self.value = deepcopy(initial)
        self.fault = fault
        self.changes = []

    def read(self):
        if self.fault == "initially-stale" or (
            len(self.changes) == 1 and self.fault == "competing-edit"
        ):
            self.value = replace(self.value, body="another writer", revision="other")
        return self.value

    def replace_body(self, expected, body):
        if self.value != expected:
            raise GitHubTransportError("stale", "private provider evidence")
        if self.fault == "denied":
            raise GitHubTransportError("authorization", "private provider evidence")
        if self.fault == "restore-race" and self.changes:
            self.value = replace(self.value, body="another writer", revision="other")
            raise GitHubTransportError("stale", "private provider evidence")
        self.changes.append(body)
        self.value = replace(self.value, body=body, revision=str(len(self.changes)))
        if self.fault == "lost-ack":
            raise GitHubTransportError("timeout", "private provider evidence")
        return self.value


@pytest.mark.parametrize(
    ("fault", "writes", "cleanup", "verdict"),
    [
        (None, 2, "verified", "passed"),
        ("denied", 0, "not-needed", "refused"),
        ("initially-stale", 0, "not-needed", "refused"),
        ("competing-edit", 1, "unverified", "refused"),
        ("restore-race", 1, "unverified", "refused"),
        ("lost-ack", 1, "unverified", "refused"),
    ],
)
def test_conditional_advisory_rehearsal_never_overwrites_a_competing_edit(
    fault, writes, cleanup, verdict
):
    initial = AdvisorySnapshot(ORIGINAL, "original", "other-issue-fields")
    store = Advisory(initial, fault)
    receipt = rehearse_advisory(store, initial, "a" * 32)
    assert receipt["status"] == verdict and receipt["cleanup"] == cleanup
    assert receipt["mode"] == "fixture"
    assert len(store.changes) == writes
    assert store.value.preserved == initial.preserved
    assert "private" not in str(receipt) and ORIGINAL not in str(receipt)
    if cleanup == "verified":
        assert store.value.body == initial.body
    if fault in {"initially-stale", "competing-edit", "restore-race"}:
        assert store.value.body == "another writer"


class ExclusiveProvider(Provider):
    def __init__(self, fault=None):
        super().__init__()
        self.archived = False
        self.body = ORIGINAL
        self.mutations = []
        self.fault = fault
        self.updated_at = "2026-12-03T12:00:00Z"

    def __call__(self, argv, *, body, credentials, timeout, limit):
        if body is None:
            return super().__call__(
                argv, body=body, credentials=credentials, timeout=timeout, limit=limit
            )
        assert credentials["GH_TOKEN"] == "fixture-only-token"
        assert argv[5:-1] == ("--method", "PATCH", "--input", "-", "--")
        route = argv[-1].removeprefix(f"repos/{REPOSITORY}").lstrip("/")
        data = json.loads(body)
        self.mutations.append((route, data))
        if not route:
            assert data.keys() == {"archived"}
            self.archived = data["archived"]
        else:
            assert route == "issues/19" and data.keys() == {"body"}
            if self.archived:
                if self.fault == "denial-touch":
                    self.updated_at = "2026-12-03T12:00:01Z"
                status = 404 if self.fault == "wrong-denial" else 403
                return ProcessOutput(1, f"HTTP/2 {status}\r\n\r\n{{}}".encode())
            self.body = data["body"]
            if self.fault == "competing-edit":
                self.body = "different writer"
            if self.fault == "lost-ack":
                raise GitHubTransportError("timeout", "provider detail")
        return ProcessOutput(0, b"HTTP/2 200\r\n\r\n{}")

    def document(self, path):
        if path == "collaborators?per_page=2":
            rows = [{"login": "fixture-owner", "permissions": {"admin": True}}]
            if self.fault == "collaborator":
                rows.append({"login": "different-writer"})
            return rows, 200, ""
        if path == "hooks?per_page=1":
            return [], 200, ""
        result, status, headers = super().document(path)
        if not path:
            result.update(
                archived=self.archived,
                owner={"login": "fixture-owner"},
                permissions={"admin": True},
            )
        if path == "issues/19":
            result.update(
                body=self.body,
                title="Synthetic advisory",
                labels=[],
                assignees=[],
                milestone=None,
                locked=self.archived,
                updated_at=self.updated_at,
            )
        return result, status, headers


@pytest.mark.parametrize(
    ("fault", "status", "cleanup", "writes"),
    [
        (None, "qualified", "verified", 5),
        ("collaborator", "unqualified", "not-needed", 0),
        ("competing-edit", "unqualified", "unverified", 1),
        ("lost-ack", "unqualified", "unverified", 1),
        ("wrong-denial", "unqualified", "verified", 5),
        ("denial-touch", "unqualified", "unverified", 5),
    ],
)
def test_live_advisory_enforces_exclusive_custody_and_restores_exact_bytes(
    setup, capsys, fault, status, cleanup, writes
):
    scope, args = setup
    scope.update(schema="aitm.github-rest-fixtures/v2", exclusive_fixture=True)
    provider = ExclusiveProvider(fault)
    result = main([*args(), "--apply"], runner=provider)
    report = json.loads(capsys.readouterr().out)
    assert result == (0 if status == "qualified" else 2)
    assert (report["status"], report["cleanup"]) == (status, cleanup)
    assert len(provider.mutations) == writes
    assert provider.archived is False
    if status == "qualified":
        assert provider.mutations[1:] == [
            ("issues/19", {"body": ORIGINAL}),
            ("", {"archived": True}),
            ("issues/19", {"body": ORIGINAL}),
            ("", {"archived": False}),
        ]
        assert report["advisory_write"] == "passed"
        assert report["permission_denial"] == "repository-policy-403"
        assert provider.body == ORIGINAL
    if fault == "competing-edit":
        assert provider.body == "different writer"
    if fault == "wrong-denial":
        assert provider.body == ORIGINAL
        assert report["advisory_write"] == "passed"
        assert report["permission_denial"] == "unqualified"
    assert ORIGINAL not in str(report) and "provider detail" not in str(report)


def test_read_only_manifest_refuses_apply_before_launch(setup, capsys):
    _, args = setup
    provider = ExclusiveProvider()
    assert main([*args(), "--apply"], runner=provider) == 2
    assert provider.calls == provider.mutations == []
    assert json.loads(capsys.readouterr().out)["read_status"] == "blocked"
