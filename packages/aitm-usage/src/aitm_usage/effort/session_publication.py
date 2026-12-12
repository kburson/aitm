"""Publish immutable, sanitized turn receipts to the approved planning ref."""

import os
import re
import subprocess
import tempfile
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path, PurePosixPath
from select import select
from time import monotonic
from uuid import UUID, uuid4

_PLANNING = "refs/heads/planning"
_MAX_BLOB = 2 * 1024 * 1024
_MAX_PUSHES = 3
_GIT_TIMEOUT = 30
_OID = re.compile(rb"[0-9a-f]{40}(?:[0-9a-f]{24})?")
_REPORT_FETCH_REF = re.compile(
    r"refs/aitm/pinned-report-publication/[0-9a-f]{12}4[0-9a-f]{3}[89ab][0-9a-f]{15}"
)
_RECEIPT_PATH = re.compile(
    rb"\.aitm/stories/([0-9]+)/([1-9][0-9]*)/attachments/effort/session/"
    rb"([a-f0-9]{64})-r[1-9][0-9]*\.json"
)


class PublicationHold(ValueError):
    """A receipt batch has not been verified on the approved remote."""


@dataclass(frozen=True, slots=True)
class PublicationEntry:
    story: int
    identity: str
    revision: int
    data: bytes

    @property
    def story_root(self) -> str:
        return f".aitm/stories/{self.story // 100:03d}/{self.story}"

    @property
    def path(self) -> str:
        return self._revision_path(self.revision)

    def _revision_path(self, revision: int) -> str:
        directory = f"{self.story_root}/attachments/effort/session"
        return f"{directory}/{self.identity}-r{revision}.json"


def _decode_receipt(data: bytes) -> dict:
    from .session import validate_public_receipt

    return validate_public_receipt(data)


@dataclass(frozen=True, slots=True)
class _StagedReceiptCommit:
    revision: str
    parent: str


class GitReceiptPublisher:
    """Operate on exact planning refs, objects and an isolated publication index."""

    def __init__(
        self,
        repository: Path,
        *,
        git_executable: Path | None = None,
        run: Callable[..., subprocess.CompletedProcess[bytes]] | None = None,
        start_process: Callable[..., subprocess.Popen[bytes]] | None = None,
    ) -> None:
        if git_executable is not None and not git_executable.is_absolute():
            raise PublicationHold("Expected an absolute Git executable path")
        self.repository = repository
        self._git_executable = (
            str(git_executable) if git_executable is not None else "git"
        )
        self._run_command = run
        self._start_process = start_process

    def _launch_inputs(
        self,
        *args: str,
        index: Path | None,
        transport: bool,
    ) -> tuple[list[str], dict[str, str]]:
        env = {
            key: value
            for key, value in os.environ.items()
            if not key.startswith("GIT_")
        }
        env.update(
            GIT_NO_REPLACE_OBJECTS="1",
            GIT_TERMINAL_PROMPT="0",
            GIT_ALLOW_PROTOCOL="file:https:ssh" if transport else "",
        )
        if not transport:
            env["GIT_NO_LAZY_FETCH"] = "1"
        if index is not None:
            env["GIT_INDEX_FILE"] = str(index)
        command = [self._git_executable, "-C", str(self.repository), *args]
        return command, env

    def _run(
        self,
        *args: str,
        index: Path | None = None,
        data: bytes | None = None,
        transport: bool = False,
    ) -> subprocess.CompletedProcess[bytes]:
        command, env = self._launch_inputs(*args, index=index, transport=transport)
        options = dict(env=env, input=data, capture_output=True, timeout=_GIT_TIMEOUT)
        try:
            if self._run_command is None:
                return subprocess.run(command, **options)
            return self._run_command(command, **options)
        except subprocess.TimeoutExpired:
            return subprocess.CompletedProcess(command, 124, b"", b"")

    def _read(
        self,
        *args: str,
        index: Path | None = None,
        data: bytes | None = None,
        transport: bool = False,
    ) -> bytes:
        result = self._run(*args, index=index, data=data, transport=transport)
        if result.returncode:
            raise PublicationHold(f"Git {args[0]} failed during planning publication")
        return result.stdout

    def _read_report(
        self, *args: str, index: Path | None = None, data: bytes | None = None
    ) -> bytes:
        return self._read(*args, index=index, data=data, transport=True)

    def _require_origin_urls(self, remote: str, read: Callable[..., bytes]) -> None:
        fetch = read("remote", "get-url", "--all", "origin").splitlines()
        push = read("remote", "get-url", "--push", "--all", "origin").splitlines()
        endpoint = remote.encode()
        if not endpoint or fetch != [endpoint] or push != fetch:
            raise PublicationHold("Configured publication remote does not match origin")

    def require_origin(self, remote: str) -> None:
        if self._is_exact_local_origin(remote):
            return
        self._require_origin_urls(remote, self._read)
        self._require_literal_endpoint(remote)

    def _require_literal_endpoint(self, remote: str) -> None:
        # A resolved URL can be rewritten again when passed as a literal.
        endpoint = remote.encode()
        rewrites = self._run(
            "config",
            "--null",
            "--get-regexp",
            r"^url\..*\.(insteadof|pushinsteadof)$",
        )
        if rewrites.returncode == 1 and not rewrites.stdout:
            return
        if rewrites.returncode or not rewrites.stdout.endswith(b"\0"):
            raise PublicationHold("Unable to check planning endpoint rewrites")
        for record in rewrites.stdout[:-1].split(b"\0"):
            _, separator, prefix = record.partition(b"\n")
            if not separator or endpoint.startswith(prefix):
                raise PublicationHold(
                    "Git configuration would rewrite the approved planning endpoint"
                )

    def native_planning_endpoint(self, remote: str) -> str:
        """Pin the single resolved endpoint used by an installed Core remote."""
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._/-]{0,127}", remote):
            raise PublicationHold("Expected an installed planning remote name")
        fetch = self._read_report(
            "remote", "get-url", "--all", "--", remote
        ).splitlines()
        push = self._read_report(
            "remote", "get-url", "--push", "--all", "--", remote
        ).splitlines()
        if len(fetch) != 1 or not fetch[0] or push != fetch or b"\0" in fetch[0]:
            raise PublicationHold(
                "Native planning requires one matching fetch and push endpoint"
            )
        try:
            endpoint = fetch[0].decode()
        except UnicodeDecodeError as error:
            raise PublicationHold(
                "Expected a valid native planning endpoint"
            ) from error
        self._require_literal_endpoint(endpoint)
        return endpoint

    def _require_native_planning_endpoint(self, remote: str, endpoint: str) -> None:
        if self.native_planning_endpoint(remote) != endpoint:
            raise PublicationHold("Native planning endpoint changed during publication")

    def _is_exact_local_origin(self, remote: str) -> bool:
        path = Path(remote)
        if (
            not path.is_absolute()
            or not path.name
            or not remote.startswith("/")
            or remote.startswith("//")
            or path.as_posix() != remote
            or ".." in path.parts
            or any(character in remote for character in "\0\r\n:\\")
        ):
            return False

        # Inspect effective configuration, including includes. Any other remote
        # setting or URL rewrite falls back to Git's full route resolution.
        endpoint = remote.encode() + b"\0"
        fetch = b"remote.origin.url\n" + endpoint
        push = b"remote.origin.pushurl\n" + endpoint
        return self._read_origin_config(len(fetch) + len(push)) in (
            fetch,
            fetch + push,
            push + fetch,
        )

    def _read_origin_config(self, maximum: int) -> bytes | None:
        """Capture a complete config reply inside the one admissible size bound."""
        start = self._start_process
        if start is None:
            if self._run_command is not None:
                # An older injected runner still owns all launches.
                return None
            start = subprocess.Popen
        command, env = self._launch_inputs(
            "config",
            "--null",
            "--includes",
            "--get-regexp",
            r"^(remote|url)\.",
            index=None,
            transport=False,
        )
        deadline = monotonic() + _GIT_TIMEOUT
        output = bytearray()
        try:
            with start(
                command,
                env=env,
                bufsize=0,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
            ) as child:
                try:
                    while len(output) <= maximum:
                        remaining = deadline - monotonic()
                        if (
                            remaining <= 0
                            or not select([child.stdout], [], [], remaining)[0]
                        ):
                            return None
                        chunk = os.read(
                            child.stdout.fileno(), maximum + 1 - len(output)
                        )
                        if not chunk:
                            remaining = deadline - monotonic()
                            if remaining > 0 and child.wait(timeout=remaining) == 0:
                                return bytes(output)
                            return None
                        output.extend(chunk)
                finally:
                    if child.poll() is None:
                        child.kill()
        except (OSError, ValueError, subprocess.TimeoutExpired):
            return None
        return None

    def fetch_tip(self, remote: str, fetch_ref: str) -> str | None:
        self.require_origin(remote)
        result = self._run(
            "fetch",
            "--no-tags",
            "--no-write-fetch-head",
            "--no-auto-maintenance",
            "--no-recurse-submodules",
            "--refmap=",
            "--",
            remote,
            f"{_PLANNING}:{fetch_ref}",
            transport=True,
        )
        if result.returncode:
            return None
        return self._read_oid("rev-parse", "--verify", f"{fetch_ref}^{{commit}}")

    def fetch_report_tip(self, remote: str, fetch_ref: str) -> str | None:
        """Read the report tip using the validated named origin and its settings."""
        self._require_report_fetch_ref(fetch_ref)
        self._require_origin_urls(remote, self._read_report)
        return self._fetch_report_tip(fetch_ref, "origin")

    def fetch_native_planning_tip(
        self, remote: str, endpoint: str, fetch_ref: str
    ) -> str | None:
        self._require_report_fetch_ref(fetch_ref)
        self._require_native_planning_endpoint(remote, endpoint)
        return self._fetch_report_tip(
            fetch_ref, "--no-recurse-submodules", "--", endpoint
        )

    def _fetch_report_tip(self, fetch_ref: str, *route: str) -> str | None:
        symbolic = self._run("symbolic-ref", "-q", fetch_ref, transport=True)
        if symbolic.returncode != 1:
            raise PublicationHold("Expected a direct private report fetch ref")
        # Retries reuse this private ref even when the authorized planning tip rewinds.
        result = self._run(
            "fetch",
            "--no-tags",
            "--no-write-fetch-head",
            "--no-auto-maintenance",
            "--refmap=",
            *route,
            f"+{_PLANNING}:{fetch_ref}",
            transport=True,
        )
        if result.returncode:
            return None
        return (
            self._read_report("rev-parse", "--verify", f"{fetch_ref}^{{commit}}")
            .decode("ascii")
            .strip()
        )

    def _read_oid(
        self, *args: str, index: Path | None = None, data: bytes | None = None
    ) -> str:
        return self._object_id(self._read(*args, index=index, data=data))

    @staticmethod
    def _object_id(result: bytes) -> str:
        raw = result.strip()
        if not _OID.fullmatch(raw):
            raise PublicationHold(
                "Expected an exact Git object ID during planning publication"
            )
        return raw.decode("ascii")

    def remove_fetched_ref(self, fetch_ref: str) -> None:
        self._run("update-ref", "-d", fetch_ref)

    def remove_report_fetch_ref(self, fetch_ref: str) -> None:
        self._require_report_fetch_ref(fetch_ref)
        self._run("update-ref", "--no-deref", "-d", fetch_ref, transport=True)

    @staticmethod
    def _require_report_fetch_ref(fetch_ref: str) -> None:
        if not _REPORT_FETCH_REF.fullmatch(fetch_ref):
            raise PublicationHold("Expected the generated private report fetch ref")

    def tree_entry(self, tip: str, path: str) -> tuple[bytes, str] | None:
        raw = self._read("ls-tree", "-z", tip, "--", path)
        if not raw:
            return None
        details, name = raw[:-1].split(b"\t", 1)
        mode, _, object_id = details.split(b" ")
        if name != path.encode():
            raise PublicationHold("Unexpected name in planning tree")
        return mode, object_id.decode("ascii")

    def blob(self, object_id: str) -> bytes:
        size = int(self._read("cat-file", "-s", object_id))
        if size > _MAX_BLOB:
            raise PublicationHold("Planning file exceeds the publication size limit")
        return self._read("cat-file", "blob", object_id)

    def is_ancestor(self, commit: str, tip: str) -> bool:
        return (
            self._run(
                "merge-base", "--is-ancestor", commit, tip, transport=True
            ).returncode
            == 0
        )

    def has_exact_parent(self, revision: str, parent: str) -> bool:
        raw = self._read_report("rev-list", "--parents", "-n", "1", revision)
        return raw.split() == [revision.encode(), parent.encode()]

    def recent_path_commits(self, tip: str, path: str) -> list[str]:
        return (
            self._read_report(
                "log", "-2", "--first-parent", "--format=%H", tip, "--", path
            )
            .decode("ascii")
            .splitlines()
        )

    def blob_matches(self, object_id: str, expected: bytes, *, max_bytes: int) -> bool:
        size = int(self._read_report("cat-file", "-s", object_id))
        return (
            size == len(expected) <= max_bytes
            and self._read_report("cat-file", "blob", object_id) == expected
        )

    def story_paths(self, tip: str) -> list[bytes]:
        return self._read(
            "ls-tree", "-rz", "--name-only", tip, "--", ".aitm/stories"
        ).split(b"\0")

    def stage(
        self, index: Path, tip: str, files: Mapping[str, bytes]
    ) -> _StagedReceiptCommit:
        return self._stage(
            index, tip, files, "Publish session turn receipts", self._read
        )

    def stage_report(
        self, index: Path, tip: str, path: str, envelope: bytes
    ) -> _StagedReceiptCommit:
        return self._stage(
            index,
            tip,
            {path: envelope},
            "Publish pinned story effort report",
            self._read_report,
        )

    def stage_delivery(
        self, index: Path, tip: str, files: Mapping[str, bytes]
    ) -> _StagedReceiptCommit:
        return self._stage(
            index,
            tip,
            files,
            "Publish managed delivery capture",
            self._read_report,
        )

    def _stage(
        self,
        index: Path,
        tip: str,
        files: Mapping[str, bytes],
        message: str,
        read: Callable[..., bytes],
    ) -> _StagedReceiptCommit:
        read("read-tree", tip, index=index)
        updates = []
        for path, data in files.items():
            object_id = self._object_id(read("hash-object", "-w", "--stdin", data=data))
            updates.append(
                b"100644 " + object_id.encode() + b"\t" + path.encode() + b"\0"
            )
        read("update-index", "-z", "--index-info", index=index, data=b"".join(updates))
        tree = self._object_id(read("write-tree", index=index))
        revision = self._object_id(read("commit-tree", tree, "-p", tip, "-m", message))
        return _StagedReceiptCommit(revision, tip)

    def push(self, remote: str, commit: _StagedReceiptCommit) -> None:
        self.require_origin(remote)
        # Staging creates only a direct child of this exact observed tip.
        # A rejected or lost response still needs fetch and content readback.
        self._run(
            "push",
            "--porcelain",
            "--no-follow-tags",
            "--no-recurse-submodules",
            f"--force-with-lease={_PLANNING}:{commit.parent}",
            "--",
            remote,
            f"{commit.revision}:{_PLANNING}",
            transport=True,
        )

    def push_report(self, remote: str, commit: _StagedReceiptCommit) -> None:
        """Publish only against the selected tip through the validated named origin."""
        self._require_origin_urls(remote, self._read_report)
        self._push_report_to(commit, "origin")

    def push_native_planning(
        self, remote: str, endpoint: str, commit: _StagedReceiptCommit
    ) -> None:
        self._require_native_planning_endpoint(remote, endpoint)
        self._push_report_to(commit, "--", endpoint)

    def _push_report_to(self, commit: _StagedReceiptCommit, *route: str) -> None:
        self._run(
            "push",
            "--porcelain",
            "--no-follow-tags",
            "--no-recurse-submodules",
            f"--force-with-lease={_PLANNING}:{commit.parent}",
            *route,
            f"{commit.revision}:{_PLANNING}",
            transport=True,
        )


def _validated_batch(
    project_id: UUID, receipts: Sequence[PublicationEntry]
) -> dict[str, PublicationEntry]:
    if type(project_id) is not UUID:
        raise PublicationHold("Expected a publication project UUID")
    entries = {}
    assignments = {}
    for entry in receipts:
        if (
            type(entry.story) is not int
            or entry.story < 1
            or type(entry.revision) is not int
            or not 1 <= entry.revision < 2**63
            or not isinstance(entry.identity, str)
            or not re.fullmatch("[a-f0-9]{64}", entry.identity)
            or type(entry.data) is not bytes
            or not 0 < len(entry.data) <= _MAX_BLOB
        ):
            raise PublicationHold("Invalid publication entry")
        payload = _decode_receipt(entry.data)
        if (
            payload["project"] != str(project_id)
            or payload["story"] != entry.story
            or payload["identity"] != entry.identity
            or payload["revision"] != entry.revision
        ):
            raise PublicationHold("Receipt scope does not match the publication entry")
        existing = entries.setdefault(entry.path, entry)
        if existing.data != entry.data:
            raise PublicationHold("Refused conflicting immutable receipts in one batch")
        if assignments.setdefault(entry.identity, entry.story) != entry.story:
            raise PublicationHold("A receipt identity is assigned to another story")
    return entries


class _PlanningTree:
    def __init__(
        self, repository: Path, tip: str, *, git: GitReceiptPublisher | None = None
    ) -> None:
        self.repository = repository
        self.tip = tip
        self.git = GitReceiptPublisher(repository) if git is None else git
        self.entries: dict[str, tuple[bytes, str] | None] = {}

    def entry(self, path: str) -> tuple[bytes, str] | None:
        if path not in self.entries:
            self.entries[path] = self.git.tree_entry(self.tip, path)
        return self.entries[path]

    def blob(self, object_id: str) -> bytes:
        return self.git.blob(object_id)

    def require_story(self, entry: PublicationEntry) -> None:
        story_file = self.entry(f"{entry.story_root}/story.md")
        if story_file is None or story_file[0] != b"100644":
            raise PublicationHold(
                "Planning story file is missing or has an unexpected mode"
            )
        lines = self.blob(story_file[1]).splitlines()
        if lines and lines[0] == b"---" and b"---" in lines[1:]:
            end = lines.index(b"---", 1)
            identifiers = [line for line in lines[1:end] if line.startswith(b"id:")]
            if (
                len(identifiers) == 1
                and identifiers[0][3:].strip() == str(entry.story).encode()
            ):
                return
        raise PublicationHold("Planning story does not match the receipt scope")

    def require_stable_assignments(self, entries: dict[str, PublicationEntry]) -> None:
        if not entries:
            return
        assignments = {
            item.identity.encode(): item.story_root.encode()
            for item in entries.values()
        }
        # Read names from the pinned planning tree only. No other stories' blobs are opened.
        for path in self.git.story_paths(self.tip):
            match = _RECEIPT_PATH.fullmatch(path)
            if match is None:
                continue
            bucket, story, identity = match.groups()
            assignment = assignments.get(identity)
            if assignment is not None and assignment != b"/".join(
                (b".aitm/stories", bucket, story)
            ):
                raise PublicationHold(
                    "A receipt identity is published under another story"
                )

    def require_predecessor(
        self, entry: PublicationEntry, entries: dict[str, PublicationEntry]
    ) -> None:
        if entry.revision == 1:
            return
        path = entry._revision_path(entry.revision - 1)
        candidate = entries.get(path)
        if candidate is not None:
            previous = candidate.data
        else:
            published = self.entry(path)
            if published is None or published[0] != b"100644":
                raise PublicationHold("Expected the exact public receipt predecessor")
            previous = self.blob(published[1])
        current_payload = _decode_receipt(entry.data)
        predecessor = _decode_receipt(previous)
        if (
            sha256(previous).hexdigest() != current_payload["previous_receipt_sha256"]
            or predecessor["revision"] != entry.revision - 1
            or any(
                predecessor[key] != current_payload[key]
                for key in (
                    "project",
                    "story",
                    "identity",
                    "attempt",
                    "provider",
                    "role",
                )
            )
        ):
            raise PublicationHold(
                "Public receipt predecessor does not match revision lineage"
            )

    def missing(self, entries: dict[str, PublicationEntry]) -> list[PublicationEntry]:
        self.require_stable_assignments(entries)
        missing = []
        checked_stories = set()
        for path, entry in entries.items():
            parents = reversed(PurePosixPath(path).parents)
            for parent in parents:
                if parent == PurePosixPath("."):
                    continue
                existing = self.entry(parent.as_posix())
                if existing is not None and existing[0] != b"040000":
                    raise PublicationHold(
                        "Publication requires normal planning tree directories"
                    )
            if entry.story not in checked_stories:
                self.require_story(entry)
                checked_stories.add(entry.story)
            self.require_predecessor(entry, entries)
            existing = self.entry(path)
            if existing is None:
                missing.append(entry)
            elif existing[0] != b"100644" or self.blob(existing[1]) != entry.data:
                raise PublicationHold("Refused conflicting immutable planning receipt")
        return missing


def publish_receipts(
    repository: Path,
    remote_url: str,
    project_id: UUID,
    receipts: Sequence[PublicationEntry],
    *,
    git: GitReceiptPublisher | None = None,
    allow_write: bool = True,
) -> str:
    """Use a leased fast-forward planning commit and return a tip with verified receipts.

    Git runs from the caller's authorized checkout. Its branch and index are
    untouched. The caller keeps the private batch when publication is on hold.
    Read-only confirmation can recover a lost acknowledgement without a new push.
    """
    entries = _validated_batch(project_id, receipts)
    git = GitReceiptPublisher(repository) if git is None else git
    fetch_ref = f"refs/aitm/session-publication/{uuid4().hex}"
    try:
        if not allow_write:
            tip = git.fetch_tip(remote_url, fetch_ref)
            if tip is None or _PlanningTree(repository, tip, git=git).missing(entries):
                raise PublicationHold(
                    "The exact receipt was not confirmed on protected planning"
                )
            return tip
        with tempfile.TemporaryDirectory(
            prefix="aitm-session-publication-"
        ) as directory:
            index = Path(directory) / "index"
            for attempt in range(_MAX_PUSHES + 1):
                tip = git.fetch_tip(remote_url, fetch_ref)
                if tip is None:
                    continue
                missing = _PlanningTree(repository, tip, git=git).missing(entries)
                if not missing:
                    return tip
                if attempt == _MAX_PUSHES:
                    break
                commit = git.stage(
                    index, tip, {entry.path: entry.data for entry in missing}
                )
                git.push(remote_url, commit)
        raise PublicationHold(
            "Planning publication remains unverified after bounded retries"
        )
    finally:
        git.remove_fetched_ref(fetch_ref)
