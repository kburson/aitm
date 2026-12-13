"""Use the selected Core Git runtime for local refs and linked worktrees."""

import os
import re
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
class ContinuityRefState:
    """Object identities for one anchored planning continuity transition."""

    checkpoint: str | None
    valid: str | None
    writer: str | None
    marker: str | None


@dataclass(frozen=True, slots=True)
class GitRefAdapter:
    repository: Repository

    def common_directory(self, target: RefIdentity) -> Path:
        """Validate the literal target before resolving its clone-common directory."""
        self.repository._git("check-ref-format", target.name)
        return self.repository.common_directory()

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

    def compare_and_swap_refresh_pin(
        self, name: str, revision: str, expected: str | None
    ) -> None:
        """Update a refresh pin against its exact prior object or absence."""
        oid = rf"[0-9a-f]{{{self.repository.oid_length}}}"
        route = re.fullmatch(
            rf"refs/aitm/(?:policy/[0-9a-f]{{64}}/validated"
            rf"|code-pins/(?P<code>{oid})"
            rf"|recovery/c08-[0-9a-f]{{64}}/(?P<recovery>{oid}))",
            name,
        )
        if route is None:
            raise ValueError("a private refresh pin is required")
        pinned = route["code"] or route["recovery"]
        if pinned is not None and (revision != pinned or expected is not None):
            raise ValueError(
                "a retained refresh pin requires its named object and absence"
            )
        zero = "0" * self.repository.oid_length
        revision = self.repository._oid(revision)
        prior = zero if expected is None else self.repository._oid(expected)
        if revision == zero or expected == zero:
            raise ValueError("a refresh pin requires nonzero object identities")
        self.repository._git("update-ref", "--no-deref", name, revision, prior)

    def publish_continuity(
        self, route: str, expected: ContinuityRefState, proposed: ContinuityRefState
    ) -> None:
        """Atomically publish the journal and its three anchored continuity refs."""
        if re.fullmatch(r"[0-9a-f]{64}", route) is None:
            raise ValueError("a literal continuity route is required")
        if proposed.checkpoint is None or proposed.marker is None:
            raise ValueError("continuity publication requires a checkpoint and marker")
        if expected.writer is not None and proposed.writer is None:
            raise ValueError("continuity publication cannot delete the planning ref")
        prefix = f"refs/aitm/planning/{route}"
        writer = RefIdentity(self.repository.ref).name
        changes = (
            (f"{prefix}/checkpoint", expected.checkpoint, proposed.checkpoint),
            (f"{prefix}/valid", expected.valid, proposed.valid),
            (writer, expected.writer, proposed.writer),
            (f"{prefix}/journal", expected.marker, proposed.marker),
        )
        zero = "0" * self.repository.oid_length
        commands = ["start"]
        for ref, prior, current in changes:
            if prior is not None:
                prior = self.repository._oid(prior)
            if current is not None:
                current = self.repository._oid(current)
            if zero in (prior, current):
                raise ValueError("use None to require an absent continuity ref")
            commands.append("option no-deref")
            if prior == current:
                commands.append(f"verify {ref} {prior or zero}")
            elif current is None:
                commands.append(f"delete {ref} {prior}")
            else:
                commands.append(f"update {ref} {current} {prior or zero}")
        commands.extend(("prepare", "commit", ""))
        self.repository._git(
            "update-ref", "--stdin", data="\n".join(commands).encode("utf-8")
        )

    def apply_transaction(
        self,
        updates: Sequence[RefUpdate],
        *,
        verifications: Sequence[tuple[RefIdentity, str]] = (),
    ) -> None:
        """Apply updates and exact read conditions in one native ref transaction."""
        targets = [update.ref for update in updates] + [ref for ref, _ in verifications]
        if not updates or len(set(targets)) != len(targets):
            raise ValueError("a ref transaction requires updates and distinct targets")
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
        for ref, expected in verifications:
            expected = self.repository._oid(expected)
            if not expected.strip("0"):
                raise ValueError("a ref verification requires a nonzero revision")
            commands.extend(("option no-deref", f"verify {ref.name} {expected}"))
        commands.extend(("prepare", "commit", ""))
        self.repository._git(
            "update-ref", "--stdin", data=os.fsencode("\n".join(commands))
        )
