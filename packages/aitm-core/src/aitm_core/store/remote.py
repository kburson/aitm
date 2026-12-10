"""Observe exact remote refs, fetch private candidates, and push with a lease."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from subprocess import CompletedProcess
from uuid import uuid4

from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.objects import (
    GitCommandError,
    GitRuntime,
    GitRuntimeProfile,
    Repository,
)
from aitm_core.store.refs import RefIdentity

_CANDIDATE = re.compile(r"refs/aitm/candidates/[A-Za-z0-9][A-Za-z0-9-]*")
_SIMPLE_ROUTE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*")
_PACKET_HEADER = re.compile(rb"[0-9a-f]{4}")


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
    endpoint: str | Path
    target: str
    revision: str


def read_direct_ref(
    repository: Repository | _LiteralCheckout,
    name: str,
    *,
    check_symbolic_only: bool = False,
) -> str | None:
    symbolic = repository._run("symbolic-ref", "-q", name)
    if symbolic.returncode == 0:
        raise ValidationRejected(f"refresh ref must be direct: {name}")
    if symbolic.returncode != 1:
        raise GitCommandError("symbolic-ref", symbolic.stderr)
    if check_symbolic_only:
        return None
    result = repository._run("rev-parse", "--verify", "--quiet", name)
    if result.returncode == 1:
        return None
    if result.returncode:
        raise GitCommandError("rev-parse", result.stderr)
    return repository._oid(result.stdout.strip().decode("ascii"))


def _read_fetched_candidate(
    repository: Repository | _LiteralCheckout,
    name: str,
    *,
    enumerated_only: bool = False,
) -> str | None:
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
        return read_direct_ref(repository, name, check_symbolic_only=enumerated_only)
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
    expected = name.encode("utf-8")
    if ref == expected:
        if symbolic:
            raise ValidationRejected(f"refresh ref must be direct: {name}")
        return revision
    if ref.startswith(expected + b"/"):
        # A pattern can match a child when the exact ref does not exist.
        return read_direct_ref(repository, name, check_symbolic_only=enumerated_only)
    raise GitCommandError("for-each-ref", b"invalid exact ref observation")


def read_enumerated_direct_ref(repository: Repository, name: str) -> str | None:
    """Accept a direct ref only from one native name, object and symref row."""
    return _read_fetched_candidate(repository, name, enumerated_only=True)


def _literal_route(endpoint: str | Path) -> tuple[tuple[str, ...], str]:
    if isinstance(endpoint, str):
        return (), endpoint
    if not endpoint.is_absolute():
        raise ValueError("a literal absolute Git endpoint is required")
    # Git applies its longest insteadOf match once. An explicit pushurl
    # prevents pushInsteadOf from selecting a different write endpoint.
    route = f"aitm-file-{uuid4().hex}"
    return (
        "-c",
        f"remote.{route}.url={route}",
        "-c",
        f"remote.{route}.pushurl={route}",
        "-c",
        f"url.{endpoint.as_uri()}.insteadOf={route}",
    ), route


def _packet(payload: bytes) -> bytes:
    size = len(payload) + 4
    if size > 65520:
        raise ValueError("Git ref request exceeds the packet limit")
    return f"{size:04x}".encode("ascii") + payload


def _advertised_pin(raw: bytes, target: bytes, oid_length: int) -> str | None:
    offset = 0
    matched = None
    while offset < len(raw):
        header = raw[offset : offset + 4]
        if not _PACKET_HEADER.fullmatch(header):
            break
        size = int(header, 16)
        if size == 0 and offset + 4 == len(raw):
            return matched
        if not 5 <= size <= 65520 or offset + size > len(raw):
            break
        record = raw[offset + 4 : offset + size]
        revision, separator, name = record.removesuffix(b"\n").partition(b" ")
        if (
            not record.endswith(b"\n")
            or not separator
            or re.fullmatch(rb"[0-9a-f]+", revision) is None
            or len(revision) != oid_length
            or not name.startswith(target)
            or any(char <= 32 or char == 127 for char in name)
        ):
            break
        if name == target:
            if matched is not None:
                break
            matched = revision.decode("ascii")
        offset += size
    raise ValueError("invalid exact Git ref advertisement")


@dataclass(frozen=True, slots=True)
class _LiteralCheckout:
    """A checkout whose root, branch and object format were already selected."""

    root: Path
    ref: str
    oid_length: int
    profile: GitRuntimeProfile

    def __post_init__(self) -> None:
        RefIdentity(self.ref)
        if not self.root.is_absolute() or not self.ref.startswith("refs/heads/"):
            raise ValueError(
                "an absolute checkout and fully qualified branch are required"
            )
        if self.oid_length not in (40, 64):
            raise ValueError("unsupported Git object format")

    def _oid(self, value: str) -> str:
        if re.fullmatch(rf"[0-9a-f]{{{self.oid_length}}}", value) is None:
            raise ValueError("expected a full Git object identity")
        return value

    def _run(self, *args: str) -> CompletedProcess[bytes]:
        return GitRuntime(self.profile).run_in_repository(self.root, *args)

    def _git(self, *args: str) -> bytes:
        result = self._run(*args)
        if result.returncode:
            raise GitCommandError(args[0], result.stderr)
        return result.stdout


@dataclass(frozen=True, slots=True)
class GitRemoteAdapter:
    repository: Repository | _LiteralCheckout

    @classmethod
    def for_literal_checkout(
        cls, root: Path, ref: str, *, oid_length: int, profile: GitRuntimeProfile
    ) -> "GitRemoteAdapter":
        """Select transport with facts already established by the checkout owner."""
        return cls(_LiteralCheckout(root, ref, oid_length, profile))

    def _readback_file(
        self, endpoint: Path, target: str
    ) -> ExactRemoteRef | RemoteRefFailure:
        """Read an explicitly selected local endpoint through Git's ls-refs service.

        A Path selects literal local authority. Configured URLs still use
        readback(), including the usual client configuration and transport rules.
        """
        RefIdentity(target)
        if not endpoint.is_absolute():
            raise ValueError("a literal absolute Git endpoint is required")
        source = self.repository
        if not self._allows_selected_file():
            return RemoteRefFailure.UNAVAILABLE
        ref = os.fsencode(target)
        object_format = (
            b"object-format=sha256\n" if self.repository.oid_length == 64 else b""
        )
        request = (
            _packet(b"command=ls-refs\n")
            + (_packet(object_format) if object_format else b"")
            + b"0001"
            + _packet(b"ref-prefix " + ref + b"\n")
            + b"0000"
        )
        observation = GitRuntime(source.profile).run_in_repository(
            source.root,
            "upload-pack",
            "--stateless-rpc",
            "--strict",
            str(endpoint),
            data=request,
            protocol="version=2",
        )
        if observation.returncode:
            return RemoteRefFailure.UNAVAILABLE
        try:
            revision = _advertised_pin(observation.stdout, ref, source.oid_length)
        except ValueError:
            return RemoteRefFailure.INVALID
        if revision is None:
            return RemoteRefFailure.MISSING
        return ExactRemoteRef(endpoint, target, revision)

    def _allows_selected_file(self) -> bool:
        # An explicit allowlist is Git's own complete protocol policy. A
        # literal server call cannot infer the client's ambient Git config.
        allowed = dict(self.repository.profile.environment).get(
            "GIT_ALLOW_PROTOCOL", ""
        )
        return "file" in allowed.split(":")

    def _selected_file_remote(self, route: str | Path) -> Path | None:
        if isinstance(route, Path):
            return route
        profile = getattr(self.repository, "profile", None)
        if profile is None:
            return None
        return dict(profile.file_remotes).get(route)

    def read_default_head(self, route: str) -> bytes:
        """Read the HEAD advertisement from the selected configured remote URL."""
        endpoint = os.fsdecode(
            self.repository._git("remote", "get-url", "--", route).rstrip(b"\n")
        )
        return self.repository._git("ls-remote", "--symref", "--", endpoint, "HEAD")

    def observe_ref(
        self, route: str | Path, target: str
    ) -> ExactRemoteRef | RemoteRefFailure:
        literal = self._selected_file_remote(route)
        if literal is not None:
            return self.readback(literal, target)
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

    def readback(
        self, endpoint: str | Path, target: str
    ) -> ExactRemoteRef | RemoteRefFailure:
        if isinstance(endpoint, Path):
            return self._readback_file(endpoint, target)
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
        self, route: str | Path, tip: str, expected: str | None
    ) -> LeasedPushStatus:
        literal = self._selected_file_remote(route)
        if literal is not None:
            return self.push_literal(literal, tip, expected)
        endpoint = os.fsdecode(
            self.repository._git("remote", "get-url", "--", route).removesuffix(b"\n")
        )
        return self.push_literal(endpoint, tip, expected)

    def push_literal(
        self, endpoint: str | Path, tip: str, expected: str | None
    ) -> LeasedPushStatus:
        """Attempt one exact branch update. Only readback confirms publication."""
        repository = self.repository
        ref = repository.ref
        tip = repository._oid(tip)
        lease = "" if expected is None else repository._oid(expected)
        if isinstance(endpoint, Path) and not self._allows_selected_file():
            return LeasedPushStatus.UNCONFIRMED
        options, route = _literal_route(endpoint)
        result = repository._run(
            *options,
            "push",
            "--porcelain",
            f"--force-with-lease={ref}:{lease}",
            "--",
            route,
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
        if isinstance(observation.endpoint, Path) and not self._allows_selected_file():
            return False
        options, route = _literal_route(observation.endpoint)
        fetched = repository._run(
            *options,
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
            route,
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
