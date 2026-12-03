"""Install cooperative Git hook backstops in the configured hooks directory."""

import os
import subprocess
import sys
from dataclasses import dataclass
from errno import ENOEXEC
from pathlib import Path
from shlex import quote, split
from typing import Protocol

from aitm_core.models.common import LocalOutcome
from aitm_core.setup.journal import state_directory
from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.installation import Installation
from aitm_core.store.managed_files import MANAGED_FILES, ManagedEntry, ManagedFiles
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.validation import validate_history
from aitm_core.store.workspace_filesystem import NotRegularFile

NAMES = ("pre-commit", "pre-merge-commit", "pre-push")
MARKER = b"#!/bin/sh\n# AITM Core managed hook v1\n"
ROOT_IGNORE = b"/.aitm/"
IGNORE_COMMANDS = (
    "git add -- .gitignore",
    'git commit -m "Ignore root AITM workspace data" -- .gitignore',
)


@dataclass(frozen=True, slots=True)
class HookReport:
    path: Path
    installed: tuple[str, ...]
    chained: tuple[str, ...]


def _hooks_directory(repo: Repository) -> Path:
    return Path(
        os.fsdecode(
            repo._git(
                "rev-parse", "--path-format=absolute", "--git-path", "hooks"
            ).removesuffix(b"\n")
        )
    )


def _backup(path: Path) -> Path:
    return path.with_name(f".{path.name}.aitm-original")


def _wrapper(name: str) -> bytes:
    return (
        MARKER
        + (
            f'exec {quote(sys.executable)} -m aitm_core.setup.hooks {name} "$0" "$@"\n'
        ).encode()
    )


def _owned(entry: ManagedEntry | None, name: str) -> bool:
    if entry is None or not entry.executable:
        return False
    payload = entry.content
    suffix = f' -m aitm_core.setup.hooks {name} "$0" "$@"\n'.encode()
    if not payload.startswith(MARKER) or not payload.endswith(suffix):
        return False
    try:
        prefix = payload[len(MARKER) : -len(suffix)].decode()
        command, interpreter = split(prefix)
    except (ValueError, UnicodeError):
        return False
    return (
        command == "exec"
        and Path(interpreter).is_absolute()
        and prefix == f"exec {quote(interpreter)}"
    )


def install_hooks(
    repo: Repository, *, files: ManagedFiles = MANAGED_FILES
) -> HookReport:
    """Keep core.hooksPath and every original hook, then activate an exact wrapper."""
    configured = _hooks_directory(repo)
    directory = files.configured_hooks_directory(configured)
    with files.lock(directory / ".aitm-install.lock"):
        for name in NAMES:
            path = directory / name
            original = _backup(path)
            wrapper = _wrapper(name)
            try:
                current = files.snapshot(path)
            except NotRegularFile:
                raise ValueError(
                    f"Cannot safely chain the non-regular hook at {path}."
                ) from None
            if _owned(current, name):
                if current.content != wrapper:
                    files.publish(path, wrapper, 0o755, observed=current)
                continue
            if current is not None and current.content.startswith(MARKER):
                raise ValueError(
                    f"Repair or remove the changed AITM hook at {path} before reinstalling."
                )
            try:
                saved = files.snapshot(original)
            except NotRegularFile:
                raise ValueError(f"Hook backup already exists at {original}.") from None
            if saved is not None:
                if current is None or not current.same_file(saved):
                    raise ValueError(f"Hook backup already exists at {original}.")
            elif current is not None:
                current = files.backup(path, original, observed=current)
            files.publish(path, wrapper, 0o755, observed=current)
    return inspect_hooks(repo, files=files)


def inspect_hooks(
    repo: Repository, *, files: ManagedFiles = MANAGED_FILES
) -> HookReport:
    configured = _hooks_directory(repo)
    directory = files.configured_hooks_directory(configured)
    installed, chained = [], []
    for name in NAMES:
        path = directory / name
        try:
            if not _owned(files.snapshot(path), name):
                continue
            installed.append(name)
            original = files.snapshot(_backup(path))
        except NotRegularFile:
            continue
        if original is not None and original.executable:
            chained.append(name)
    return HookReport(configured, tuple(installed), tuple(chained))


def ignore_proposal(content: bytes) -> bytes:
    if ROOT_IGNORE in content.splitlines():
        return content
    newline = b"\r\n" if b"\r\n" in content else b"\n"
    boundary = newline if content and not content.endswith(newline) else b""
    return content + boundary + ROOT_IGNORE + newline


def prepare_ignore(repo: Repository, *, files: ManagedFiles = MANAGED_FILES) -> bool:
    path = repo.root / ".gitignore"
    try:
        current = files.snapshot(path)
    except NotRegularFile:
        raise ValueError(
            "Cannot safely update a non-regular root .gitignore."
        ) from None
    original = current.content if current is not None else b""
    result = ignore_proposal(original)
    if result == original:
        return False
    mode = current.mode if current is not None else 0o644
    files.publish(path, result, mode, observed=current)
    return True


def ignore_landing_commands(
    repo: Repository, *, files: ManagedFiles = MANAGED_FILES
) -> tuple[str, ...]:
    path = ".gitignore"
    head = repo._git("rev-parse", "--verify", "HEAD").strip().decode()
    committed = repo.read_blobs(repo.read_tree(head).tree, (path,))[path]
    current = files.snapshot(repo.root / path)
    if current is None:
        raise FileNotFoundError(repo.root / path)
    return IGNORE_COMMANDS if current.content != committed else ()


def push_updates(
    data: bytes, planning_ref: str, oid_length: int
) -> tuple[tuple[str, str], ...]:
    """Parse Git's four-column pre-push protocol and select the literal target."""
    import re

    updates = []
    for row in data.splitlines():
        columns = row.split()
        if len(columns) != 4:
            raise ValueError("Malformed Git pre-push update.")
        _, local, target, remote = columns
        if target != planning_ref.encode():
            continue
        for oid in (local, remote):
            if not re.fullmatch(rb"[0-9a-f]{%d}" % oid_length, oid):
                raise ValueError("Malformed Git pre-push object identity.")
        updates.append((local.decode(), remote.decode()))
    return tuple(updates)


def _guard(installation: Installation, hook: str, data: bytes) -> None:
    repo = installation.repository
    target = installation.store.planning_ref
    if hook != "pre-push":
        head = repo._run("symbolic-ref", "-q", "HEAD")
        if head.returncode not in (0, 1):
            raise GitCommandError("symbolic-ref", head.stderr)
        if head.stdout.strip() == target.encode():
            raise ValidationRejected(
                f"Ordinary commits to the planning ref {target} are refused."
            )
        return
    zero = "0" * repo.oid_length
    for new, old in push_updates(data, target, repo.oid_length):
        if new == zero:
            raise ValidationRejected(
                f"Deletion of the planning ref {target} is refused."
            )
        if (
            old != zero
            and repo._run("merge-base", "--is-ancestor", old, new).returncode
        ):
            raise ValidationRejected(
                f"Planning ref {target} requires a proven fast-forward."
            )
        anchor = installation.store
        if installation.validated_code_ref is not None:
            anchor = anchor.model_copy(
                update={"code_default_ref": installation.validated_code_ref}
            )
        report = validate_history(anchor, new, repository=repo)
        if report.outcome != LocalOutcome.COMPLETED:
            raise ValidationRejected(
                f"Invalid planning ref update. {report.reason or report.outcome}"
            )


class GitHooks:
    def install(self, context: Installation) -> tuple[str, ...]:
        repo = context.repository
        report = install_hooks(repo)
        head = repo._run("symbolic-ref", "-q", "HEAD")
        commands = ()
        if head.stdout.strip() == context.store.code_default_ref.encode():
            prepare_ignore(repo)
            commands = ignore_landing_commands(repo)
        return (
            f"Installed AITM Git hooks in {report.path}.",
            *(f"Chained existing {name} hook." for name in report.chained),
            *commands,
        )


class HookRunner(Protocol):
    def run(self, original: Path, arguments: list[str], stdin: bytes | None) -> int: ...


class NativeHookRunner:
    """Run a chained hook with Git's arguments, environment and streams."""

    def run(self, original: Path, arguments: list[str], stdin: bytes | None) -> int:
        if not os.access(original, os.X_OK) or not original.is_file():
            return 0
        command = [str(original.absolute()), *arguments]
        try:
            return subprocess.run(command, input=stdin, check=False).returncode
        except OSError as error:
            if error.errno != ENOEXEC:
                raise
            return subprocess.run(
                ["/bin/sh", *command], input=stdin, check=False
            ).returncode


_NATIVE_HOOKS = NativeHookRunner()


def _execute(
    hook: str,
    wrapper: Path,
    arguments: list[str],
    *,
    runner: HookRunner = _NATIVE_HOOKS,
) -> int:
    from aitm_core.setup.init import _active_installation

    repo = Repository(Path.cwd(), "refs/heads/aitm-hook-probe")
    data = sys.stdin.buffer.read() if hook == "pre-push" else b""
    descriptor = state_directory(repo) / "installation.json"
    if descriptor.exists() or descriptor.is_symlink():
        installation, _ = _active_installation(repo)
        _guard(installation, hook, data)
    return runner.run(_backup(wrapper), arguments, data if hook == "pre-push" else None)


def main() -> int:
    hook, wrapper, *arguments = sys.argv[1:]
    if hook not in NAMES:
        return 1
    try:
        return _execute(hook, Path(wrapper), arguments)
    except (ValueError, OSError, GitCommandError, ValidationRejected) as error:
        print(f"AITM hook refused. {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
