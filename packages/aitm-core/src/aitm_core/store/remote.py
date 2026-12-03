"""Observe exact remote refs, fetch private candidates, and push with a lease."""

import os
import re
from dataclasses import dataclass
from enum import StrEnum

from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.objects import GitCommandError, Repository

_CANDIDATE = re.compile(r"refs/aitm/candidates/[A-Za-z0-9][A-Za-z0-9-]*")
_SIMPLE_ROUTE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")


class RemoteRefFailure(StrEnum):
    ROUTE_UNAVAILABLE = "route-unavailable"
    MISSING = "missing"
    UNAVAILABLE = "unavailable"
    INVALID = "invalid"


class LeasedPushStatus(StrEnum):
    ACKNOWLEDGED = "acknowledged"
    REJECTED = "rejected"
    UNCONFIRMED = "unconfirmed"


@dataclass(frozen=True, slots=True)
class ExactRemoteRef:
    endpoint: str
    target: str
    revision: str


def read_direct_ref(repository: Repository, name: str) -> str | None:
    symbolic = repository._run("symbolic-ref", "-q", name)
    if symbolic.returncode == 0:
        raise ValidationRejected(f"refresh ref must be direct: {name}")
    if symbolic.returncode != 1:
        raise GitCommandError("symbolic-ref", symbolic.stderr)
    result = repository._run("rev-parse", "--verify", "--quiet", name)
    if result.returncode == 1:
        return None
    if result.returncode:
        raise GitCommandError("rev-parse", result.stderr)
    return repository._oid(result.stdout.strip().decode("ascii"))


def _read_fetched_candidate(repository: Repository, name: str) -> str | None:
    result = repository._run(
        "for-each-ref",
        "--count=1",
        "--format=%(refname)%00%(objectname)%00%(symref)",
        "--",
        name,
    )
    if result.returncode:
        raise GitCommandError("for-each-ref", result.stderr)
    if not result.stdout:
        # A dangling symbolic ref may be omitted by enumeration.
        return read_direct_ref(repository, name)
    try:
        record = result.stdout.removesuffix(b"\n")
        if not result.stdout.endswith(b"\n") or b"\n" in record:
            raise ValueError
        ref, oid, symbolic = record.split(b"\0")
        revision = repository._oid(oid.decode("ascii"))
    except ValueError as error:
        raise GitCommandError(
            "for-each-ref", b"invalid exact ref observation"
        ) from error
    expected = name.encode("ascii")
    if ref == expected:
        if symbolic:
            raise ValidationRejected(f"refresh ref must be direct: {name}")
        return revision
    if ref.startswith(expected + b"/"):
        # A pattern can match a child when the exact ref does not exist.
        return read_direct_ref(repository, name)
    raise GitCommandError("for-each-ref", b"invalid exact ref observation")


@dataclass(frozen=True, slots=True)
class GitRemoteAdapter:
    repository: Repository

    def observe_ref(self, route: str, target: str) -> ExactRemoteRef | RemoteRefFailure:
        repository = self.repository
        # This restricted alphabet always forms a valid single ref component.
        if not _SIMPLE_ROUTE.fullmatch(route):
            repository._git("check-ref-format", f"refs/remotes/{route}/HEAD")
        if (
            target != repository.ref
        ):  # Repository already validated its branch with Git.
            repository._git("check-ref-format", target)
        endpoint = repository._run("remote", "get-url", "--", route)
        if endpoint.returncode:
            return RemoteRefFailure.ROUTE_UNAVAILABLE
        raw_url = endpoint.stdout.removesuffix(b"\n")
        if not raw_url or any(
            delimiter in raw_url for delimiter in (b"\0", b"\n", b"\r")
        ):
            return RemoteRefFailure.ROUTE_UNAVAILABLE
        return self.readback(os.fsdecode(raw_url), target)

    def readback(self, endpoint: str, target: str) -> ExactRemoteRef | RemoteRefFailure:
        observation = self.repository._run(
            "ls-remote", "--refs", "--exit-code", "--", endpoint, target
        )
        if observation.returncode == 2:
            return RemoteRefFailure.MISSING
        if observation.returncode:
            return RemoteRefFailure.UNAVAILABLE
        try:
            (line,) = observation.stdout.decode("utf-8").splitlines()
            revision, witnessed_ref = line.split("\t")
            if witnessed_ref != target:
                return RemoteRefFailure.INVALID
            self.repository._oid(revision)
        except ValueError:
            return RemoteRefFailure.INVALID
        return ExactRemoteRef(endpoint, target, revision)

    def push_with_lease(
        self, route: str, tip: str, expected: str | None
    ) -> LeasedPushStatus:
        endpoint = os.fsdecode(
            self.repository._git("remote", "get-url", "--", route).removesuffix(b"\n")
        )
        return self.push_literal(endpoint, tip, expected)

    def push_literal(
        self, endpoint: str, tip: str, expected: str | None
    ) -> LeasedPushStatus:
        """Attempt one exact branch update. Only readback confirms publication."""
        repository = self.repository
        ref = repository.ref
        tip = repository._oid(tip)
        lease = "" if expected is None else repository._oid(expected)
        result = repository._run(
            "push",
            "--porcelain",
            f"--force-with-lease={ref}:{lease}",
            "--",
            endpoint,
            f"{tip}:{ref}",
        )
        target = os.fsencode(ref)
        statuses = []
        for line in result.stdout.splitlines():
            fields = line.split(b"\t", 2)
            if len(fields) == 3 and fields[1].partition(b":")[2] == target:
                statuses.append(fields[0])
        if result.returncode == 0 and statuses in ([b" "], [b"="], [b"*"]):
            return LeasedPushStatus.ACKNOWLEDGED
        if result.returncode != 0 and statuses == [b"!"]:
            return LeasedPushStatus.REJECTED
        return LeasedPushStatus.UNCONFIRMED

    def fetch_candidate(self, observation: ExactRemoteRef, candidate_ref: str) -> bool:
        repository = self.repository
        if not _CANDIDATE.fullmatch(candidate_ref):
            raise ValueError("expected a private refresh candidate ref")
        revision = repository._oid(observation.revision)
        fetched = repository._run(
            "-c",
            "fetch.prune=false",
            "-c",
            "fetch.pruneTags=false",
            "fetch",
            "--no-tags",
            "--no-recurse-submodules",
            "--no-write-fetch-head",
            "--no-auto-maintenance",
            "--refmap=",
            "--",
            observation.endpoint,
            f"+{observation.target}:{candidate_ref}",
        )
        return (
            not fetched.returncode
            and _read_fetched_candidate(repository, candidate_ref) == revision
        )

    def release_candidate(self, candidate_ref: str) -> None:
        revision = read_direct_ref(self.repository, candidate_ref)
        if revision is not None:
            self.repository._git(
                "update-ref", "--no-deref", "-d", candidate_ref, revision
            )
