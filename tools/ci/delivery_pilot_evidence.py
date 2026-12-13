"""Read authenticated GitHub evidence for the enrolled #1148 delivery pilot."""

import json
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from hashlib import sha256

from verify_pr import (
    ISSUER,
    MAX_ARCHIVE,
    PREDICATE,
    AttestationClaim,
    AttestationVerifier,
    EvidenceGitHub,
    GhAttestation,
    Hold,
    branch_name,
    check_ref,
    digest,
    positive,
    read_evidence_archive,
    regular_blob,
    require,
    successful,
    timestamp,
    verify_attestation_result,
)

WORKFLOW_PATH = ".github/workflows/delivery-pilot.yml"
JOB_NAME = "pilot"
RUNNER_LABEL = "ubuntu-24.04"
EVENT = "workflow_dispatch"
TITLE_PREFIX = "AITM #1148 dispatch "
SUBJECT_NAME = "pilot-result.json"
ARTIFACT_NAME = "aitm-delivery-pilot-a1"
RESULT_SCHEMA = "aitm.delivery-pilot-result/v1"


@dataclass(frozen=True)
class PilotClaim:
    repository_id: int
    workflow_id: int
    ref: str
    candidate: str
    tree: str
    workflow_blob: str
    workflow_sha256: str
    actor_id: int

    @property
    def branch(self) -> str:
        return self.ref.removeprefix("refs/heads/")

    def __post_init__(self):
        require(
            isinstance(self.ref, str)
            and self.ref.startswith("refs/heads/")
            and branch_name(self.branch)
            and all(
                positive(n)
                for n in (self.repository_id, self.workflow_id, self.actor_id)
            )
            and all(
                digest(oid) for oid in (self.candidate, self.tree, self.workflow_blob)
            )
            and digest(self.workflow_sha256, 64),
            "invalid enrolled pilot coordinates",
        )


def _verify_workflow_bytes(github, claim, tree):
    workflow_blob = regular_blob(github.git_tree_entries(tree), WORKFLOW_PATH)
    require(
        workflow_blob == claim.workflow_blob
        and sha256(github.git_blob(workflow_blob)).hexdigest() == claim.workflow_sha256,
        "authenticated workflow definition differs from the reviewed bytes",
    )


def _verify_candidate_source(github, claim):
    tree = github.git_commit(claim.candidate)["tree"]["sha"]
    require(tree == claim.tree, "authenticated candidate tree differs from the claim")
    _verify_workflow_bytes(github, claim, tree)


def validate_pilot_workflow(github: EvidenceGitHub, enrollment) -> str:
    """Bind prospective enrollment to the authenticated default workflow bytes."""
    try:
        repo = github.repository()
        require(
            repo["id"] == enrollment.repository_id and repo["full_name"] == github.repo,
            "authenticated pilot repository disagrees",
        )
        workflow = github.document(f"actions/workflows/{enrollment.workflow_id}")
        require(
            workflow["id"] == enrollment.workflow_id
            and workflow["path"] == WORKFLOW_PATH
            and workflow["state"] == "active",
            "enrolled pilot workflow is unavailable",
        )
        require(branch_name(repo["default_branch"]), "invalid default branch")
        default_ref = f"refs/heads/{repo['default_branch']}"
        default = github.git_ref(default_ref)
        require(
            default["ref"] == default_ref
            and default["object"]["type"] == "commit"
            and digest(default["object"]["sha"]),
            "default branch does not resolve to a commit",
        )
        default_commit = default["object"]["sha"]
        default_tree = github.git_commit(default_commit)["tree"]["sha"]
        _verify_workflow_bytes(github, enrollment, default_tree)
        return default_commit
    except Hold:
        raise
    except (KeyError, IndexError, TypeError, ValueError):
        raise Hold("malformed or incomplete default pilot workflow evidence") from None


def validate_pilot_ref(github: EvidenceGitHub, claim: PilotClaim) -> None:
    """Require the reviewed workflow on the default branch and enrolled ref."""
    try:
        if validate_pilot_workflow(github, claim) != claim.candidate:
            _verify_candidate_source(github, claim)
        else:
            require(
                github.git_commit(claim.candidate)["tree"]["sha"] == claim.tree,
                "authenticated candidate tree differs from the claim",
            )
        check_ref(github, claim.ref, claim.candidate, "pilot dispatch ref")
    except Hold:
        raise
    except (KeyError, IndexError, TypeError, ValueError):
        raise Hold("malformed or incomplete pilot ref evidence") from None


def _canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), allow_nan=False
    ).encode()


def _record_digest(value):
    return sha256(_canonical(value)).hexdigest()


def _instant(value):
    instant = value if isinstance(value, datetime) else timestamp(value)
    require(instant.utcoffset() == timedelta(0), "pilot evidence timestamp is not UTC")
    return instant.replace(tzinfo=timezone.utc)


def _window(sent_at, observed_at):
    sent, observed = _instant(sent_at), _instant(observed_at)
    require(sent <= observed, "pilot evidence read predates dispatch intent")
    # GitHub truncates run creation and start to seconds. The commitment,
    # full title and attestation supply identity within the boundary second.
    return sent.replace(microsecond=0), observed


def _run_link(github, run_id):
    return f"{github.url}/actions/runs/{run_id}"


def _run_scope(github, claim, record):
    run_id = record["id"]
    require(
        positive(run_id)
        and record["workflow_id"] == claim.workflow_id
        and record["path"] == WORKFLOW_PATH
        and record["event"] == EVENT
        and record["head_sha"] == claim.candidate
        and record["repository"]["id"] == claim.repository_id
        and record["head_repository"]["id"] == claim.repository_id
        and record["repository"]["full_name"] == github.repo
        and record["head_repository"]["full_name"] == github.repo
        and record["html_url"] == _run_link(github, run_id)
        and record["url"]
        == f"https://api.github.com/repos/{github.repo}/actions/runs/{run_id}"
        and isinstance(record["display_title"], str),
        "authenticated pilot run is outside the enrolled scope",
    )


def _unique_run(github, claim, title, lower, upper, acknowledged_run_id):
    def provider_time(value):
        return value.isoformat(timespec="seconds").replace("+00:00", "Z")

    runs = github.workflow_runs(
        claim.workflow_id,
        claim.repository_id,
        event=EVENT,
        head_sha=claim.candidate,
        created=f"{provider_time(lower)}..{provider_time(upper)}",
    )
    require(len(runs) < 1000, "pilot run search reached the provider limit")
    require(
        len({record["id"] for record in runs}) == len(runs), "duplicate pilot run ID"
    )
    matching = []
    for record in runs:
        _run_scope(github, claim, record)
        require(
            lower <= _instant(record["created_at"]) <= upper,
            "pilot run inventory disagrees with its time filter",
        )
        if record["display_title"] == title:
            matching.append(record)
    require(len(matching) == 1, "pilot inventory must contain one exact title match")
    selected = matching[0]
    require(
        acknowledged_run_id is None or selected["id"] == acknowledged_run_id,
        "acknowledged run differs from the authenticated pilot run",
    )
    return selected


def _read_attempt(github, claim, selected, lower, upper):
    run_id, suite_id = selected["id"], selected["check_suite_id"]
    attempt = github.attempt(run_id, 1)
    _run_scope(github, claim, attempt)
    require(
        selected["run_attempt"] == attempt["run_attempt"] == 1
        and successful(selected)
        and successful(attempt)
        and attempt["id"] == run_id
        and positive(suite_id)
        and attempt["check_suite_id"] == suite_id
        and selected["display_title"] == attempt["display_title"]
        and selected["head_branch"] == attempt["head_branch"] == claim.branch
        and selected["actor"]["id"] == attempt["actor"]["id"] == claim.actor_id,
        "authenticated pilot attempt 1 identity or outcome disagrees",
    )
    created = _instant(selected["created_at"])
    attempt_created = _instant(attempt["created_at"])
    started = _instant(attempt["run_started_at"])
    updated = _instant(attempt["updated_at"])
    require(
        lower <= created <= started <= updated <= upper
        and _instant(selected["run_started_at"]) == started
        and created <= attempt_created <= min(created + timedelta(seconds=1), updated),
        "authenticated pilot attempt 1 time window disagrees",
    )
    return attempt, started, updated


def _read_job(github, claim, attempt, started, updated):
    number, suite_id = attempt["id"], attempt["check_suite_id"]
    suite = github.check_suite(suite_id)
    app = suite["app"]
    require(
        suite["id"] == suite_id
        and app["slug"] == "github-actions"
        and positive(app["id"])
        and suite["head_sha"] == claim.candidate
        and successful(suite),
        "authenticated pilot check suite disagrees",
    )
    jobs = github.attempt_jobs(number, 1, claim.repository_id)
    require(len(jobs) == 1, "expected one required pilot job")
    job = jobs[0]
    job_id = job["id"]
    require(positive(job_id), "invalid pilot job ID")
    check = github.check_run(job_id)
    start, end = _instant(job["started_at"]), _instant(job["completed_at"])
    require(
        job["name"] == check["name"] == JOB_NAME
        and check["id"] == job_id
        and job["run_id"] == number
        and job["run_attempt"] == 1
        and job["labels"] == [RUNNER_LABEL]
        and job["head_sha"] == check["head_sha"] == claim.candidate
        and check["check_suite"]["id"] == suite_id
        and check["app"]["id"] == app["id"]
        and check["app"]["slug"] == "github-actions"
        and successful(job)
        and successful(check)
        and started <= start <= end <= updated
        and (start, end)
        == (_instant(check["started_at"]), _instant(check["completed_at"])),
        "authenticated pilot job and check run identity or timing disagrees",
    )
    return {
        "job": job_id,
        "name": JOB_NAME,
        "started_at": start.isoformat(),
        "completed_at": end.isoformat(),
        "jobs_endpoint": f"actions/runs/{number}/attempts/1/jobs?per_page=100",
        "check_endpoint": f"check-runs/{job_id}",
        "jobs_record_sha256": _record_digest(job),
        "check_record_sha256": _record_digest(check),
    }


def _read_archive(github, claim, attempt, job):
    run_id = attempt["id"]
    artifacts = github.run_artifacts(run_id, claim.repository_id)
    require(
        len({item["id"] for item in artifacts})
        == len({item["name"] for item in artifacts})
        == len(artifacts),
        "duplicate pilot artifact ID or name",
    )
    matching = [item for item in artifacts if item["name"] == ARTIFACT_NAME]
    require(len(matching) == 1, "expected one pilot attempt 1 artifact")
    artifact = matching[0]
    link = artifact["workflow_run"]
    require(
        positive(artifact["id"])
        and artifact["expired"] is False
        and link["id"] == run_id
        and link["head_sha"] == claim.candidate
        and link["head_branch"] == claim.branch
        and link["repository_id"] == link["head_repository_id"] == claim.repository_id
        and _instant(job["started_at"])
        <= _instant(artifact["created_at"])
        <= _instant(job["completed_at"])
        and re.fullmatch(r"sha256:[0-9a-f]{64}", artifact["digest"])
        and positive(artifact["size_in_bytes"])
        and artifact["size_in_bytes"] <= MAX_ARCHIVE,
        "pilot artifact custody, digest or creation time disagrees",
    )
    raw = github.artifact_archive(artifact["id"], MAX_ARCHIVE)
    archive_digest = sha256(raw).hexdigest()
    require(
        len(raw) == artifact["size_in_bytes"]
        and artifact["digest"] == f"sha256:{archive_digest}",
        "downloaded pilot archive size or digest disagrees",
    )
    subject, bundle = read_evidence_archive(raw, subject_name=SUBJECT_NAME)
    return artifact["id"], archive_digest, subject, bundle


def _verify_attestation(github, claim, run_id, started, subject, bundle, attestor):
    invocation = f"{_run_link(github, run_id)}/attempts/1"
    criteria = AttestationClaim(
        github.repo, WORKFLOW_PATH, ISSUER, PREDICATE, claim.ref, claim.candidate
    )
    subject_sha256 = verify_attestation_result(
        attestor.verify(subject, bundle, criteria),
        subject,
        started,
        criteria,
        repository_id=claim.repository_id,
        invocation=invocation,
        trigger=EVENT,
        subject_name=SUBJECT_NAME,
    )
    # Resolve the workflow definition only after the checked certificate has
    # established the source and config identity for this particular execution.
    _verify_candidate_source(github, claim)
    return invocation, subject_sha256


def read_pilot_evidence(
    github: EvidenceGitHub,
    claim: PilotClaim,
    dispatch_value: str,
    *,
    sent_at: str | datetime,
    acknowledged_run_id: int | None = None,
    observed_at: str | datetime | None = None,
    attestor: AttestationVerifier | None = None,
) -> dict:
    """Qualify the successful first attempt and retain only its source metadata."""
    try:
        require(digest(dispatch_value, 64), "invalid retained pilot dispatch value")
        require(
            acknowledged_run_id is None or positive(acknowledged_run_id),
            "invalid acknowledged pilot run ID",
        )
        lower, upper = _window(
            sent_at, datetime.now(timezone.utc) if observed_at is None else observed_at
        )
        title = TITLE_PREFIX + dispatch_value
        selected = _unique_run(github, claim, title, lower, upper, acknowledged_run_id)
        attempt, started, updated = _read_attempt(github, claim, selected, lower, upper)
        run_id = attempt["id"]
        job = _read_job(github, claim, attempt, started, updated)
        artifact, archive_digest, subject, bundle = _read_archive(
            github, claim, attempt, job
        )
        invocation, subject_digest = _verify_attestation(
            github,
            claim,
            run_id,
            started,
            subject,
            bundle,
            GhAttestation() if attestor is None else attestor,
        )
        require(
            subject
            == _canonical(
                {
                    "schema": RESULT_SCHEMA,
                    "dispatch_value": dispatch_value,
                    "run_id": run_id,
                    "run_attempt": 1,
                    "candidate": claim.candidate,
                    "tree": claim.tree,
                    "validation": "success",
                }
            ),
            "signed subject differs from the exact pilot result",
        )
        _, latest = _window(
            sent_at, datetime.now(timezone.utc) if observed_at is None else observed_at
        )
        current = _unique_run(github, claim, title, lower, latest, acknowledged_run_id)
        require(current == selected, "pilot run changed during evidence readback")
        return {
            "run_id": run_id,
            "run_attempt": 1,
            "check_suite_id": attempt["check_suite_id"],
            "artifact_id": artifact,
            "archive_sha256": archive_digest,
            "subject_sha256": subject_digest,
            "bundle_sha256": sha256(bundle).hexdigest(),
            "invocation": invocation,
            "run_url": _run_link(github, run_id),
            "attempt_record_sha256": _record_digest(attempt),
            "started_at": started.isoformat(),
            "job": job,
        }
    except Hold:
        raise
    except (KeyError, IndexError, TypeError, ValueError):
        raise Hold("malformed or incomplete pilot evidence") from None
