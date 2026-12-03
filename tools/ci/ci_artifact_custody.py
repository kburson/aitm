"""Pinned CI entry point for repository-bound GitHub Actions custody reads."""

import argparse
import hashlib
import json
import os
import re
import sys
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from types import ModuleType
from typing import Protocol

_SHA256 = re.compile(r"[0-9a-f]{64}")
_OID = re.compile(r"[0-9a-f]{40}")
_STAMP = re.compile(r"pr-([1-9][0-9]*)-full-v2-([0-9a-f]{40})(?:-[0-9a-f]{64}){2}")
_WORKFLOW = ".github/workflows/ci.yml"
_LANES = {"base", "python", "collector"}
_MAX_COLLECTOR = 2**21


class CustodyError(ValueError):
    """Required custody inputs or provider evidence could not be verified."""


class ActionsTransport(Protocol):
    def rest(self, endpoint: str, *, max_body: int | None = None) -> bytes: ...

    def rest_pages(
        self, endpoint: str, *, repository_id: int
    ) -> tuple[object, ...]: ...


def _positive(value):
    return type(value) is int and value > 0


def _matches_id(value, expected: int) -> bool:
    return _positive(value) and value == expected


@dataclass(frozen=True)
class Attempt:
    run: int
    number: int

    def __post_init__(self):
        if not _positive(self.run) or not _positive(self.number):
            raise CustodyError("invalid Actions run or attempt")

    @property
    def route(self):
        return f"actions/runs/{self.run}/attempts/{self.number}"


@dataclass(frozen=True)
class Artifact:
    id: int
    digest: str
    size: int


class ActionsReads:
    """Fixed read routes and provider identities for an authorized repository."""

    def __init__(self, transport: ActionsTransport, repository_id: int):
        if not _positive(repository_id):
            raise CustodyError("invalid GitHub repository ID")
        self._transport = transport
        self.repository_id = repository_id

    def _document(self, route):
        try:
            data = json.loads(self._transport.rest(route))
        except (RuntimeError, ValueError):
            raise CustodyError("Actions document unavailable") from None
        if not isinstance(data, dict):
            raise CustodyError("invalid Actions document")
        return data

    def authorize(
        self, attempt: Attempt, lane: str, artifact_id: int, digest: str
    ) -> Artifact:
        pin = digest.removeprefix("sha256:") if isinstance(digest, str) else ""
        if (
            not _positive(artifact_id)
            or lane not in _LANES
            or _SHA256.fullmatch(pin) is None
        ):
            raise CustodyError("invalid artifact receipt")
        data = self._document(f"actions/artifacts/{artifact_id}")
        link, size = data.get("workflow_run"), data.get("size_in_bytes")
        if (
            not _matches_id(data.get("id"), artifact_id)
            or not isinstance(link, dict)
            or not _matches_id(link.get("id"), attempt.run)
            or not _matches_id(link.get("repository_id"), self.repository_id)
            or not _matches_id(link.get("head_repository_id"), self.repository_id)
            or data.get("name") != f"aitm-ci-{lane}-a{attempt.number}"
            or data.get("digest") != f"sha256:{pin}"
            or data.get("expired") is not False
            or not _positive(size)
            or (lane == "collector" and size > _MAX_COLLECTOR)
        ):
            raise CustodyError("artifact metadata disagrees with the receipt")
        return Artifact(artifact_id, pin, size)

    def archive(
        self, attempt: Attempt, lane: str, artifact_id: int, digest: str
    ) -> bytes:
        artifact = self.authorize(attempt, lane, artifact_id, digest)
        try:
            raw = self._transport.rest(
                f"actions/artifacts/{artifact.id}/zip", max_body=artifact.size
            )
        except RuntimeError:
            raise CustodyError("Actions artifact archive unavailable") from None
        if (
            len(raw) != artifact.size
            or hashlib.sha256(raw).hexdigest() != artifact.digest
        ):
            raise CustodyError(
                "artifact archive size or digest disagrees with the receipt"
            )
        return raw

    def attempt(self, attempt: Attempt) -> dict:
        data = self._document(attempt.route)
        if not _matches_id(data.get("id"), attempt.run) or not _matches_id(
            data.get("run_attempt"), attempt.number
        ):
            raise CustodyError("provider run disagrees with the requested attempt")
        return data

    def jobs(self, attempt: Attempt) -> tuple[dict, ...]:
        try:
            pages = self._transport.rest_pages(
                f"{attempt.route}/jobs?per_page=100", repository_id=self.repository_id
            )
        except (RuntimeError, ValueError):
            raise CustodyError("Actions attempt jobs unavailable") from None
        if (
            not pages
            or not all(isinstance(page, dict) for page in pages)
            or type(count := pages[0].get("total_count")) is not int
            or any(
                type(page.get("total_count")) is not int
                or page["total_count"] != count
                or not isinstance(page.get("jobs"), list)
                for page in pages
            )
        ):
            raise CustodyError("invalid Actions job pages")
        jobs = tuple(job for page in pages for job in page["jobs"])
        if len(jobs) != count or any(
            not isinstance(job, dict)
            or not _matches_id(job.get("run_id"), attempt.run)
            or not _matches_id(job.get("run_attempt"), attempt.number)
            for job in jobs
        ):
            raise CustodyError("provider jobs disagree with the requested attempt")
        return jobs

    def stamp_candidates(self, key: str) -> tuple[int, ...]:
        if _STAMP.fullmatch(key) is None:
            raise CustodyError("invalid full-suite stamp key")
        data = self._document(f"actions/artifacts?name={key}&per_page=20")
        artifacts = data.get("artifacts")
        if not isinstance(artifacts, list):
            raise CustodyError("invalid full-suite stamp inventory")
        seen = {}
        for artifact in artifacts:
            if not isinstance(artifact, dict):
                raise CustodyError("invalid full-suite stamp artifact")
            run = artifact.get("workflow_run")
            if (
                isinstance(run, dict)
                and artifact.get("name") == key
                and artifact.get("expired") is False
                and _matches_id(run.get("repository_id"), self.repository_id)
                and _matches_id(run.get("head_repository_id"), self.repository_id)
                and _positive(run.get("id"))
            ):
                seen[run["id"]] = None
        return tuple(seen)

    def prior_run(self, run: int) -> dict:
        if not _positive(run):
            raise CustodyError("invalid Actions run")
        data = self._document(f"actions/runs/{run}")
        if not _matches_id(data.get("id"), run) or not _positive(
            data.get("run_attempt")
        ):
            raise CustodyError("provider run disagrees with the requested run")
        return data

    def workflow_blob(self, head: str) -> str:
        if not isinstance(head, str) or _OID.fullmatch(head) is None:
            raise CustodyError("invalid prior workflow revision")
        value = self._document(f"contents/{_WORKFLOW}?ref={head}").get("sha")
        if not isinstance(value, str) or _OID.fullmatch(value) is None:
            raise CustodyError("invalid prior workflow blob")
        return value


def _timestamp(value):
    if not isinstance(value, str) or not value.endswith("Z"):
        raise CustodyError("invalid provider timing")
    return datetime.fromisoformat(value)


def provider_timing(reads: ActionsReads, attempt: Attempt) -> dict:
    run = reads.attempt(attempt)
    jobs = [job for job in reads.jobs(attempt) if job.get("name") == "python"]
    if len(jobs) != 1:
        raise CustodyError("ambiguous Python lane")
    job = jobs[0]
    try:
        start = _timestamp(job["started_at"])
        duration = (_timestamp(job["completed_at"]) - start).total_seconds()
        queue = (
            (start - _timestamp(run["created_at"])).total_seconds()
            if attempt.number == 1
            else None
        )
    except (KeyError, ValueError):
        raise CustodyError("invalid provider timing") from None
    return {"hosted_seconds": duration, "queue": queue}


def _successful_step(jobs, name, step):
    return any(
        job.get("name") == name
        and job.get("conclusion") == "success"
        and any(
            value.get("name") == step and value.get("conclusion") == "success"
            for value in job.get("steps", ())
        )
        for job in jobs
    )


def restored_stamp(
    reads: ActionsReads,
    *,
    key: str,
    current_run: int,
    pull: int,
    base: str,
    target: str,
    branch: str,
    workflow: str,
) -> Attempt | None:
    match = _STAMP.fullmatch(key)
    if (
        match is None
        or not _matches_id(pull, int(match[1]))
        or match[2] != base
        or not _positive(current_run)
        or _OID.fullmatch(workflow) is None
    ):
        raise CustodyError("invalid full-suite stamp coordinates")
    try:
        candidates = reads.stamp_candidates(key)
    except CustodyError:
        return None
    for run_id in candidates:
        if run_id == current_run:
            continue
        try:
            run = reads.prior_run(run_id)
            repo = reads.repository_id
            if (
                run["path"] != _WORKFLOW
                or run["event"] != "pull_request"
                or run["status"] != "completed"
                or run["conclusion"] != "success"
                or not _matches_id(run["repository"]["id"], repo)
                or not _matches_id(run["head_repository"]["id"], repo)
                or not any(
                    _matches_id(link["number"], pull)
                    and link["base"]["sha"] == base
                    and link["base"]["ref"] == target
                    and link["head"]["ref"] == branch
                    and _matches_id(link["head"]["repo"]["id"], repo)
                    and _matches_id(link["base"]["repo"]["id"], repo)
                    for link in run["pull_requests"]
                )
                or reads.workflow_blob(run["head_sha"]) != workflow
            ):
                continue
            attempt = Attempt(run_id, run["run_attempt"])
            jobs = reads.jobs(attempt)
            if _successful_step(
                jobs, "aitm-ci", "Publish the full-suite stamp"
            ) and _successful_step(
                jobs, "python", "Run the full suite once for this selection"
            ):
                return attempt
        except (CustodyError, KeyError, TypeError, AttributeError):
            continue
    return None


def pinned_transport(path: Path, digest: str) -> ModuleType:
    """Load the exact pinned transport bytes without consulting an import path."""
    if _SHA256.fullmatch(digest) is None:
        raise CustodyError("missing or invalid trusted transport pin")
    try:
        if path.is_symlink() or not path.is_file():
            raise OSError("expected a regular transport file")
        with path.open("rb") as input_file:
            raw = input_file.read((1 << 20) + 1)
        if len(raw) > 1 << 20:
            raise OSError("transport source exceeds size limit")
    except OSError:
        raise CustodyError("pinned transport is unavailable") from None
    if hashlib.sha256(raw).hexdigest() != digest:
        raise CustodyError("trusted transport pin disagrees")
    module = ModuleType("_aitm_pinned_github_transport")
    module.__file__ = str(path)
    exec(compile(raw, str(path), "exec"), module.__dict__)
    return module


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transport-sha256", required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    authorize = commands.add_parser("authorize")
    authorize.add_argument("lane", choices=sorted(_LANES))
    authorize.add_argument("id", type=int)
    authorize.add_argument("digest")
    commands.add_parser("timing")
    stamp = commands.add_parser("restore-stamp")
    stamp.add_argument("key")
    stamp.add_argument("pull", type=int)
    stamp.add_argument("base")
    stamp.add_argument("target")
    stamp.add_argument("branch")
    stamp.add_argument("workflow")
    args = parser.parse_args(argv)
    try:
        transport = pinned_transport(
            Path(__file__).with_name("github_transport.py"), args.transport_sha256
        )
        repository_id = int(os.environ["GITHUB_REPOSITORY_ID"])
        reads = ActionsReads(
            transport.GhTransport(
                "/usr/bin/gh",
                os.environ["GITHUB_REPOSITORY"],
                os.environ["GH_TOKEN"],
                repository_id=repository_id,
            ),
            repository_id,
        )
        attempt = Attempt(
            int(os.environ["GITHUB_RUN_ID"]), int(os.environ["GITHUB_RUN_ATTEMPT"])
        )
        if args.command == "authorize":
            result = asdict(reads.authorize(attempt, args.lane, args.id, args.digest))
        elif args.command == "timing":
            result = provider_timing(reads, attempt)
        else:
            restored = restored_stamp(
                reads,
                key=args.key,
                current_run=attempt.run,
                pull=args.pull,
                base=args.base,
                target=args.target,
                branch=args.branch,
                workflow=args.workflow,
            )
            result = {"hit": restored is not None}
            if restored is not None:
                result.update(run=restored.run, attempt=restored.number)
        print(json.dumps(result, sort_keys=True))
    except (KeyError, ValueError):
        print("GitHub Actions custody could not be verified.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    if not sys.flags.isolated:
        raise SystemExit("run this trusted entry point with Python -I")
    raise SystemExit(main())
