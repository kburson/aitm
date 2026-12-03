"""Observe exact Git remote refs and fetch into disposable candidate refs."""

import os
import re
from dataclasses import dataclass
from enum import StrEnum

from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.objects import GitCommandError, Repository

_CANDIDATE = re.compile(r"refs/aitm/candidates/[A-Za-z0-9][A-Za-z0-9-]*")


class RemoteRefFailure(StrEnum):
    ROUTE_UNAVAILABLE = "route-unavailable"
    MISSING = "missing"
    UNAVAILABLE = "unavailable"
    INVALID = "invalid"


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


@dataclass(frozen=True, slots=True)
class GitRemoteAdapter:
    repository: Repository

    def observe_ref(self, route: str, target: str) -> ExactRemoteRef | RemoteRefFailure:
        repository = self.repository
        repository._git("check-ref-format", f"refs/remotes/{route}/HEAD")
        repository._git("check-ref-format", target)
        endpoint = repository._run("remote", "get-url", "--", route)
        if endpoint.returncode:
            return RemoteRefFailure.ROUTE_UNAVAILABLE
        raw_url = endpoint.stdout.removesuffix(b"\n")
        if not raw_url or any(
            delimiter in raw_url for delimiter in (b"\0", b"\n", b"\r")
        ):
            return RemoteRefFailure.ROUTE_UNAVAILABLE
        url = os.fsdecode(raw_url)
        observation = repository._run(
            "ls-remote", "--refs", "--exit-code", "--", url, target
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
            repository._oid(revision)
        except ValueError:
            return RemoteRefFailure.INVALID
        return ExactRemoteRef(url, target, revision)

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
            and read_direct_ref(repository, candidate_ref) == revision
        )

    def release_candidate(self, candidate_ref: str) -> None:
        revision = read_direct_ref(self.repository, candidate_ref)
        if revision is not None:
            self.repository._git(
                "update-ref", "--no-deref", "-d", candidate_ref, revision
            )
