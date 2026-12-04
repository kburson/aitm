"""Use the selected Core Git runtime for local refs and linked worktrees."""

import os
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

from aitm_core.store.objects import GitCommandError, Repository


@dataclass(frozen=True, slots=True)
class RefIdentity:
    name: str

    def __post_init__(self) -> None:
        components = self.name.split("/")
        if (
            not self.name.startswith("refs/")
            or self.name.endswith(".")
            or ".." in self.name
            or "@{" in self.name
            or any(
                not part or part.startswith(".") or part.endswith(".lock")
                for part in components
            )
            or any(
                ord(char) <= 32 or ord(char) == 127 or char in "~^:?*[\\"
                for char in self.name
            )
        ):
            raise ValueError("a fully qualified literal ref is required")


@dataclass(frozen=True, slots=True)
class Worktree:
    path: Path
    branch: RefIdentity | None


@dataclass(frozen=True, slots=True)
class RefUpdate:
    """Replace the exact old object, or create a ref when expected is None."""

    ref: RefIdentity
    revision: str
    expected: str | None


@dataclass(frozen=True, slots=True)
class GitRefAdapter:
    repository: Repository

    def common_directory(self, target: RefIdentity) -> Path:
        """Validate the literal target before resolving its clone-common directory."""
        self.repository._git("check-ref-format", target.name)
        common = self.repository._git(
            "rev-parse", "--path-format=absolute", "--git-common-dir"
        )
        return Path(os.fsdecode(common.removesuffix(b"\n")))

    def worktrees(self) -> tuple[Worktree, ...]:
        raw = self.repository._git("worktree", "list", "--porcelain", "-z")
        if not raw:
            return ()
        if not raw.endswith(b"\0\0"):
            raise GitCommandError("worktree", b"invalid worktree listing")
        result = []
        for entry in raw.removesuffix(b"\0\0").split(b"\0\0"):
            path, *fields = entry.split(b"\0")
            if not path.startswith(b"worktree ") or len(path) == len(b"worktree "):
                raise GitCommandError("worktree", b"invalid worktree listing")
            branches = [
                field.removeprefix(b"branch ")
                for field in fields
                if field.startswith(b"branch ")
            ]
            detached_or_bare = b"detached" in fields or b"bare" in fields
            if (
                b"branch" in fields
                or any(field.startswith(b"worktree ") for field in fields)
                or len(branches) > 1
                or bool(branches) == detached_or_bare
            ):
                raise GitCommandError("worktree", b"invalid worktree listing")
            try:
                branch = RefIdentity(os.fsdecode(branches[0])) if branches else None
            except ValueError as error:
                raise GitCommandError("worktree", b"invalid worktree branch") from error
            result.append(
                Worktree(Path(os.fsdecode(path[len(b"worktree ") :])), branch)
            )
        return tuple(result)

    def checked_out_paths(self, branch: RefIdentity) -> tuple[Path, ...]:
        return tuple(tree.path for tree in self.worktrees() if tree.branch == branch)

    def revision(self, target: RefIdentity) -> str | None:
        observed = self.repository._run("rev-parse", "--quiet", "--verify", target.name)
        if observed.returncode == 1:
            return None
        if observed.returncode:
            raise GitCommandError("rev-parse", observed.stderr)
        return self.repository._oid(observed.stdout.strip().decode("ascii"))

    def read_blob(self, target: RefIdentity) -> bytes:
        """Read blob bytes addressed by the selected literal ref."""
        return self.repository._git("cat-file", "blob", target.name)

    def apply_transaction(self, updates: Sequence[RefUpdate]) -> None:
        """Apply the whole batch against literal refs, raising on rejection."""
        if not updates or len({update.ref for update in updates}) != len(updates):
            raise ValueError("a ref transaction requires distinct updates")
        commands = ["start"]
        for update in updates:
            name = update.ref.name
            revision = self.repository._oid(update.revision)
            if not revision.strip("0"):
                raise ValueError("a ref transaction requires a nonzero revision")
            commands.append("option no-deref")
            if update.expected is None:
                commands.append(f"create {name} {revision}")
            else:
                expected = self.repository._oid(update.expected)
                if not expected.strip("0"):
                    raise ValueError("use None to require an absent ref")
                commands.append(f"update {name} {revision} {expected}")
        commands.extend(("prepare", "commit", ""))
        self.repository._git(
            "update-ref", "--stdin", data=os.fsencode("\n".join(commands))
        )
