"""Pinned Git object reads and isolated index writes for the planning store."""

import os
import re
import subprocess
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory

from aitm_core.models.operations import repository_path
from aitm_core.store.backend import Blobs, Snapshot

_REPOSITORY_ENV = {
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_COMMON_DIR",
    "GIT_DIR",
    "GIT_INDEX_FILE",
    "GIT_NAMESPACE",
    "GIT_OBJECT_DIRECTORY",
    "GIT_PREFIX",
    "GIT_WORK_TREE",
}


class GitCommandError(RuntimeError):
    def __init__(self, command: str, stderr: bytes) -> None:
        detail = stderr.decode("utf-8", errors="replace").strip()
        super().__init__(f"git {command} failed: {detail}")


class UnknownTree(ValueError):
    """The requested Git object does not identify a tree."""


def _commit_parents(raw: bytes) -> tuple[str, ...]:
    headers = raw.partition(b"\n\n")[0]
    return tuple(
        line.removeprefix(b"parent ").decode("ascii")
        for line in headers.splitlines()
        if line.startswith(b"parent ")
    )


class NonDirectRef(ValueError):
    """Git did not establish a direct, fully qualified local ref."""


@dataclass(frozen=True, slots=True, init=False)
class GitRuntimeProfile:
    """Selected Git executable, environment and explicitly bound local remotes.

    The local route requires an explicit GIT_ALLOW_PROTOCOL grant for file.
    Unselected routes use native Git's ordinary transport policy.
    """

    executable: Path | None
    environment: tuple[tuple[str, str], ...] = field(repr=False)
    file_remotes: tuple[tuple[str, Path], ...]

    def __init__(
        self,
        *,
        executable: Path | None = None,
        environment: Mapping[str, str] | None = None,
        file_remotes: Mapping[str, Path] | None = None,
    ) -> None:
        if executable is not None and not executable.is_absolute():
            raise ValueError("selected Git executable must be an absolute path")
        literal = tuple(sorted((file_remotes or {}).items()))
        if any(
            re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", name) is None
            or not path.is_absolute()
            for name, path in literal
        ):
            raise ValueError("file remotes require simple names and absolute paths")
        object.__setattr__(self, "executable", executable)
        object.__setattr__(self, "file_remotes", literal)
        object.__setattr__(
            self, "environment", tuple(sorted((environment or {}).items()))
        )


@dataclass(frozen=True, slots=True)
class GitRuntime:
    """Run Core's Git operations through the selected native executable."""

    profile: GitRuntimeProfile = GitRuntimeProfile()

    def _launch(
        self,
        *args: str,
        env: Mapping[str, str],
        data: bytes | None = None,
        cwd: Path | None = None,
    ) -> subprocess.CompletedProcess[bytes]:
        executable = self.profile.executable
        location = {} if cwd is None else {"cwd": cwd}
        return subprocess.run(
            ("git" if executable is None else str(executable), *args),
            input=data,
            env=env,
            capture_output=True,
            check=False,
            **location,
        )

    def run_in_repository(
        self,
        root: Path,
        *args: str,
        data: bytes | None = None,
        index: Path | None = None,
        protocol: str | None = None,
    ) -> subprocess.CompletedProcess[bytes]:
        env = dict(os.environ)
        env.update(self.profile.environment)
        for key in _REPOSITORY_ENV:
            env.pop(key, None)
        env["GIT_NO_REPLACE_OBJECTS"] = "1"
        if index is not None:
            env["GIT_INDEX_FILE"] = str(index)
        if protocol is not None:
            env["GIT_PROTOCOL"] = protocol
        return self._launch("-C", str(root), *args, data=data, env=env)

    def apply_patch(self, workspace: Path, artifact: str, raw: bytes) -> None:
        """Apply validated bytes in private scratch without ambient Git settings."""
        result = self._launch(
            "apply",
            "--whitespace=nowarn",
            "--",
            "-",
            cwd=workspace,
            data=raw,
            env={
                "PATH": os.environ.get("PATH", os.defpath),
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": os.devnull,
                "GIT_CEILING_DIRECTORIES": str(workspace.parent),
                "LC_ALL": "C",
            },
        )
        if result.returncode:
            detail = result.stderr.decode(errors="replace").strip()
            raise ValueError(f"Git apply rejected {artifact}: {detail}")


@dataclass(frozen=True, slots=True)
class Repository:
    root: Path
    ref: str
    identity: str = field(init=False)
    oid_length: int = field(init=False)
    profile: GitRuntimeProfile = field(
        default=GitRuntimeProfile(), kw_only=True, compare=False, repr=False
    )

    def __post_init__(self) -> None:
        object.__setattr__(self, "root", self.root.resolve())
        if not self.ref.startswith("refs/heads/"):
            raise ValueError("planning target must be a fully qualified local branch")
        self.validate_ref_name(self.ref)
        discovery = self._git(
            "rev-parse",
            "--show-object-format",
            "--path-format=absolute",
            "--git-common-dir",
        )
        # The format is one line. The path can contain newlines of its own.
        object_format, separator, common = discovery.partition(b"\n")
        directory = Path(os.fsdecode(common.removesuffix(b"\n")))
        if (
            not separator
            or not common.endswith(b"\n")
            or b"\0" in common
            or not directory.is_absolute()
        ):
            raise GitCommandError("rev-parse", b"invalid repository discovery result")
        lengths = {b"sha1": 40, b"sha256": 64}
        if object_format not in lengths:
            raise ValueError("unsupported Git object format")
        object.__setattr__(self, "oid_length", lengths[object_format])
        object.__setattr__(self, "identity", f"{directory.resolve()}:{self.ref}")

    def _run(
        self, *args: str, data: bytes | None = None, index: Path | None = None
    ) -> subprocess.CompletedProcess[bytes]:
        return GitRuntime(self.profile).run_in_repository(
            self.root, *args, data=data, index=index
        )

    def _git(
        self, *args: str, data: bytes | None = None, index: Path | None = None
    ) -> bytes:
        result = self._run(*args, data=data, index=index)
        if result.returncode:
            raise GitCommandError(args[0], result.stderr)
        return result.stdout

    def _oid(self, value: str) -> str:
        if re.fullmatch(rf"[0-9a-f]{{{self.oid_length}}}", value) is None:
            raise ValueError("expected a full Git object identity")
        return value

    def validate_ref_name(self, name: str) -> None:
        """Validate the proposed ref spelling with the selected Git binary."""
        self._git("check-ref-format", name)

    def read_exact_ref(self, name: str) -> str:
        """Resolve an exact ref with Git's native symbolic-ref and error semantics."""
        return self._git("show-ref", "--verify", "--hash", name).strip().decode()

    def read_remote_ref_records(self, remote: str, ref: str) -> bytes:
        """Read the native remote-ref records without interpreting the observation."""
        return self._git("ls-remote", "--exit-code", "--refs", "--", remote, ref)

    def try_read_exact_ref(self, name: str) -> str | None:
        """Resolve an exact ref, returning no value for an unsuccessful lookup."""
        observed = self._run("show-ref", "--verify", "--hash", name)
        return None if observed.returncode else observed.stdout.strip().decode()

    def commit_tree_oid(self, commit: str) -> str:
        """Resolve the tree of the pinned commit, preserving checked Git failures."""
        return self._git("rev-parse", f"{commit}^{{tree}}").strip().decode()

    def read_head(self) -> str:
        """Resolve the raw HEAD object identity without peeling it to a commit."""
        return self._git("rev-parse", "--verify", "HEAD").strip().decode()

    def resolve_retained_ref(self, name: str) -> str | None:
        """Return the observed Git object ID or None for native status 1."""
        observed = self._run("rev-parse", "--verify", "--quiet", name)
        if observed.returncode == 1:
            return None
        if observed.returncode:
            raise GitCommandError("rev-parse", observed.stderr)
        return observed.stdout.decode().strip()

    def read_blob_object(self, oid: str) -> bytes:
        """Read exact bytes from the already-observed native blob object."""
        return self._git("cat-file", "blob", self._oid(oid))

    def retain_ref_at_object(self, name: str, oid: str) -> bool:
        """Create the retention ref or confirm that it already names the object."""
        created = self._run(
            "update-ref", "--no-deref", name, oid, "0" * self.oid_length
        )
        return not created.returncode or self._git(
            "show-ref", "--hash", "--verify", name
        ).strip() == oid.encode("ascii")

    def require_direct_ref(self, name: str) -> str:
        """Resolve a literal ref without accepting symbolic or pseudo refs."""
        if (
            not name.startswith("refs/")
            or self._run("symbolic-ref", "-q", name).returncode != 1
        ):
            raise NonDirectRef(name)
        return self._oid(self.read_exact_ref(name))

    def is_commit(self, revision: str) -> bool:
        """Confirm the exact object is a commit without peeling other types."""
        return self._git("cat-file", "-t", self._oid(revision)).strip() == b"commit"

    def is_tree(self, revision: str) -> bool:
        """Confirm the exact object is a tree without peeling other types."""
        return self._git("cat-file", "-t", self._oid(revision)).strip() == b"tree"

    def read_commit_object(self, revision: str) -> bytes:
        """Read the unformatted commit payload for a pinned object ID."""
        return self._git("cat-file", "commit", self._oid(revision))

    def reflog_rows(self, ref: str, *, limit: int | None = None) -> list[bytes]:
        """Read newest-first reflog rows retaining the NUL between ID and action."""
        count = () if limit is None else ("-n", str(limit))
        return self._git(
            "reflog", "show", *count, "--format=%H%x00%gs", ref
        ).splitlines()

    def is_ancestor(self, older: str, newer: str) -> bool | None:
        """Check exact commits, returning None when Git cannot decide."""
        result = self._run(
            "merge-base", "--is-ancestor", self._oid(older), self._oid(newer)
        )
        return {0: True, 1: False}.get(result.returncode)

    def has_common_ancestor(self, left: str, right: str) -> bool:
        """Preserve Git's distinction between unrelated and unreadable histories."""
        result = self._run("merge-base", left, right)
        if result.returncode == 0:
            return True
        if result.returncode == 1:
            return False
        raise GitCommandError("merge-base", result.stderr)

    def is_shallow(self) -> bool:
        return self._git("rev-parse", "--is-shallow-repository").strip() == b"true"

    def resolve_commit_ref(self, ref: str) -> str:
        """Peel the selected ref to a commit as native Git does."""
        return (
            self._git("rev-parse", "--verify", f"{ref}^{{commit}}")
            .strip()
            .decode("ascii")
        )

    def read_worktree_records(self) -> bytes:
        """Read Git's NUL-delimited registered worktree records."""
        return self._git("worktree", "list", "--porcelain", "-z")

    def read_index_status_records(self) -> bytes:
        """Read the NUL-delimited index entries with their native status flags."""
        return self._git("ls-files", "-v", "-z")

    def read_tree_entries(
        self, tree: str, *, full_tree: bool = True, include_trees: bool = False
    ) -> bytes:
        """Read recursive NUL-delimited entries, optionally including directories."""
        scope = ("--full-tree",) if full_tree else ()
        directories = ("-t",) if include_trees else ()
        return self._git("ls-tree", "-r", "-z", *directories, *scope, tree)

    def read_cached_and_untracked_names(self) -> bytes:
        """Read NUL-delimited cached and untracked names, including ignored files."""
        return self._git("ls-files", "--cached", "--others", "-z")

    def subtree_oid(self, tree: str, path: str) -> str:
        """Resolve the exact directory coordinate in the selected pinned tree."""
        return self._git("rev-parse", f"{tree}:{path}").decode().strip()

    def tip(self) -> Snapshot:
        symbolic = self._run("symbolic-ref", "-q", self.ref)
        if symbolic.returncode == 0:
            raise ValueError("planning target must be a direct ref")
        if symbolic.returncode != 1:
            raise GitCommandError("symbolic-ref", symbolic.stderr)
        revision = self._git("rev-parse", "--verify", f"{self.ref}^{{commit}}")
        return self.read_tree(revision.strip().decode("ascii"))

    def read_tree(self, oid: str) -> Snapshot:
        revision = self._oid(oid)
        resolved = self._run("rev-parse", "--quiet", "--verify", f"{revision}^{{tree}}")
        if resolved.returncode == 1:
            raise UnknownTree("requested revision does not resolve to a local tree")
        if resolved.returncode:
            raise GitCommandError("rev-parse", resolved.stderr)
        return Snapshot(
            self.identity, revision, self._oid(resolved.stdout.strip().decode("ascii"))
        )

    def write_blob(self, data: bytes) -> str:
        """Write exact bytes to the selected native Git object store."""
        return self._oid(
            self._git("hash-object", "-w", "--stdin", data=data).strip().decode("ascii")
        )

    def write_commit_object(self, content: bytes) -> str:
        """Store the exact commit bytes without updating refs."""
        return self._oid(
            self._git("hash-object", "-w", "-t", "commit", "--stdin", data=content)
            .decode("ascii")
            .strip()
        )

    def pack_transformation_objects(
        self, result: str, *, previous_target: str, reviewed_head: str
    ) -> bytes:
        """Pack the exact result using the previous target and reviewed head as exclusions."""
        revisions = (
            f"{self._oid(result)}\n^{self._oid(previous_target)}\n"
            f"^{self._oid(reviewed_head)}\n"
        ).encode("ascii")
        return self._git("pack-objects", "--stdout", "--revs", data=revisions)

    def import_object_pack(self, pack: bytes) -> None:
        """Install the pack in the selected object store without updating refs or the index."""
        self._git("index-pack", "--stdin", data=pack)

    def delivery_object_directory(self) -> str:
        """Read the absolute object directory for the scratch alternates file."""
        return (
            self._git("rev-parse", "--path-format=absolute", "--git-path", "objects")
            .decode()
            .strip()
        )

    def initialize_bare_object_store(self, scratch: Path) -> None:
        """Initialize an isolated bare store using the source object format."""
        object_format = "sha1" if self.oid_length == 40 else "sha256"
        self._git(
            "init",
            "--quiet",
            "--bare",
            f"--object-format={object_format}",
            str(scratch),
        )

    def common_directory(self, *, strip_whitespace: bool = False) -> Path:
        """Read the clone-common Git directory through the selected runtime."""
        common = self._git("rev-parse", "--path-format=absolute", "--git-common-dir")
        if strip_whitespace:
            # Managed delivery's existing fence lookup trims Git's text output.
            return Path(common.decode().strip())
        return Path(os.fsdecode(common.removesuffix(b"\n")))

    def hooks_directory(self) -> Path:
        """Read the native hooks directory for this worktree, with configuration."""
        hooks = self._git("rev-parse", "--path-format=absolute", "--git-path", "hooks")
        return Path(os.fsdecode(hooks.removesuffix(b"\n")))

    def worktree_coordinates(self) -> tuple[str, str]:
        """Read the canonical worktree root and the worktree's private Git directory."""
        directory = os.fsdecode(
            self._git("rev-parse", "--absolute-git-dir").removesuffix(b"\n")
        )
        root = os.fsdecode(
            self._git("rev-parse", "--show-toplevel").removesuffix(b"\n")
        )
        return str(Path(root).resolve()), str(Path(directory).resolve())

    def tree_path_names(self, tree: str) -> tuple[str, ...]:
        """Read tracked names from the pinned tree without accessing the worktree."""
        paths = self._git(
            "ls-tree", "-r", "--full-tree", "--name-only", "-z", self._oid(tree)
        )
        return tuple(name.decode() for name in paths.split(b"\0") if name)

    def tree_path_names_under(self, tree: str, directory: str) -> tuple[str, ...]:
        """Read only the pinned tree names selected by the directory pathspec."""
        paths = self._git(
            "ls-tree", "-r", "--name-only", "-z", tree, "--", f"{directory}/"
        )
        return tuple(path.decode("utf-8") for path in paths.split(b"\0") if path)

    def scoped_tree_path_names(self, tree: str, scope: str) -> tuple[str, ...]:
        """Read the NUL-delimited names in the selected tree scope."""
        names = self._git("ls-tree", "-r", "--name-only", "-z", tree, scope)
        return tuple(name.decode() for name in names.split(b"\0") if name)

    def has_tree_entry(self, tree: str, path: str) -> bool:
        name = repository_path(path)
        return bool(
            self._git(
                "--literal-pathspecs", "ls-tree", "-z", self._oid(tree), "--", name
            )
        )

    def has_regular_blob(self, tree: str, path: str) -> bool:
        """Check that a literal path names a regular blob in the exact tree."""
        name = repository_path(path)
        entry = self._git(
            "--literal-pathspecs", "ls-tree", "-z", self._oid(tree), "--", name
        )
        header, tab, observed = entry.partition(b"\t")
        return (
            bool(tab)
            and observed == os.fsencode(name) + b"\0"
            and re.fullmatch(
                rb"100(?:644|755) blob [0-9a-f]{%d}" % self.oid_length, header
            )
            is not None
        )

    def linear_blob_history(self, root: str, tip: str, path: str) -> Blobs:
        """Read the root and each path change without following a remote."""
        partial = self._run(
            "config",
            "--get-regexp",
            r"^(extensions\.partialclone|remote\..*\.promisor)$",
        )
        if partial.returncode != 1 or self.is_shallow():
            raise ValueError("Archive history requires a complete planning clone.")
        if self.is_ancestor(root, tip) is not True or self.first_parent_history(
            tip, after=root, merges_only=True
        ):
            raise ValueError("Archive history requires a linear anchored range.")
        changes = self.first_parent_history(tip, after=root, path=path)
        revisions = (root, *(row.decode("ascii") for row in changes))
        return self.read_blobs(revisions, (path,))

    def read_blobs(self, tree: str | Sequence[str], paths: Sequence[str]) -> Blobs:
        """Read paths in one tree, or a single path keyed by revision across history."""
        if isinstance(tree, str):
            oid = self._oid(tree)
            requests = {
                path: f"{oid}:{repository_path(path)}".encode("utf-8") for path in paths
            }
        else:
            (path,) = paths
            path = repository_path(path)
            requests = {oid: f"{self._oid(oid)}:{path}".encode() for oid in tree}
        if not requests:
            return {}

        response = self._git(
            "cat-file", "--batch", data=b"\n".join(requests.values()) + b"\n"
        )
        reader = BytesIO(response)
        result: dict[str, bytes | None] = {}
        for path, request in requests.items():
            header = reader.readline()
            if header == request + b" missing\n":
                result[path] = None
                continue
            parts = header.split()
            if len(parts) != 3 or parts[1] not in (b"blob", b"tree"):
                raise ValueError("Git returned an unsupported planning object")
            size = int(parts[2])
            if size < 0:
                raise ValueError("Git returned an invalid object size")
            content = reader.read(size)
            if len(content) != size or reader.read(1) != b"\n":
                raise ValueError("incomplete Git batch object")
            result[path] = content if parts[1] == b"blob" else None
        if reader.read(1):
            raise ValueError("unexpected data after the Git batch response")
        return result

    def read_changed_path_records(self, before: str, after: str) -> bytes:
        """Read exact NUL-delimited changed paths without rename detection."""
        return self._git(
            "diff-tree",
            "-r",
            "--no-renames",
            "--no-commit-id",
            "--name-only",
            "-z",
            before,
            after,
        )

    def read_ref_names(self, namespace: str) -> tuple[str, ...]:
        """Read names in the selected ref namespace in Git's listing order."""
        return tuple(
            self._git("for-each-ref", "--format=%(refname)", namespace)
            .decode()
            .splitlines()
        )

    def write_commit_with_parent(self, tree: str, parent: str, message: str) -> bytes:
        """Write an unreferenced commit with the exact tree, parent and message."""
        return self._git("commit-tree", tree, "-p", parent, "-m", message)

    def create_empty_root(self, message: str) -> Snapshot:
        """Write an empty tree and a parentless commit through the selected Git."""
        tree = self._oid(self._git("mktree", data=b"").decode("ascii").strip())
        revision = self._oid(
            self._git("commit-tree", tree, "-m", message).decode("ascii").strip()
        )
        return Snapshot(self.identity, revision, tree)

    def create_commit(
        self,
        base: Snapshot,
        writes: Blobs,
        operation_id: str,
        *,
        fixed_author_time: int | None = None,
    ) -> Snapshot:
        with TemporaryDirectory(prefix="aitm-planning-index-") as temp:
            index = Path(temp) / "index"
            self._git("read-tree", self._oid(base.tree), index=index)
            entries = []
            for path, content in writes.items():
                name = repository_path(path).encode("utf-8")
                if content is None:
                    header = b"0 " + (b"0" * self.oid_length)
                else:
                    blob = self._git(
                        "hash-object", "-w", "--stdin", data=content
                    ).strip()
                    header = b"100644 " + blob
                entries.append(header + b"\t" + name + b"\0")
            self._git(
                "update-index",
                "-z",
                "--index-info",
                data=b"".join(entries),
                index=index,
            )
            tree = self._oid(
                self._git("write-tree", index=index).strip().decode("ascii")
            )

        changed = self.read_changed_path_records(base.tree, tree)
        changed_paths = {path.decode("utf-8") for path in changed.split(b"\0") if path}
        if (
            not changed_paths.issubset(writes)
            or self.read_blobs(tree, tuple(writes)) != writes
        ):
            raise ValueError("staged Git tree differs from the approved writes")

        parent = self._oid(base.revision)
        subject = f"AITM operation {operation_id}"
        if fixed_author_time is None:
            commit = self.write_commit_with_parent(tree, parent, subject)
            revision = self._oid(commit.strip().decode("ascii"))
        else:
            identity = f"AITM <migration@aitm.invalid> {fixed_author_time} +0000"
            content = (
                f"tree {tree}\nparent {parent}\nauthor {identity}\n"
                f"committer {identity}\n\n{subject}\n"
            ).encode("utf-8")
            revision = self.write_commit_object(content)
        return Snapshot(self.identity, revision, tree)

    def compare_and_swap(self, new: str, expected: str) -> bool:
        result = self._run(
            "update-ref", "--no-deref", self.ref, self._oid(new), self._oid(expected)
        )
        if not result.returncode:
            return True
        if self.tip().revision != expected:
            return False
        raise GitCommandError("update-ref", result.stderr)

    def record_origin(self, snapshot: Snapshot, path: str) -> Snapshot:
        revision = self._git(
            "log",
            "-1",
            "--format=%H",
            self._oid(snapshot.revision),
            "--",
            repository_path(path),
        )
        return self.read_tree(revision.strip().decode("ascii"))

    def parent(self, snapshot: Snapshot) -> str:
        data = self._git(
            "rev-list", "--parents", "-n", "1", self._oid(snapshot.revision)
        )
        values = data.decode("ascii").split()
        if len(values) != 2:
            raise ValueError("operation commit must have exactly one parent")
        return self._oid(values[1])

    def commit_header_parents(self, revision: str) -> tuple[str, ...]:
        """Read parent identities from the native commit header."""
        return _commit_parents(self._git("cat-file", "commit", self._oid(revision)))

    def read_history_commits(
        self, revisions: Sequence[str]
    ) -> tuple[tuple[Snapshot, tuple[str, ...]], ...] | None:
        """Read pinned commit headers and tree identities, or request individual reads."""
        if type(self) is not Repository:
            return None
        try:
            commits = tuple(self._oid(revision) for revision in revisions)
            requests = "".join(
                f"contents {revision}\ninfo {revision}^{{tree}}\n"
                for revision in commits
            )
            response = BytesIO(
                self._git(
                    "--no-lazy-fetch",
                    "cat-file",
                    "--batch-command",
                    data=requests.encode("ascii"),
                )
            )
            observations = []
            for revision in commits:
                header = response.readline().split()
                if len(header) != 3 or header[:2] != [
                    revision.encode("ascii"),
                    b"commit",
                ]:
                    return None
                size = int(header[2])
                if size < 0 or size >= len(response.getbuffer()) - response.tell():
                    return None
                raw = response.read(size)
                if len(raw) != size or response.read(1) != b"\n":
                    return None

                tree_header = response.readline()
                metadata = tree_header.split()
                if (
                    not tree_header.endswith(b"\n")
                    or len(metadata) != 3
                    or metadata[1] != b"tree"
                    or int(metadata[2]) < 0
                    or raw.partition(b"\n")[0] != b"tree " + metadata[0]
                ):
                    return None
                tree = self._oid(metadata[0].decode("ascii"))
                observations.append(
                    (Snapshot(self.identity, revision, tree), _commit_parents(raw))
                )
            if response.read(1):
                return None
            return tuple(observations)
        except (GitCommandError, OSError, ValueError):
            return None

    def has_complete_history_objects(self, revision: str) -> bool:
        """Prove object presence locally without commit-graph or promisor shortcuts."""
        result = self._run(
            "--no-lazy-fetch",
            "-c",
            "core.commitGraph=false",
            "rev-list",
            "--objects",
            "--missing=error",
            "--quiet",
            self._oid(revision),
        )
        return result.returncode == 0

    def history_with_parents(
        self, revision: str, *, after: str | None = None
    ) -> list[list[str]]:
        """Read history and parent columns from oldest to newest."""
        if after is not None:
            revision = f"{self._oid(after)}..{self._oid(revision)}"
        raw = self._git("rev-list", "--reverse", "--topo-order", "--parents", revision)
        return [row.split() for row in raw.decode("ascii").splitlines()]

    def search_first_parent_history(
        self, revision: str, path: str, text: str
    ) -> list[str]:
        """List first-parent commits that change the text count at the selected path."""
        return (
            self._git(
                "log", "--first-parent", "--format=%H", "-S", text, revision, "--", path
            )
            .decode()
            .splitlines()
        )

    def first_parent_history(
        self,
        revision: str,
        *,
        after: str | None = None,
        path: str | None = None,
        merges_only: bool = False,
    ) -> list[bytes]:
        """List first-parent commits newest first, or path changes oldest first."""
        span = self._oid(revision)
        if after is not None:
            span = f"{self._oid(after)}..{span}"
        options = ["--merges", "-1"] if merges_only else []
        scope = []
        if path is not None:
            options.extend(("--full-history", "--reverse"))
            scope = ["--", repository_path(path)]
        return self._git(
            "rev-list", "--first-parent", *options, span, *scope
        ).splitlines()

    def read_commit_message(self, revision: str) -> bytes:
        return self._git("show", "-s", "--format=%B", revision)

    def replay_revisions(self, shared: str, original: str) -> list[str]:
        """List the local first-parent range in replay order."""
        raw = self._git(
            "rev-list", "--first-parent", "--reverse", f"{shared}..{original}"
        )
        return raw.decode().splitlines()

    def commit_subject(self, revision: str) -> str:
        """Read the native commit subject while preserving its trailing spaces."""
        return self._git("show", "-s", "--format=%s", revision).decode().rstrip("\n")
