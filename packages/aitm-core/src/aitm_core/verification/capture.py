"""Capture exact tracked and extra bytes in a private, read-only export."""

import os
import stat
from collections.abc import Iterator
from hashlib import sha256
from pathlib import Path, PurePosixPath
from typing import Literal

from aitm_core.config import PolicySnapshot, resolve_policy
from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import BindingPurpose, SourceSnapshot
from aitm_core.models.binding import Binding, StoryRef, allows_authored
from aitm_core.models.common import RefObservation, RefreshResult
from aitm_core.models.operations import repository_path, story_event_path
from aitm_core.models.verification import (
    CapturedInput,
    CapturedInputs,
    CaptureManifest,
    DeliverableArtifact,
    RecoveryCapture,
)
from aitm_core.reducers.evidence import qualify_deliverable_holder
from aitm_core.services import PolicyPreflight
from aitm_core.store.bundle_filesystem import BUNDLE_FILESYSTEM
from aitm_core.store.deliverable_binding import observe_deliverable_source
from aitm_core.store.fetch import _direct_ref, _is_ancestor
from aitm_core.store.installation import Installation
from aitm_core.store.objects import GitCommandError
from aitm_core.store.workspace import Workspace, read_stable_workspace
from aitm_core.store.workspace_filesystem import ChangedFile, FileInfo, NotRegularFile
from aitm_core.verification.recovery import (
    capture_pin,
    recovery_material,
    require_recovery_holder,
)


class CaptureUnavailable(ValueError):
    """An exact private export could not be qualified."""


def _relative(value: str) -> str:
    try:
        path = repository_path(value)
    except ValueError as error:
        raise CaptureUnavailable(f"Unsafe capture path: {value!r}.") from error
    if any(part.casefold() == ".git" for part in path.split("/")):
        raise CaptureUnavailable(f"Unsafe capture path: {value!r}.")
    return path


def _check_outputs(path: str, roots: tuple[str, ...]) -> None:
    if any(
        path == root or path.startswith(root + "/") or root.startswith(path + "/")
        for root in roots
    ):
        raise CaptureUnavailable(
            f"Declared output roots overlap captured input {path}."
        )


def _outside_worktrees(installation: Installation, path: Path) -> None:
    repo = installation.repository
    worktrees = (
        BUNDLE_FILESYSTEM.resolve(
            Path(os.fsdecode(row.removeprefix(b"worktree "))), strict=False
        )
        for row in repo.read_worktree_records().split(b"\0")
        if row.startswith(b"worktree ")
    )
    if any(path.is_relative_to(worktree) for worktree in worktrees):
        raise CaptureUnavailable(
            "The export parent must be outside registered worktrees."
        )


def _source(
    installation: Installation,
    binding: Binding,
    policy: PolicySnapshot,
    deliverable: DeliverableArtifact | None = None,
) -> SourceSnapshot:
    repo = installation.repository
    purpose = (
        BindingPurpose.IMPLEMENTATION
        if deliverable is None
        else BindingPurpose.DELIVERABLE
    )
    if (
        binding.purpose != purpose
        or not isinstance(binding.scope, StoryRef)
        or binding.source is None
        or (binding.branch is None) != (deliverable is not None)
        or binding.attempt is None
        or Workspace(installation).require(
            binding.scope, binding.identity, binding.generation, binding.session
        )
        != binding
    ):
        raise CaptureUnavailable(
            f"Capture requires the exact current {purpose} binding."
        )
    code_ref = installation.validated_code_ref or installation.store.code_default_ref
    if _direct_ref(repo, code_ref) != policy.revision:
        raise CaptureUnavailable("The committed capture policy is stale.")
    admitted = RefObservation(
        ref=installation.code_remote_ref or installation.store.code_default_ref,
        remote=installation.code_remote,
        observed_commit=policy.revision,
    )
    if (
        resolve_policy(installation, RefreshResult(local=admitted)) != policy
        or policy.writes_fenced
    ):
        raise CaptureUnavailable(
            "The capture policy disagrees with the committed policy."
        )
    if deliverable is not None:
        path = story_event_path(binding.scope.story)
        raw = repo.read_blobs(repo.tip().tree, (path,))[path]
        if (
            not raw
            or repo.read_tree(binding.source.commit).tree != binding.source.tree
            or not qualify_deliverable_holder(
                fold(raw.splitlines(keepends=True), core_reducers()),
                binding,
                authority_store=installation.store.store_uuid,
                authority_ref=repo.ref,
            )
        ):
            raise CaptureUnavailable(
                "Capture requires the retained deliverable holder and exact source."
            )
        return binding.source
    commit = _direct_ref(repo, binding.branch)
    head = repo._run("symbolic-ref", "-q", "HEAD")
    if (
        commit is None
        or head.returncode
        or head.stdout.strip().decode() != binding.branch
        or _is_ancestor(repo, binding.source.commit, commit) is not True
    ):
        raise CaptureUnavailable(
            "Capture requires the exact bound branch and source lineage."
        )
    tracked = repo.read_index_status_records().split(b"\0")
    if (
        any(row[:1] == b"S" or row[:1].islower() for row in tracked)
        or repo._run(
            "--no-optional-locks",
            "diff",
            "--quiet",
            "--no-ext-diff",
            "--ignore-submodules=none",
            commit,
            "--",
        ).returncode
    ):
        raise CaptureUnavailable(
            "The bound source has dirty or unqualified tracked paths."
        )
    return SourceSnapshot(commit=commit, tree=repo.read_tree(commit).tree)


def _observed_source(installation, binding, policy, deliverable):
    if deliverable is None:
        return _source(installation, binding, policy)
    return _source(installation, binding, policy, deliverable)


def _tracked(installation: Installation, source: SourceSnapshot) -> dict[str, bool]:
    tree = installation.repository.read_tree_entries(source.tree, full_tree=False)
    paths = {}
    for raw in tree.split(b"\0"):
        if not raw:
            continue
        header, name = raw.split(b"\t", 1)
        mode, kind, _ = header.split()
        path = _relative(name.decode())
        if kind != b"blob" or mode not in {b"100644", b"100755"}:
            raise CaptureUnavailable(f"Expected a regular tracked file at {path}.")
        paths[path] = mode == b"100755"
    return paths


def _tracked_files(
    installation: Installation, source: SourceSnapshot, tracked: dict[str, bool]
) -> Iterator[tuple[CapturedInput, bytes]]:
    paths = tuple(tracked)
    for offset in range(0, len(paths), 128):
        blobs = installation.repository.read_blobs(
            source.tree, paths[offset : offset + 128]
        )
        for path, data in blobs.items():
            if data is None:
                raise CaptureUnavailable(f"Pinned tracked bytes are missing at {path}.")
            yield _entry(path, "tracked", data, tracked[path]), data


def _extra_paths(installation: Installation, declarations: tuple[str, ...]) -> set[str]:
    if not declarations:
        return set()
    paths = tuple(
        row.decode()
        for row in installation.repository.read_cached_and_untracked_names().split(
            b"\0"
        )
        if row
    )
    return _matching_paths(declarations, paths)


def _matching_paths(declarations, paths):
    entries = tuple(PurePosixPath(path) for path in paths)
    selected = set()
    for declaration in declarations:
        pattern = _relative(declaration)
        matches = {
            path.as_posix()
            for path in entries
            if path.full_match(pattern, case_sensitive=True)
        }
        if not matches:
            raise CaptureUnavailable(f"Declared input {pattern!r} matched no files.")
        selected.update(_relative(match) for match in matches)
    return selected


def _selected_extras(installation, binding, declarations, tracked, deliverable):
    if deliverable is None:
        return _extra_paths(installation, declarations) - tracked
    path = _relative(deliverable.path)
    allowed = {
        item.path for item in binding.paths if allows_authored(binding.scope, item.path)
    }
    if path not in allowed or path in tracked:
        raise CaptureUnavailable("The deliverable must be an exact bound extra input.")
    return (_matching_paths(declarations, tracked | allowed) | {path}) - tracked


def _read_extra(root: Path, path: str) -> tuple[bytes, bool]:
    try:
        return read_stable_workspace(root, path)
    except NotRegularFile as error:
        raise CaptureUnavailable(f"Expected a regular extra file at {path}.") from error
    except ChangedFile as error:
        raise CaptureUnavailable(f"Declared extra input changed at {path}.") from error
    except OSError as error:
        raise CaptureUnavailable(
            f"Cannot read a contained regular extra file at {path}."
        ) from error


def _write(root: Path, path: str, data: bytes, executable: bool) -> None:
    BUNDLE_FILESYSTEM.write(root, path, data, mode=0o555 if executable else 0o444)


def _entry(
    path: str, origin: Literal["tracked", "extra"], data: bytes, executable: bool
) -> CapturedInput:
    return CapturedInput(
        path=path, origin=origin, digest=sha256(data).hexdigest(), executable=executable
    )


def _stable_extras(
    installation, binding, declarations, tracked, expected, deliverable=None
):
    paths = _selected_extras(installation, binding, declarations, tracked, deliverable)
    if paths != expected.keys():
        raise CaptureUnavailable("Declared extra input membership changed.")
    for path in paths:
        data, executable = _read_extra(Path(binding.worktree), path)
        if _entry(path, "extra", data, executable) != expected[path]:
            raise CaptureUnavailable(f"Declared extra input changed at {path}.")


def _discard(directory: Path) -> None:
    BUNDLE_FILESYSTEM.discard(directory)


def _manifest(
    installation: Installation,
    binding: Binding,
    policy: PolicySnapshot,
    source: SourceSnapshot,
    output_roots: tuple[str, ...],
    entries: tuple[CapturedInput, ...],
    deliverable: DeliverableArtifact | None = None,
    recovery: RecoveryCapture | None = None,
) -> CaptureManifest:
    assert isinstance(binding.scope, StoryRef)
    return CaptureManifest(
        authority_store=installation.store.store_uuid,
        story=binding.scope.story,
        attempt=binding.attempt,
        binding=binding.identity,
        generation=binding.generation,
        branch=binding.branch,
        source=source,
        policy=SourceSnapshot(commit=policy.revision, tree=policy.tree),
        policy_digest=policy.source.digest,
        declarations=tuple(policy.config.test.inputs),
        output_roots=output_roots,
        entries=entries,
        deliverable=deliverable,
        recovery=recovery,
    )


def capture_inputs(
    installation: Installation,
    binding: Binding,
    policy: PolicySnapshot,
    *,
    parent: Path | None = None,
    output_roots: tuple[str, ...] = (),
    deliverable: DeliverableArtifact | None = None,
    checked: PolicyPreflight | None = None,
) -> CapturedInputs:
    """Copy and seal inputs from the exact bound worktree without admitting execution."""
    directory = None
    try:
        parent = BUNDLE_FILESYSTEM.resolve(
            parent if parent is not None else BUNDLE_FILESYSTEM.temp_parent()
        )
        _outside_worktrees(installation, parent)
        roots = tuple(sorted({_relative(root) for root in output_roots}))
        declarations = tuple(policy.config.test.inputs)
        with Workspace(installation).lock():
            recovery = None
            if binding.purpose == BindingPurpose.EVIDENCE:
                if (
                    checked is None
                    or checked.policy != policy
                    or deliverable is not None
                ):
                    raise CaptureUnavailable(
                        "Recovery capture requires exact published authority."
                    )
                holder = require_recovery_holder(
                    installation, checked, installation.repository.tip(), binding
                )
                source, recovery = holder.work_pin.work, capture_pin(holder)
            if deliverable is not None and (
                checked is None
                or checked.policy != policy
                or binding.source is None
                or observe_deliverable_source(
                    installation, binding.source, checked=checked
                )
                != binding.source
            ):
                raise CaptureUnavailable(
                    "A fresh authenticated deliverable capture is required."
                )
            if recovery is None:
                source = _observed_source(installation, binding, policy, deliverable)
            tracked = _tracked(installation, source)
            extras = (
                _selected_extras(
                    installation, binding, declarations, tracked.keys(), deliverable
                )
                if recovery is None
                else set()
            )
            for path in {*tracked, *extras}:
                _check_outputs(path, roots)
            directory = BUNDLE_FILESYSTEM.create_capture(parent)
            exported = directory / "source"
            entries = {}
            for entry, data in _tracked_files(installation, source, tracked):
                _write(exported, entry.path, data, entry.executable)
                entries[entry.path] = entry
            for path in sorted(extras):
                data, executable = _read_extra(Path(binding.worktree), path)
                _write(exported, path, data, executable)
                entries[path] = _entry(path, "extra", data, executable)
            if recovery is None:
                _stable_extras(
                    installation,
                    binding,
                    declarations,
                    tracked.keys(),
                    {path: entries[path] for path in extras},
                    deliverable,
                )
                current = _observed_source(installation, binding, policy, deliverable)
            else:
                current, pin = recovery_material(installation, binding, policy)
                if pin != recovery:
                    raise CaptureUnavailable(
                        "The recovery holder changed during capture."
                    )
            if current != source:
                raise CaptureUnavailable("The exact source changed during capture.")
            manifest = _manifest(
                installation,
                binding,
                policy,
                source,
                roots,
                tuple(entries[path] for path in sorted(entries)),
                deliverable,
                recovery,
            )
            _write(directory, "manifest.json", manifest.content, False)
            BUNDLE_FILESYSTEM.seal(exported)
            return CapturedInputs(directory, manifest)
    except (OSError, GitCommandError, ValueError) as error:
        if directory is not None:
            _discard(directory)
        raise CaptureUnavailable(str(error)) from error


def _sealed_file(info: FileInfo, mode: int) -> bool:
    return (
        stat.S_ISREG(info.mode) and info.links == 1 and stat.S_IMODE(info.mode) == mode
    )


def _check_export(capture: CapturedInputs) -> bool:
    expected_directories = {
        part.as_posix()
        for entry in capture.manifest.entries
        for part in PurePosixPath(entry.path).parents
        if part.parts
    }
    with BUNDLE_FILESYSTEM.open(capture.source_directory) as exported:
        if exported.info.mode & 0o222:
            return False
        inventory = exported.inventory()
        directories = {
            path for path, info in inventory.items() if stat.S_ISDIR(info.mode)
        }
        if (
            directories != expected_directories
            or inventory.keys() - directories
            != {entry.path for entry in capture.manifest.entries}
            or any(inventory[path].mode & 0o222 for path in directories)
        ):
            return False
        for entry in capture.manifest.entries:
            expected = inventory[entry.path]
            if not _sealed_file(expected, 0o555 if entry.executable else 0o444):
                return False
            observed = exported.read(entry.path)
            if (
                observed.info != expected
                or sha256(observed.data).hexdigest() != entry.digest
            ):
                return False
    return True


def _manifest_matches(installation, binding, policy, manifest, roots, source):
    if manifest != _manifest(
        installation,
        binding,
        policy,
        source,
        roots,
        manifest.entries,
        manifest.deliverable,
        manifest.recovery,
    ):
        return False
    tracked = _tracked(installation, source)
    original = {
        entry.path: entry for entry in manifest.entries if entry.origin == "tracked"
    }
    if original.keys() != tracked.keys() or any(
        pinned != original[pinned.path]
        for pinned, _ in _tracked_files(installation, source, tracked)
    ):
        return False
    for entry in manifest.entries:
        _check_outputs(entry.path, roots)
    if manifest.recovery is not None:
        return recovery_material(installation, binding, policy) == (
            source,
            manifest.recovery,
        )
    extras = {
        entry.path: entry for entry in manifest.entries if entry.origin == "extra"
    }
    _stable_extras(
        installation,
        binding,
        manifest.declarations,
        tracked.keys(),
        extras,
        manifest.deliverable,
    )
    return (
        _observed_source(installation, binding, policy, manifest.deliverable) == source
    )


def _manifest_source(installation, binding, policy, manifest):
    if manifest.recovery is not None:
        return recovery_material(installation, binding, policy)[0]
    return _observed_source(installation, binding, policy, manifest.deliverable)


def manifest_applicable(
    installation: Installation,
    binding: Binding,
    policy: PolicySnapshot,
    manifest: CaptureManifest,
) -> bool:
    """Recheck retained manifest coordinates and all live inputs without an export."""
    try:
        source = _manifest_source(installation, binding, policy, manifest)
        return _manifest_matches(
            installation, binding, policy, manifest, manifest.output_roots, source
        )
    except (OSError, GitCommandError, ValueError):
        return False


def capture_applicable(
    installation: Installation,
    binding: Binding,
    policy: PolicySnapshot,
    capture: CapturedInputs,
    *,
    output_roots: tuple[str, ...] | None = None,
) -> bool:
    """Recheck exact current inputs and the sealed export for downstream admission."""
    try:
        manifest = capture.manifest
        source = _manifest_source(installation, binding, policy, manifest)
        roots = manifest.output_roots if output_roots is None else output_roots
        roots = tuple(sorted({_relative(root) for root in roots}))
        if BUNDLE_FILESYSTEM.resolve(capture.directory) != capture.directory:
            return False
        with BUNDLE_FILESYSTEM.open(capture.directory) as directory:
            if directory.info.mode & 0o077:
                return False
            receipt = directory.read("manifest.json")
            if (
                not _sealed_file(receipt.info, 0o444)
                or receipt.data != manifest.content
            ):
                return False
        if not _check_export(capture):
            return False
        _outside_worktrees(installation, capture.directory)
        return _manifest_matches(installation, binding, policy, manifest, roots, source)
    except (OSError, GitCommandError, ValueError):
        return False
