"""Verify current ordinary PR evidence from the trusted target checkout."""

import argparse
import base64
import json
import os
import re
import shutil
import stat
import zipfile
from dataclasses import dataclass
from datetime import datetime, timezone
from hashlib import sha1, sha256
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Protocol
from urllib.parse import quote, urlencode

from github_transport import GhTransport, GitHubTransportError
from github_transport import run_bounded as run_github_cli
from path_map import (
    MAP_PATH,
    MAP_SCHEMA,
    SELECTION_SCHEMA,
    SELECTOR_PATH,
    TrustedGit,
    TrustedGitError,
    select_candidate,
)
from python_gate import (
    RUNNER_RECEIPT_SCHEMA,
    _policy_error,
    linux_runner_pair,
    selected_execution_errors,
)

WORKFLOW = ".github/workflows/ci.yml"
GH_VERSION = "2.97.0"
ISSUER = "https://token.actions.githubusercontent.com"
PREDICATE = "https://slsa.dev/provenance/v1"
MAX_ARCHIVE = 2**22
MAX_MEMBER = 2**20
MAX_API = 2**24
CONTROLS = {
    "workflow": WORKFLOW,
    "observer": "tools/ci/pytest_evidence.py",
    "policy": "tools/ci/policy.json",
    "gate": "tools/ci/python_gate.py",
    "lock": "packages/aitm-usage/uv.lock",
}
VERIFIER = "tools/ci/verify_pr.py"
BASE_FILES = {
    "observer": CONTROLS["observer"],
    "policy": CONTROLS["policy"],
    "lock": CONTROLS["lock"],
    "configuration": "packages/aitm-usage/pyproject.toml",
}
ARTIFACTS = {"base", "python", "collector", "evidence"}
FIXED_JOBS = {"collect-evidence", "aitm-ci"}
CI_ANCESTORS = {"", "packages", "packages/aitm-usage", "tools"}
CI_CONFIG_NAMES = {
    ".coveragerc",
    "pytest.ini",
    "pytest.toml",
    ".pytest.toml",
    "pyproject.toml",
    "ruff.toml",
    ".ruff.toml",
    "conftest.py",
    "setup.cfg",
    "tox.ini",
    "sitecustomize.py",
    "usercustomize.py",
    "pytest.py",
    "coverage.py",
}
RUFF_CONFIG_NAMES = {".ruff.toml", "ruff.toml", "pyproject.toml"}


class Hold(ValueError):
    """A specific evidence requirement was not met."""


def require(condition, reason):
    if not condition:
        raise Hold(reason)


def digest(value, size=40):
    return isinstance(value, str) and re.fullmatch(rf"[0-9a-f]{{{size}}}", value)


def positive(value):
    return type(value) is int and value > 0


def timestamp(value):
    date = datetime.fromisoformat(value)
    require(date.utcoffset() is not None, "missing timezone in evidence timestamp")
    return date


def decode_json(raw):
    def unique(pairs):
        result = dict(pairs)
        require(len(result) == len(pairs), "duplicate JSON object member")
        return result

    def nonfinite(_value):
        raise Hold("nonfinite JSON number")

    return json.loads(raw, object_pairs_hook=unique, parse_constant=nonfinite)


@dataclass(frozen=True)
class AttestationClaim:
    repository: str
    workflow: str
    issuer: str
    predicate: str
    ref: str
    digest: str


class AttestationVerifier(Protocol):
    def verify(
        self, subject: bytes, bundle: bytes, claim: AttestationClaim
    ) -> object: ...


class GhAttestation:
    """Verify exact subject and bundle bytes through the pinned GitHub CLI."""

    def __init__(self, *, trusted_root: Path | None = None):
        selected = shutil.which("gh")
        require(selected is not None, "trusted command could not complete")
        try:
            self._executable = Path(selected).resolve(strict=True)
        except OSError:
            raise Hold("trusted command could not complete") from None
        self._trusted_root = trusted_root

    def _command(self, args, maximum, environment):
        try:
            output = run_github_cli(
                (str(self._executable), *args),
                body=None,
                credentials=os.environ if environment is None else environment,
                timeout=90,
                limit=maximum,
            )
        except GitHubTransportError as exc:
            reason = {
                "timeout": "trusted command timed out",
                "byte-limit": "trusted command output exceeds limit",
            }.get(exc.kind, "trusted command could not complete")
            raise Hold(reason) from None
        require(output.returncode == 0, "trusted command failed")
        return output.stdout

    def verify(self, subject: bytes, bundle: bytes, claim: AttestationClaim) -> object:
        with TemporaryDirectory() as directory:
            root = Path(directory)
            environment = None
            options = []
            if self._trusted_root is not None:
                # The fixture uses the selected local root without ambient
                # credentials, configuration or an internet proxy.
                environment = {
                    "PATH": os.environ.get("PATH", os.defpath),
                    "HOME": directory,
                    "GH_CONFIG_DIR": directory,
                    "GH_PROMPT_DISABLED": "1",
                    "GH_NO_UPDATE_NOTIFIER": "1",
                    "GH_NO_EXTENSION_UPDATE_NOTIFIER": "1",
                    "HTTPS_PROXY": "http://127.0.0.1:0",
                    "HTTP_PROXY": "http://127.0.0.1:0",
                }
                options.extend(("--custom-trusted-root", str(self._trusted_root)))
            lines = (
                self._command(["--version"], 4096, environment).decode().splitlines()
            )
            require(
                bool(lines) and lines[0].split()[:3] == ["gh", "version", GH_VERSION],
                f"use pinned GitHub CLI {GH_VERSION}",
            )
            candidate = root / "candidate.json"
            attestation = root / "attestation.sigstore.json"
            candidate.write_bytes(subject)
            attestation.write_bytes(bundle)
            try:
                raw = self._command(
                    [
                        "attestation",
                        "verify",
                        str(candidate),
                        "--hostname",
                        "github.com",
                        "--repo",
                        claim.repository,
                        "--bundle",
                        str(attestation),
                        "--signer-workflow",
                        f"{claim.repository}/{claim.workflow}",
                        "--cert-oidc-issuer",
                        claim.issuer,
                        "--predicate-type",
                        claim.predicate,
                        "--source-ref",
                        claim.ref,
                        "--source-digest",
                        claim.digest,
                        "--signer-digest",
                        claim.digest,
                        "--deny-self-hosted-runners",
                        "--format",
                        "json",
                        *options,
                    ],
                    MAX_ARCHIVE,
                    environment,
                )
            except Hold:
                raise Hold(
                    "signature verification failed with pinned GitHub CLI"
                ) from None
        return decode_json(raw)


def complete_pages(pages, key):
    require(isinstance(pages, (list, tuple)) and pages, f"missing {key} pages")
    require(isinstance(pages[0], dict), f"invalid {key} page")
    total = pages[0].get("total_count")
    require(type(total) is int and total >= 0, f"invalid {key} count")
    entries = []
    for page in pages:
        require(
            isinstance(page, dict)
            and page.get("total_count") == total
            and isinstance(page.get(key), list),
            f"inconsistent {key} pagination",
        )
        entries.extend(page[key])
    require(len(entries) == total, f"incomplete {key} pagination")
    return entries


class EvidenceGitHub:
    """REST resources used by CI evidence readers."""

    def __init__(self, repo: str, *, transport: GhTransport | None = None):
        require(
            isinstance(repo, str)
            and re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", repo)
            and repo.split("/")[1] not in {".", ".."},
            "invalid GitHub repository name",
        )
        self.repo = repo
        self.url = f"https://github.com/{repo}"
        self._transport = transport

    def _client(self) -> GhTransport:
        if self._transport is None:
            self._transport = GhTransport.from_cli(self.repo, max_bytes=MAX_API)
        return self._transport

    def document(self, endpoint: str) -> dict:
        try:
            document = decode_json(self._client().rest(endpoint))
        except GitHubTransportError as exc:
            raise Hold(
                f"GitHub read failed for {endpoint or 'repository'}: {exc}"
            ) from None
        require(isinstance(document, dict), "GitHub evidence is not an object")
        return document

    def _pages(self, endpoint: str, key: str, repository_id: int) -> list[dict]:
        try:
            pages = self._client().rest_pages(endpoint, repository_id=repository_id)
        except GitHubTransportError as exc:
            raise Hold(f"GitHub read failed for {endpoint}: {exc}") from None
        return complete_pages(pages, key)

    def repository(self) -> dict:
        return self.document("")

    def branch(self, name: str) -> dict:
        require(branch_name(name), "invalid GitHub branch name")
        return self.document(f"branches/{quote(name, safe='')}")

    def pull_request(self, number: int) -> dict:
        require(positive(number), "invalid pull request number")
        return self.document(f"pulls/{number}")

    def compare_commits(self, base: str, head: str) -> dict:
        require(digest(base) and digest(head), "invalid comparison commit")
        return self.document(f"compare/{base}...{head}")

    def git_ref(self, ref: str) -> dict:
        require(
            isinstance(ref, str)
            and ref.startswith("refs/")
            and branch_name(ref.removeprefix("refs/")),
            "invalid GitHub ref name",
        )
        return self.document("git/ref/" + quote(ref.removeprefix("refs/"), safe="/"))

    def ci_workflow(self) -> dict:
        return self.document("actions/workflows/ci.yml")

    def git_commit(self, sha: str) -> dict:
        require(digest(sha), "invalid Git object identity")
        return _commit_document(self.document(f"git/commits/{sha}"), sha)

    def git_tree_entries(self, sha: str) -> dict[str, dict]:
        require(digest(sha), "invalid Git object identity")
        return _tree_document(self.document(f"git/trees/{sha}?recursive=1"), sha)

    def git_blob(self, sha: str) -> bytes:
        require(digest(sha), "invalid Git object identity")
        return _blob_document(self.document(f"git/blobs/{sha}"), sha)

    def workflow_runs(
        self,
        workflow: int,
        repository_id: int,
        *,
        event: str,
        head_sha: str | None = None,
        branch: str | None = None,
        created: str | None = None,
    ) -> list[dict]:
        require(positive(workflow), "invalid workflow ID")
        filters = {
            "head_sha": head_sha,
            "branch": branch,
            "event": event,
            "created": created,
        }
        query = urlencode(
            {key: value for key, value in filters.items() if value is not None}
        )
        return self._pages(
            f"actions/workflows/{workflow}/runs?{query}&per_page=100",
            "workflow_runs",
            repository_id,
        )

    def attempt(self, run: int, attempt: int) -> dict:
        return self.document(self._attempt_path(run, attempt))

    @staticmethod
    def _attempt_path(run: int, attempt: int) -> str:
        require(
            positive(run) and positive(attempt), "invalid Actions run or attempt ID"
        )
        return f"actions/runs/{run}/attempts/{attempt}"

    def attempt_jobs(self, run: int, attempt: int, repository_id: int) -> list[dict]:
        route = self._attempt_path(run, attempt)
        return self._pages(f"{route}/jobs?per_page=100", "jobs", repository_id)

    def check_suite(self, suite: int) -> dict:
        require(positive(suite), "invalid check suite ID")
        return self.document(f"check-suites/{suite}")

    def check_run(self, check: int) -> dict:
        require(positive(check), "invalid check run ID")
        return self.document(f"check-runs/{check}")

    def run_artifacts(self, run: int, repository_id: int) -> list[dict]:
        require(positive(run), "invalid Actions run ID")
        return self._pages(
            f"actions/runs/{run}/artifacts?per_page=100", "artifacts", repository_id
        )

    def artifact_archive(self, artifact: int, limit: int) -> bytes:
        require(
            positive(artifact) and positive(limit), "invalid artifact archive request"
        )
        try:
            return self._client().rest(
                f"actions/artifacts/{artifact}/zip", max_body=limit
            )
        except GitHubTransportError as exc:
            raise Hold(
                f"GitHub archive read failed for artifact {artifact}: {exc}"
            ) from None


@dataclass(frozen=True)
class Pull:
    number: int
    repository_id: int
    target: str
    head_branch: str
    base: str
    head: str
    merge: str

    @property
    def merge_ref(self):
        return f"refs/pull/{self.number}/merge"


def branch_name(value):
    return (
        isinstance(value, str)
        and re.fullmatch(r"[A-Za-z0-9_./-]+", value)
        and not value.startswith("-")
        and ".." not in value
        and all(
            part and not part.startswith(".") and not part.endswith(".lock")
            for part in value.split("/")
        )
    )


def check_ref(github, ref, sha, context):
    document = github.git_ref(ref)
    require(
        document["ref"] == ref
        and document["object"]["sha"] == sha
        and document["object"]["type"] == "commit",
        f"live {context} moved or is not a commit",
    )


def live_pull(github, number, target):
    repository = github.repository()
    require(
        repository["visibility"] == "public"
        and repository["full_name"] == github.repo
        and positive(repository["id"]),
        "repository identity or public signing route unavailable",
    )
    pr = github.pull_request(number)
    require(
        pr["number"] == number
        and pr["state"] == "open"
        and pr["merged"] is False
        and pr["mergeable"] is True,
        "PR identity, open state or mergeability unavailable",
    )
    base, head = pr["base"], pr["head"]
    for endpoint in (head, base):
        require(
            endpoint["repo"]["full_name"] == github.repo
            and endpoint["repo"]["id"] == repository["id"],
            "ordinary same-repository linkage required",
        )
    require(base["ref"] == target, "PR target disagrees with declared target")
    require(branch_name(head["ref"]), "invalid PR head branch")
    require(
        all(
            digest(value)
            for value in (base["sha"], head["sha"], pr["merge_commit_sha"])
        ),
        "PR head, base or tested commit missing",
    )
    pull = Pull(
        number,
        repository["id"],
        target,
        head["ref"],
        base["sha"],
        head["sha"],
        pr["merge_commit_sha"],
    )
    check_ref(github, f"refs/heads/{target}", pull.base, "target")
    check_ref(github, pull.merge_ref, pull.merge, "merge ref")
    return pull


def canonical_workflow(github):
    workflow = github.ci_workflow()
    require(
        workflow["path"] == WORKFLOW
        and workflow["state"] == "active"
        and positive(workflow["id"]),
        "canonical workflow unavailable",
    )
    return workflow["id"]


def run_identity(run, pull, workflow):
    require(
        run["workflow_id"] == workflow
        and run["path"] == WORKFLOW
        and run["event"] == "pull_request"
        and run["head_sha"] == pull.head
        and run["repository"]["id"]
        == run["head_repository"]["id"]
        == pull.repository_id
        and positive(run["id"])
        and positive(run["run_attempt"])
        and positive(run["check_suite_id"]),
        "canonical run identity is contradictory",
    )


def matches_pull(run, pull):
    associations = run["pull_requests"]
    require(
        isinstance(associations, list) and associations,
        "canonical run has no PR association",
    )
    matching = [item for item in associations if item["number"] == pull.number]
    require(len(matching) <= 1, "duplicate PR association")
    if not matching:
        return False
    endpoint = matching[0]
    head, base = endpoint["head"], endpoint["base"]
    require(
        head["repo"]["id"] == base["repo"]["id"] == pull.repository_id
        and head["sha"] == pull.head
        and head["ref"] == pull.head_branch
        and digest(base["sha"])
        and branch_name(base["ref"]),
        "canonical run PR association disagrees with repository or head",
    )
    return (base["sha"], base["ref"]) == (pull.base, pull.target)


def newest_run(github, pull, workflow):
    runs = github.workflow_runs(
        workflow, pull.repository_id, event="pull_request", head_sha=pull.head
    )
    # GitHub's filtered run search caps each query at 1,000 results.
    require(len(runs) < 1000, "canonical run search reached the provider limit")
    require(len({run["id"] for run in runs}) == len(runs), "duplicate canonical run")
    matching = []
    for run in runs:
        run_identity(run, pull, workflow)
        if matches_pull(run, pull):
            matching.append(run)
    require(
        matching,
        "no canonical run for the exact live candidate; trigger a fresh PR event",
    )
    return max(matching, key=lambda run: (timestamp(run["created_at"]), run["id"]))


def successful(record):
    return record.get("status") == "completed" and record.get("conclusion") == "success"


def read_attempt(github, pull, workflow, selected):
    run, attempt = selected["id"], selected["run_attempt"]
    path = f"actions/runs/{run}/attempts/{attempt}"
    require(successful(selected), "selected attempt is not complete and successful")
    record = github.attempt(run, attempt)
    run_identity(record, pull, workflow)
    require(
        record["id"] == run
        and record["run_attempt"] == attempt
        and record["check_suite_id"] == selected["check_suite_id"]
        and matches_pull(record, pull)
        and successful(record),
        "selected attempt identity or outcome disagrees",
    )
    run_created = timestamp(selected["created_at"])
    started = timestamp(record["run_started_at"])
    require(started >= run_created, "selected attempt start predates run")
    if attempt == 1:
        require(
            record["created_at"] == selected["created_at"]
            or (
                record["run_started_at"] == selected["run_started_at"]
                and 0
                < (timestamp(record["created_at"]) - run_created).total_seconds()
                <= 1
                and timestamp(record["created_at"]) <= timestamp(record["updated_at"])
            ),
            "first attempt creation disagrees with canonical run",
        )
    else:
        # GitHub can persist a rerun record after recording its start. Job and
        # signature freshness still use the attempt's reported start time.
        require(
            run_created
            <= timestamp(record["created_at"])
            <= timestamp(record["updated_at"]),
            "selected rerun creation falls outside the run and attempt update times",
        )
    suite = github.check_suite(selected["check_suite_id"])
    require(
        suite["id"] == selected["check_suite_id"]
        and suite["app"]["slug"] == "github-actions"
        and positive(suite["app"]["id"])
        and suite["head_sha"] == pull.head
        and successful(suite),
        "authenticated GitHub Actions check suite disagrees",
    )
    return path, started, suite


def verify_jobs(github, pull, selected, started, suite, required):
    jobs = github.attempt_jobs(
        selected["id"], selected["run_attempt"], pull.repository_id
    )
    names = [job["name"] for job in jobs]
    require(
        len(names) == len(required)
        and set(names) == required
        and len({job["id"] for job in jobs}) == len(required),
        "required job missing, duplicated or unexpected in selected attempt",
    )
    result = {}
    runner_labels = {}
    for job in jobs:
        job_id = job["id"]
        require(
            positive(job_id)
            and job["run_id"] == selected["id"]
            and job["run_attempt"] == selected["run_attempt"]
            and job["head_sha"] == pull.head
            and successful(job)
            and timestamp(job["started_at"]) >= started,
            f"required job {job['name']} is failed, stale or carried over",
        )
        check = github.check_run(job_id)
        require(
            check["id"] == job_id
            and check["name"] == job["name"]
            and check["head_sha"] == pull.head
            and check["check_suite"]["id"] == suite["id"]
            and check["app"]["id"] == suite["app"]["id"]
            and check["app"]["slug"] == "github-actions"
            and successful(check)
            and timestamp(check["started_at"]) == timestamp(job["started_at"]),
            f"required job {job['name']} does not match its authenticated check record",
        )
        result[job["name"]] = job_id
        runner_labels[job["name"]] = job.get("labels")
    return result, runner_labels


def observe_hosted_job_intervals(github: EvidenceGitHub, receipt: dict) -> list[dict]:
    """Read timing for an already verified candidate before closing its delivery."""

    def utc(value):
        instant = timestamp(value)
        require(
            instant.utcoffset() == timezone.utc.utcoffset(None),
            "hosted evidence timestamp is not UTC",
        )
        return instant

    def document_digest(document):
        raw = json.dumps(
            document, sort_keys=True, separators=(",", ":"), allow_nan=False
        )
        return sha256(raw.encode()).hexdigest()

    try:
        pull = live_pull(github, receipt["pr"], receipt["target"])
        require(
            receipt["status"] == "pass"
            and receipt["repository"] == github.repo
            and (
                receipt["repository_id"],
                receipt["base"],
                receipt["head"],
                receipt["tested"],
            )
            == (pull.repository_id, pull.base, pull.head, pull.merge),
            "hosted timing receipt belongs to another candidate",
        )
        tree = commit(github, pull.merge)["tree"]["sha"]
        require(tree == receipt["tree"], "hosted timing tree disagrees")
        workflow = canonical_workflow(github)
        require(
            workflow == receipt["workflow_id"]
            and regular_blob(tree_entries(github, tree), WORKFLOW)
            == receipt["controls"]["workflow"],
            "hosted timing workflow revision disagrees",
        )
        run, attempt = receipt["run_id"], receipt["run_attempt"]
        selected = newest_run(github, pull, workflow)
        require(
            (selected["id"], selected["run_attempt"]) == (run, attempt),
            "hosted timing run or attempt changed",
        )
        attempt_path, started, suite = read_attempt(github, pull, workflow, selected)
        jobs = github.attempt_jobs(run, attempt, pull.repository_id)
        require(
            len(jobs) == len(receipt["jobs"])
            and {job["name"]: job["id"] for job in jobs} == receipt["jobs"],
            "hosted timing job inventory disagrees",
        )
        intervals = []
        for job in sorted(jobs, key=lambda row: row["id"]):
            number = job["id"]
            require(positive(number), "hosted timing check ID is invalid")
            check = github.check_run(number)
            start, end = utc(job["started_at"]), utc(job["completed_at"])
            require(
                job["run_id"] == run
                and job["run_attempt"] == attempt
                and job["head_sha"] == check["head_sha"] == pull.head
                and (check["id"], check["name"]) == (number, job["name"])
                and check["check_suite"]["id"] == suite["id"]
                and check["app"]["id"] == suite["app"]["id"]
                and check["app"]["slug"] == "github-actions"
                and successful(job)
                and successful(check)
                and started <= start <= end
                and (start, end)
                == (utc(check["started_at"]), utc(check["completed_at"])),
                f"hosted job and check run timing disagrees for {job['name']}",
            )
            intervals.append(
                {
                    "job": number,
                    "name": job["name"],
                    "started_at": start.isoformat(),
                    "completed_at": end.isoformat(),
                    "jobs_endpoint": f"{attempt_path}/jobs?per_page=100",
                    "check_endpoint": f"check-runs/{number}",
                    "jobs_record_sha256": document_digest(job),
                    "check_record_sha256": document_digest(check),
                }
            )
        require(
            live_pull(github, pull.number, receipt["target"]) == pull
            and newest_run(github, pull, workflow) == selected,
            "candidate or attempt changed while observing hosted timing",
        )
        return intervals
    except Hold:
        raise
    except (KeyError, IndexError, TypeError, ValueError):
        raise Hold("malformed or incomplete hosted timing evidence") from None


def commit(github, sha):
    return github.git_commit(sha)


def _commit_document(node, sha):
    require(
        node["sha"] == sha and digest(node["tree"]["sha"]),
        "raw commit identity disagrees",
    )
    return node


def tree_entries(github, tree):
    return github.git_tree_entries(tree)


def _tree_document(document, tree):
    require(
        document["sha"] == tree and document["truncated"] is False,
        "incomplete authenticated source tree",
    )
    entries = {item["path"]: item for item in document["tree"]}
    require(
        len(entries) == len(document["tree"]), "duplicate authenticated source path"
    )
    return entries


def gate_controls(entries):
    controls = {}
    for path, entry in entries.items():
        if entry["type"] == "tree":
            continue
        directory, _, name = path.rpartition("/")
        if (
            path.startswith((".github/", "tools/ci/", "packages/aitm-usage/tests/"))
            or path in BASE_FILES.values()
            or directory in CI_ANCESTORS
            and name in CI_CONFIG_NAMES
            or path.startswith("packages/aitm-usage/")
            and name in RUFF_CONFIG_NAMES
        ):
            controls[path] = (entry["mode"], entry["type"], entry["sha"])
    return controls


def regular_blob(entries, path):
    entry = entries.get(path, {})
    require(
        entry.get("type") == "blob"
        and entry.get("mode") in {"100644", "100755"}
        and digest(entry.get("sha")),
        "missing or invalid gate-control blob",
    )
    return entry["sha"]


def blob(github, identity):
    return github.git_blob(identity)


def _blob_document(data, identity):
    require(
        data["encoding"] == "base64" and data["sha"] == identity,
        "GitHub blob identity disagrees",
    )
    raw = base64.b64decode("".join(data["content"].splitlines()), validate=True)
    blob_id = sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    require(
        data["size"] == len(raw) and blob_id == identity,
        "GitHub blob content disagrees",
    )
    return raw


def verify_controls(github, pull, tree, reviewed_tree):
    base_tree = commit(github, pull.base)["tree"]["sha"]
    base = tree_entries(github, base_tree)
    candidate = tree_entries(github, tree)
    changed = gate_controls(base) != gate_controls(candidate)
    require(
        reviewed_tree == tree or reviewed_tree is None and not changed,
        "gate controls changed or disposition is stale; provide the exact reviewed tree",
    )
    required = dict(CONTROLS)
    if VERIFIER in candidate:
        required["verifier"] = VERIFIER
    controls = {key: regular_blob(candidate, path) for key, path in required.items()}
    base_blobs = {
        key: blob(github, regular_blob(base, path)) for key, path in BASE_FILES.items()
    }
    base_policy = decode_json(base_blobs["policy"])
    policy = decode_json(blob(github, controls["policy"])) if changed else base_policy
    for item in (base_policy, policy):
        problem = _policy_error(item)
        require(not problem, f"invalid trusted or reviewed policy: {problem}")
    for key in (
        "pr_jobs",
        "push_jobs",
        "required_tests",
        "required_children",
        "helpers",
    ):
        require(
            set(base_policy[key]) <= set(policy[key]),
            f"reviewed policy weakens existing {key}",
        )
    require(
        policy["optional_skips"].items() <= base_policy["optional_skips"].items()
        and not (set(policy["pr_jobs"]) & FIXED_JOBS),
        "reviewed policy weakens skip rules or overlaps canonical jobs",
    )
    for path in policy["helpers"]:
        regular_blob(candidate, path)
    base_identity = {
        "base": pull.base,
        "tree": base_tree,
        **{name: sha256(raw).hexdigest() for name, raw in base_blobs.items()},
    }
    expected_selection = None
    if MAP_PATH in base and SELECTOR_PATH in base:
        document = decode_json(blob(github, regular_blob(base, MAP_PATH)))
        if document.get("schema") == MAP_SCHEMA:
            expected_selection = select_candidate(
                pull.base, pull.number, base, candidate, document
            )
    return policy, controls, base_identity, expected_selection


def read_evidence_archive(data, *, subject_name="candidate.json"):
    require(0 < len(data) <= MAX_ARCHIVE, "evidence archive exceeds size limit")
    names = {subject_name, "attestation.sigstore.json"}
    try:
        with zipfile.ZipFile(BytesIO(data)) as archive:
            members = archive.infolist()
            require(
                len(members) == len(names)
                and {member.orig_filename for member in members} == names,
                "unexpected, missing or duplicate evidence archive member",
            )
            content = {}
            for member in members:
                mode = stat.S_IFMT(member.external_attr >> 16)
                require(
                    mode in (0, stat.S_IFREG) and 0 < member.file_size <= MAX_MEMBER,
                    "unsafe or oversized evidence archive member",
                )
                with archive.open(member) as stream:
                    raw = stream.read(MAX_MEMBER + 1)
                require(
                    0 < len(raw) == member.file_size <= MAX_MEMBER,
                    "evidence archive member length disagrees",
                )
                content[member.orig_filename] = raw
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, EOFError, OSError):
        raise Hold("invalid evidence archive") from None
    return content[subject_name], content["attestation.sigstore.json"]


def attempt_archive(github, pull, selected, expected_selection=None):
    run, attempt = selected["id"], selected["run_attempt"]
    artifacts = github.run_artifacts(run, pull.repository_id)
    require(
        len({item["id"] for item in artifacts})
        == len({item["name"] for item in artifacts})
        == len(artifacts),
        "duplicate attempt artifact ID or name",
    )
    current = {}
    stamp_key = (expected_selection or {}).get("cache_key")
    for item in artifacts:
        name = re.fullmatch(r"aitm-ci-([a-z]+)-a([1-9][0-9]*)", item["name"])
        diagnostic = re.fullmatch(
            r"aitm-ci-mapped-diagnostics-a([1-9][0-9]*)", item["name"]
        )
        if diagnostic and int(diagnostic[1]) < attempt:
            continue
        is_stamp = stamp_key is not None and item["name"] == stamp_key
        if not is_stamp:
            require(
                name and name[1] in ARTIFACTS and int(name[2]) <= attempt,
                "unexpected attempt artifact name",
            )
            if int(name[2]) != attempt:
                continue
        link = item["workflow_run"]
        require(
            positive(item["id"])
            and item["expired"] is False
            and link["id"] == run
            and link["head_sha"] == pull.head
            and link["head_branch"] == pull.head_branch
            and link["repository_id"]
            == link["head_repository_id"]
            == pull.repository_id
            and re.fullmatch(r"sha256:[0-9a-f]{64}", item["digest"])
            and positive(item["size_in_bytes"]),
            "attempt artifact custody, digest or expiry disagrees",
        )
        if not is_stamp:
            current[name[1]] = item
    require(set(current) == ARTIFACTS, "missing selected attempt artifact")
    final = current["evidence"]
    require(
        final["size_in_bytes"] <= MAX_ARCHIVE, "evidence archive exceeds size limit"
    )
    raw = github.artifact_archive(final["id"], MAX_ARCHIVE)
    require(
        len(raw) == final["size_in_bytes"]
        and final["digest"] == "sha256:" + sha256(raw).hexdigest(),
        "downloaded archive size or digest disagrees",
    )
    subject, bundle = read_evidence_archive(raw)
    return final, subject, bundle


def verify_certificate(github, pull, selected, started, subject, bundle, attestor):
    invocation = (
        f"{github.url}/actions/runs/{selected['id']}/attempts/{selected['run_attempt']}"
    )
    claim = AttestationClaim(
        github.repo, WORKFLOW, ISSUER, PREDICATE, pull.merge_ref, pull.merge
    )
    return invocation, verify_attestation_result(
        attestor.verify(subject, bundle, claim),
        subject,
        started,
        claim,
        repository_id=pull.repository_id,
        invocation=invocation,
        trigger="pull_request",
    )


def verify_attestation_result(
    results,
    subject,
    started,
    claim,
    *,
    repository_id,
    invocation,
    trigger,
    subject_name="candidate.json",
):
    """Validate common signed workflow, invocation and subject bindings."""
    require(
        isinstance(results, list) and len(results) == 1,
        "expected exactly one verified signature",
    )
    verified = results[0]["verificationResult"]
    repository_uri = f"https://github.com/{claim.repository}"
    workflow_uri = f"{repository_uri}/{claim.workflow}@{claim.ref}"
    claims = {
        "issuer": claim.issuer,
        "sourceRepositoryIdentifier": str(repository_id),
        "sourceRepositoryURI": repository_uri,
        "sourceRepositoryDigest": claim.digest,
        "sourceRepositoryRef": claim.ref,
        "sourceRepositoryVisibilityAtSigning": "public",
        "buildSignerURI": workflow_uri,
        "buildSignerDigest": claim.digest,
        "buildConfigURI": workflow_uri,
        "buildConfigDigest": claim.digest,
        "buildTrigger": trigger,
        "runInvocationURI": invocation,
        "runnerEnvironment": "github-hosted",
    }
    cert = verified["signature"]["certificate"]
    require(isinstance(cert, dict), "missing or malformed verified certificate")
    for key, expected in claims.items():
        require(cert.get(key) == expected, f"verified certificate {key} disagrees")
    digest_sha = sha256(subject).hexdigest()
    statement = verified["statement"]
    require(
        statement["predicateType"] == claim.predicate
        and statement["subject"]
        == [{"name": subject_name, "digest": {"sha256": digest_sha}}],
        "verified statement does not name the exact signed candidate subject",
    )
    times = verified["verifiedTimestamps"]
    require(
        isinstance(times, list)
        and times
        and all(timestamp(item["timestamp"]) >= started for item in times),
        "verified transparency or timestamp evidence missing or predates attempt",
    )
    return digest_sha


def _narrowed_selection(report, policy):
    """Return a mapped or checks selection. Missing or full keeps the legacy gate."""

    if "selection" not in report:
        return None
    selection = report["selection"]
    tests = selection.get("tests") if isinstance(selection, dict) else None
    mode = selection.get("mode") if isinstance(selection, dict) else None
    require(
        isinstance(selection, dict)
        and selection.get("schema") in {"aitm.path-selection/v1", SELECTION_SCHEMA}
        and mode in {"full", "mapped", "checks"}
        and isinstance(tests, list)
        and all(isinstance(item, str) and item for item in tests)
        and (bool(tests) if mode == "mapped" else tests == []),
        "candidate path selection is malformed",
    )
    if mode == "full":
        return None
    children = selection.get("children")
    require(
        isinstance(children, dict)
        and set(children) == set(policy["required_children"])
        and all(isinstance(path, str) and path for path in children.values()),
        "candidate path selection is malformed",
    )
    return selection


def report_evidence(
    subject,
    pull,
    selected,
    tree,
    policy,
    controls,
    base_identity,
    expected_selection=None,
    runner_labels=None,
):
    report = decode_json(subject)
    schema = report["schema"]
    require(
        schema in ("aitm.ci-candidate/v2", RUNNER_RECEIPT_SCHEMA),
        "candidate schema disagrees",
    )
    expected = {
        "pr": pull.number,
        "head": pull.head,
        "base": pull.base,
        "tested": pull.merge,
        "tree": tree,
        "run": selected["id"],
        "attempt": selected["run_attempt"],
    }
    for key, value in expected.items():
        require(
            type(report[key]) is type(value) and report[key] == value,
            f"candidate {key} disagrees",
        )
    require(
        report["controls"] == controls,
        "candidate control blobs disagree with tested tree",
    )
    lanes = {name: "success" for name in policy["pr_jobs"]}
    require(report["jobs"] == lanes, "candidate lane outcomes disagree")
    checkouts = {name: pull.merge for name in lanes}
    checkouts.update({"collector": pull.merge, "python-base": pull.base})
    require(report["checkouts"] == checkouts, "candidate checkout evidence disagrees")
    require(
        all(
            report["base_identity"][key] == value
            for key, value in base_identity.items()
        ),
        "trusted base evidence disagrees with authenticated source",
    )
    require(
        isinstance(report["base_identity"]["image"], str)
        and report["base_identity"]["image"]
        and report["base_identity"]["runtime"] == "3.13.9",
        "trusted base runner or runtime evidence missing",
    )
    platform = report["platform"]
    require(isinstance(platform, dict), "candidate platform evidence is malformed")
    if schema == RUNNER_RECEIPT_SCHEMA:
        baseline = report["base_identity"]
        require(
            platform.keys() == {"os", "image", "runtime", "runner"}
            and platform["os"] == "Linux"
            and linux_runner_pair(baseline, platform)
            and runner_labels is not None
            and runner_labels.get("python-base") == [baseline["runner"]]
            and runner_labels.get("python") == [platform["runner"]],
            "required Linux platform evidence disagrees with the authenticated runner labels",
        )
    elif platform.get("os") == "Linux":
        require(
            platform.keys() == {"os", "image", "runtime"}
            and platform["image"] == report["base_identity"]["image"]
            and platform["runtime"] == report["base_identity"]["runtime"],
            "required Linux platform evidence missing",
        )
    else:
        require(
            (platform.get("os"), platform.get("filesystem")) == ("Darwin", "apfs")
            and all(
                isinstance(platform.get(key), str) and platform[key]
                for key in ("image", "xcode")
            ),
            "required Darwin APFS evidence missing",
        )
    require(digest(report["wheel"], 64), "candidate wheel digest missing")
    for key in ("inventory", "source_inventory", "baseline"):
        require(digest(report[key], 64), f"candidate {key} digest missing")
    result = report["result"]
    if expected_selection is not None:
        require(
            report.get("selection") == expected_selection,
            "candidate path selection disagrees with the trusted base and tested tree",
        )
    selection = _narrowed_selection(report, policy)
    if selection is None:
        require(
            result["passed"] is True
            and result["failures"] == []
            and positive(result["tests"])
            and positive(result["baseline_tests"])
            and result["tests"] >= result["baseline_tests"],
            "candidate Python evidence is not passing",
        )
    else:
        require(
            result["passed"] is True
            and result["failures"] == []
            and result["baseline_tests"] == 0
            and (
                positive(result["tests"])
                if selection["mode"] == "mapped"
                else result["tests"] == 0
            ),
            "candidate Python evidence is not passing",
        )
    if selection is not None and selection["schema"] == SELECTION_SCHEMA:
        passed = result.get("executed_test_ids")
        skipped = result.get("skipped_test_ids")
        require(
            all(
                isinstance(nodes, list)
                and all(isinstance(node, str) and node for node in nodes)
                and nodes == sorted(set(nodes))
                for nodes in (passed, skipped)
            )
            and not set(passed).intersection(skipped)
            and result["tests"] == len(passed) + len(skipped)
            and not selected_execution_errors(
                selection, passed, skipped, policy["optional_skips"]
            ),
            "selected test execution evidence is incomplete",
        )
    coverage = result["coverage"]
    require(
        set(coverage) == {"product", "helpers"}, "candidate coverage scope disagrees"
    )
    for scope, counts in coverage.items():
        covered, total = counts["covered_lines"], counts["num_statements"]
        if selection is not None and scope == "product":
            require(
                type(covered) is int and type(total) is int and 0 <= covered <= total,
                "candidate product coverage missing or invalid",
            )
            continue
        require(
            type(covered) is int
            and positive(total)
            and 0 <= covered <= total
            and 100 * covered >= policy["line_floor"] * total,
            f"candidate {scope} coverage missing, invalid or below 90%",
        )
    children = report["children"]
    if selection is None:
        expected_children = set(policy["required_children"])
    else:
        selected_tests = set(selection["tests"])
        expected_children = {
            label
            for label, path in selection["children"].items()
            if path in selected_tests
        }
    require(
        len(children) == len(expected_children)
        and {item["label"] for item in children} == expected_children
        and len({item["pid"] for item in children}) == len(children)
        and all(
            positive(item["pid"])
            and type(item["returncode"]) is int
            and item["returncode"] == 0
            and positive(item["covered_lines"])
            for item in children
        ),
        "required child evidence is incomplete",
    )
    return coverage


def verify_pr(
    github,
    number,
    target,
    checkout,
    *,
    reviewed_tree=None,
    attestor: AttestationVerifier | None = None,
):
    """Return a dated receipt or raise Hold without changing GitHub state."""
    require(
        positive(number) and branch_name(target), "invalid PR number or declared target"
    )
    require(
        reviewed_tree is None or digest(reviewed_tree), "invalid reviewed tree digest"
    )
    try:
        pull = live_pull(github, number, target)
        require(
            checkout == pull.base, "trusted checkout is not the current live target"
        )
        workflow = canonical_workflow(github)
        selected = newest_run(github, pull, workflow)
        _, started, suite = read_attempt(github, pull, workflow, selected)
        tested = commit(github, pull.merge)
        require(
            [entry["sha"] for entry in tested["parents"]] == [pull.base, pull.head],
            "tested merge has incorrect ordered base/head parents",
        )
        tree = tested["tree"]["sha"]
        policy, controls, base_identity, expected_selection = verify_controls(
            github, pull, tree, reviewed_tree
        )
        jobs, runner_labels = verify_jobs(
            github,
            pull,
            selected,
            started,
            suite,
            set(policy["pr_jobs"]) | FIXED_JOBS,
        )
        artifact, subject, bundle = attempt_archive(
            github, pull, selected, expected_selection
        )
        invocation, subject_digest = verify_certificate(
            github,
            pull,
            selected,
            started,
            subject,
            bundle,
            GhAttestation() if attestor is None else attestor,
        )
        coverage = report_evidence(
            subject,
            pull,
            selected,
            tree,
            policy,
            controls,
            base_identity,
            expected_selection,
            runner_labels,
        )
        require(
            live_pull(github, number, target) == pull
            and canonical_workflow(github) == workflow
            and newest_run(github, pull, workflow) == selected,
            "live candidate or canonical attempt changed during verification",
        )
    except Hold:
        raise
    except (KeyError, TypeError, ValueError, IndexError):
        raise Hold(
            "malformed or incomplete GitHub or signed candidate evidence"
        ) from None
    return {
        "status": "pass",
        "verified_at": datetime.now(timezone.utc).isoformat(),
        "repository": github.repo,
        "repository_id": pull.repository_id,
        "pr": number,
        "target": target,
        "head": pull.head,
        "base": pull.base,
        "tested": pull.merge,
        "tree": tree,
        "workflow_id": workflow,
        "run_id": selected["id"],
        "run_attempt": selected["run_attempt"],
        "run": invocation,
        "artifact_id": artifact["id"],
        "archive_digest": artifact["digest"],
        "subject_digest": subject_digest,
        "jobs": jobs,
        "controls": controls,
        "reviewed_tree": reviewed_tree,
        "coverage": coverage,
    }


def checked_out_base(root, executable):
    try:
        git = TrustedGit(root)
        require(not git.status(), "use a clean trusted target checkout")
        head = git.head()
        entries = git.entries(head, VERIFIER, maximum=4096)
        require(
            executable == root / VERIFIER
            and not executable.is_symlink()
            and len(entries) == 1
            and entries[0].path == VERIFIER.encode()
            and entries[0].mode in {"100644", "100755"}
            and entries[0].kind == "blob",
            "run the delivered verifier from the trusted checkout",
        )
        require(
            git.hash_file(executable) == entries[0].object_id,
            "executing verifier bytes disagree with trusted HEAD",
        )
    except TrustedGitError as error:
        raise Hold(str(error)) from None
    return head


class _ReceiptFilesystem:
    def write(self, path: Path, text: str) -> None:
        path.write_text(text, encoding="utf-8")


_RECEIPT_FILESYSTEM = _ReceiptFilesystem()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--pr", required=True, type=int)
    parser.add_argument("--target", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument(
        "--reviewed-tree",
        help="exact independently reviewed tree with owner disposition",
    )
    parser.add_argument(
        "--hosted-job-timing",
        action="store_true",
        help="include independently read GitHub Actions and check-run intervals",
    )
    args = parser.parse_args(argv)
    try:
        github = EvidenceGitHub(args.repo)
        executable = Path(__file__).absolute()
        checkout = checked_out_base(executable.parents[2], executable)
        receipt = verify_pr(
            github,
            args.pr,
            args.target,
            checkout,
            reviewed_tree=args.reviewed_tree,
        )
        if args.hosted_job_timing:
            receipt["hosted_job_intervals"] = observe_hosted_job_intervals(
                github, receipt
            )
    except Hold as exc:
        receipt = {
            "status": "hold",
            "verified_at": datetime.now(timezone.utc).isoformat(),
            "reason": str(exc),
        }
    _RECEIPT_FILESYSTEM.write(
        args.output, json.dumps(receipt, sort_keys=True, indent=2) + "\n"
    )
    print(json.dumps(receipt, sort_keys=True))
    return 0 if receipt["status"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
