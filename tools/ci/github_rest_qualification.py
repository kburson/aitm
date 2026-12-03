"""Qualify approved GitHub REST reads and rehearse advisory custody in fixtures."""

import argparse
import json
import os
import platform
import re
from dataclasses import dataclass, fields
from hashlib import file_digest, sha256
from io import BytesIO
from pathlib import Path
from typing import Protocol
from zipfile import is_zipfile

from github_transport import REPOSITORY, GhTransport, GitHubTransportError, run_bounded
from verify_pr import (
    EvidenceGitHub,
    Hold,
    complete_pages,
    decode_json,
    digest,
    positive,
    require,
)

TOKEN_ENV = "AITM_REST_QUALIFICATION_TOKEN"
PRODUCTION_REPO = "kburson/aitm"
PRODUCTION_ID = 1450406435
MAX_SCOPE = 8192
MAX_ARCHIVE = 4 * 1024 * 1024
MAX_READ = MAX_ARCHIVE + 65536
ERROR_KINDS = {
    "authentication",
    "authorization",
    "byte-limit",
    "command",
    "invalid-response",
    "not-found",
    "pagination",
    "provider",
    "rate-limit",
    "stale",
    "timeout",
    "unsupported",
}


def exact_id(value, expected):
    return type(value) is int and value == expected


@dataclass(frozen=True)
class Scope:
    repository: str
    repository_id: int
    gh_sha256: str
    workflow_id: int
    run_id: int
    attempt: int
    head_sha: str
    job_ids: tuple[int, int]
    artifact_id: int
    archive_sha256: str
    issue_number: int
    issue_id: int
    issue_body_sha256: str
    missing_issue_number: int


class QualificationInputs:
    """Read approved scope bytes and identify the selected CLI before execution."""

    @staticmethod
    def scope(path: Path, approved_digest: str) -> Scope:
        with path.open("rb") as stream:
            raw = stream.read(MAX_SCOPE + 1)
        require(
            len(raw) <= MAX_SCOPE and sha256(raw).hexdigest() == approved_digest,
            "scope digest disagrees",
        )
        value = decode_json(raw)
        require(
            isinstance(value, dict)
            and value.keys() == {"schema", *(item.name for item in fields(Scope))}
            and value.pop("schema") == "aitm.github-rest-fixtures/v1",
            "invalid qualification scope",
        )
        jobs = value["job_ids"]
        require(
            isinstance(jobs, list)
            and len(jobs) == 2
            and all(map(positive, jobs))
            and jobs[0] != jobs[1],
            "invalid job fixture identities",
        )
        scope = Scope(**{**value, "job_ids": tuple(jobs)})
        require(
            isinstance(scope.repository, str)
            and REPOSITORY.fullmatch(scope.repository)
            and scope.repository.split("/")[1] not in {".", ".."}
            and scope.repository.casefold() != PRODUCTION_REPO
            and scope.repository_id != PRODUCTION_ID
            and all(
                map(
                    positive,
                    (
                        scope.repository_id,
                        scope.workflow_id,
                        scope.run_id,
                        scope.attempt,
                        scope.artifact_id,
                        scope.issue_number,
                        scope.issue_id,
                        scope.missing_issue_number,
                    ),
                )
            )
            and scope.issue_number != scope.missing_issue_number
            and digest(scope.head_sha)
            and all(
                digest(value, 64)
                for value in (
                    scope.gh_sha256,
                    scope.archive_sha256,
                    scope.issue_body_sha256,
                )
            ),
            "invalid or production fixture identity",
        )
        return scope

    @staticmethod
    def executable(path: Path, expected_digest: str) -> Path:
        require(path.is_absolute(), "GitHub CLI path must be absolute")
        selected = path.resolve(strict=True)
        require(
            selected.is_file() and os.access(selected, os.X_OK),
            "GitHub CLI is unavailable",
        )
        with selected.open("rb") as stream:
            actual = file_digest(stream, "sha256").hexdigest()
        require(actual == expected_digest, "GitHub CLI digest disagrees")
        return selected


class RestQualification:
    """Make only the reads named by an approved non-production fixture scope."""

    def __init__(self, scope: Scope, gh: Path, token: str, runner):
        self.scope = scope
        self.gh = gh
        self.runner = runner
        self.transport = GhTransport(
            gh,
            scope.repository,
            token,
            repository_id=scope.repository_id,
            runner=runner,
            timeout=30,
            max_bytes=MAX_READ,
            max_pages=2,
        )
        self.evidence = EvidenceGitHub(scope.repository, transport=self.transport)

    def version(self) -> str:
        result = self.runner(
            (str(self.gh), "--version"),
            body=None,
            credentials={},
            timeout=10,
            limit=4096,
        )
        version = re.match(
            rb"^gh version ([0-9]+\.[0-9]+\.[0-9]+)(?=\s|$)", result.stdout
        )
        require(result.returncode == 0 and version, "GitHub CLI version unavailable")
        return version[1].decode("ascii")

    def document(self, endpoint=""):
        document = decode_json(self.transport.rest(endpoint))
        require(isinstance(document, dict), "invalid provider document")
        return document

    def repository(self):
        scope = self.scope
        repo = self.document()
        require(
            exact_id(repo["id"], scope.repository_id)
            and repo["full_name"] == scope.repository
            and repo["private"] is True,
            "exact private qualification repository is unavailable",
        )

    def attempt(self):
        scope = self.scope
        run = self.evidence.attempt(scope.run_id, scope.attempt)
        require(
            exact_id(run["id"], scope.run_id)
            and exact_id(run["run_attempt"], scope.attempt)
            and exact_id(run["workflow_id"], scope.workflow_id)
            and run["head_sha"] == scope.head_sha
            and all(
                exact_id(repo["id"], scope.repository_id)
                and repo["full_name"] == scope.repository
                for repo in (run["repository"], run["head_repository"])
            ),
            "attempt fixture disagrees",
        )

    def pagination(self):
        scope = self.scope
        route = f"actions/runs/{scope.run_id}/attempts/{scope.attempt}/jobs?per_page=1"
        pages = self.transport.rest_pages(route)
        jobs = complete_pages(pages, "jobs")
        require(
            len(pages) == 2
            and all(len(page["jobs"]) == 1 for page in pages)
            and all(positive(job["id"]) for job in jobs)
            and {job["id"] for job in jobs} == set(scope.job_ids)
            and all(
                exact_id(job["run_id"], scope.run_id)
                and exact_id(job["run_attempt"], scope.attempt)
                and job["head_sha"] == scope.head_sha
                for job in jobs
            ),
            "paginated job fixtures disagree",
        )

    def archive(self):
        scope = self.scope
        matches = [
            item
            for item in self.evidence.run_artifacts(scope.run_id, scope.repository_id)
            if exact_id(item["id"], scope.artifact_id)
        ]
        require(len(matches) == 1, "approved artifact unavailable or ambiguous")
        item = matches[0]
        run, size = item["workflow_run"], item["size_in_bytes"]
        require(
            item["expired"] is False
            and positive(size)
            and size <= MAX_ARCHIVE
            and item["digest"] == "sha256:" + scope.archive_sha256
            and exact_id(run["id"], scope.run_id)
            and run["head_sha"] == scope.head_sha
            and exact_id(run["repository_id"], scope.repository_id)
            and exact_id(run["head_repository_id"], scope.repository_id),
            "archive custody disagrees",
        )
        raw = self.evidence.artifact_archive(scope.artifact_id, MAX_ARCHIVE)
        require(
            len(raw) == size
            and sha256(raw).hexdigest() == scope.archive_sha256
            and is_zipfile(BytesIO(raw)),
            "archive bytes disagree",
        )

    def advisory(self):
        scope = self.scope
        issue = self.document(f"issues/{scope.issue_number}")
        require(
            exact_id(issue["number"], scope.issue_number)
            and exact_id(issue["id"], scope.issue_id)
            and issue["repository_url"]
            == f"https://api.github.com/repos/{scope.repository}"
            and issue["state"] == "open"
            and "pull_request" not in issue
            and isinstance(issue["body"], str)
            and sha256(issue["body"].encode()).hexdigest() == scope.issue_body_sha256,
            "pre-existing advisory fixture disagrees",
        )

    def missing(self):
        try:
            self.document(f"issues/{self.scope.missing_issue_number}")
        except GitHubTransportError as error:
            if error.kind == "not-found" and error.status == 404 and error.returncode:
                return
            raise
        raise Hold("designated missing fixture is present")


@dataclass(frozen=True)
class AdvisorySnapshot:
    body: str
    revision: str
    preserved: str


class ConditionalAdvisory(Protocol):
    """Fixture-only adapter with real compare-and-swap semantics."""

    def read(self) -> AdvisorySnapshot: ...

    def replace_body(
        self, expected: AdvisorySnapshot, body: str
    ) -> AdvisorySnapshot: ...


def rehearse_advisory(
    store: ConditionalAdvisory, initial: AdvisorySnapshot, nonce: str
):
    """Verify a reversible body-only mutation using a conditional fixture provider."""
    result = {"mode": "fixture", "status": "refused", "cleanup": "not-needed"}
    if not re.fullmatch(r"[0-9a-f]{32}", nonce):
        return result
    marker = f"<!-- AITM REST rehearsal {nonce} -->"
    if marker in initial.body:
        return result
    desired = f"{initial.body}\n\n{marker}"
    try:
        if store.read() != initial:
            return result
    except GitHubTransportError:
        return result
    try:
        written = store.replace_body(initial, desired)
    except GitHubTransportError as error:
        if error.kind not in {"authentication", "authorization", "stale"}:
            result["cleanup"] = "unverified"
        return result

    result["cleanup"] = "unverified"
    try:
        if (
            written.body != desired
            or written.preserved != initial.preserved
            or written.revision == initial.revision
            or store.read() != written
        ):
            return result
        restored = store.replace_body(written, initial.body)
        if (
            restored.body == initial.body
            and restored.preserved == initial.preserved
            and restored.revision != written.revision
            and store.read() == restored
        ):
            result.update(status="passed", cleanup="verified")
    except GitHubTransportError:
        pass
    return result


def main(argv=None, *, runner=run_bounded):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--scope-sha256", required=True)
    parser.add_argument("--gh", type=Path, required=True)
    args = parser.parse_args(argv)
    report = {
        "schema": "aitm.github-rest-qualification/v1",
        "status": "unqualified",
        "read_status": "blocked",
        "advisory_write": "pending-approval",
        "permission_denial": "unqualified",
        "cleanup": "not-needed",
        "runtime": {
            "system": platform.system(),
            "release": platform.release(),
            "machine": platform.machine(),
            "python": platform.python_version(),
        },
        "checks": [],
    }
    stage = "scope"
    try:
        scope = QualificationInputs.scope(args.scope, args.scope_sha256)
        report.update(
            scope_sha256=args.scope_sha256,
            repository_id=scope.repository_id,
            repository=scope.repository,
            run=scope.run_id,
            attempt=scope.attempt,
            artifact=scope.artifact_id,
            advisory_issue=scope.issue_number,
        )
        stage = "credential"
        token = os.environ.get(TOKEN_ENV)
        require(token, "scoped credential unavailable")
        stage = "cli"
        selected = QualificationInputs.executable(args.gh, scope.gh_sha256)
        client = RestQualification(scope, selected, token, runner)
        report["runtime"].update(gh=client.version(), gh_sha256=scope.gh_sha256)
        report["read_status"] = "refused"
        for operation in (
            client.repository,
            client.attempt,
            client.pagination,
            client.archive,
            client.advisory,
            client.missing,
        ):
            stage = operation.__name__
            operation()
            report["checks"].append(stage)
        report["read_status"] = "passed"
    except GitHubTransportError as error:
        report["reason"] = error.kind if error.kind in ERROR_KINDS else "transport"
        report["stage"] = stage
    except (OSError, ValueError, KeyError, TypeError, RecursionError):
        report["reason"] = "invalid-or-unavailable-evidence"
        report["stage"] = stage
    print(json.dumps(report, sort_keys=True))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
