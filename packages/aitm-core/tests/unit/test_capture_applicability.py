"""Verify current inputs and the sealed export against a retained manifest."""

import os
import stat
from contextlib import contextmanager
from dataclasses import dataclass, replace
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import pytest

from aitm_core.config import CommittedFile
from aitm_core.models.attempts import BindingPurpose, SourceSnapshot
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import StoreAnchor
from aitm_core.models.verification import CapturedInput, CapturedInputs, CaptureManifest
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.verification import capture

SOURCE = SourceSnapshot(commit="a" * 40, tree="b" * 40)
POLICY = SourceSnapshot(commit="c" * 40, tree="d" * 40)
TRACKED_PATH = "bin/check"
TRACKED_BYTES = b"#!/bin/sh\nexit 0\n"
EXTRA_PATH = "settings.json"
EXTRA_BYTES = b'{"enabled":true}\n'


class ObservedRepository:
    read_worktree_records = Repository.read_worktree_records
    read_tree_entries = Repository.read_tree_entries
    read_cached_and_untracked_names = Repository.read_cached_and_untracked_names

    def __init__(self, checkout):
        self.worktrees = (checkout,)
        self.tracked = {TRACKED_PATH: (True, TRACKED_BYTES)}
        self.inventory = (TRACKED_PATH, EXTRA_PATH)

    def _git(self, *args):
        if args == ("ls-tree", "-r", "-z", SOURCE.tree):
            return b"".join(
                f"{'100755' if executable else '100644'} blob {'e' * 40}\t{path}\0".encode()
                for path, (executable, _) in self.tracked.items()
            )
        if args == ("ls-files", "--cached", "--others", "-z"):
            return b"".join(os.fsencode(path) + b"\0" for path in self.inventory)
        if args == ("worktree", "list", "--porcelain", "-z"):
            return b"".join(
                b"worktree " + os.fsencode(path) + b"\0\0" for path in self.worktrees
            )
        raise AssertionError(f"Unexpected repository observation {args!r}")

    def read_blobs(self, tree, paths):
        assert tree == SOURCE.tree
        return {path: self.tracked[path][1] for path in paths}


@dataclass
class CurrentInputs:
    installation: SimpleNamespace
    binding: Binding
    policy: SimpleNamespace
    manifest: CaptureManifest
    repository: ObservedRepository
    checkout: Path

    def retained(self, manifest=None):
        return capture.manifest_applicable(
            self.installation, self.binding, self.policy, manifest or self.manifest
        )

    def exported(self, export, **kwargs):
        return capture.capture_applicable(
            self.installation, self.binding, self.policy, export, **kwargs
        )


@pytest.fixture
def current(tmp_path, monkeypatch):
    checkout = tmp_path / "checkout"
    checkout.mkdir()
    (checkout / EXTRA_PATH).write_bytes(EXTRA_BYTES)
    (checkout / EXTRA_PATH).chmod(0o600)
    repository = ObservedRepository(checkout)
    anchor = StoreAnchor(
        store_uuid="test-store",
        code_default_ref="refs/heads/main",
        planning_ref="refs/heads/planning",
        planning_remote=None,
        root_commit="e" * 40,
    )
    installation = SimpleNamespace(repository=repository, store=anchor)
    binding = Binding(
        identity="binding",
        generation=4,
        anchor=anchor,
        scope=StoryRef(story=640),
        purpose=BindingPurpose.IMPLEMENTATION,
        session="test-session",
        worktree=str(checkout),
        git_directory=str(checkout / ".git"),
        planning=POLICY,
        paths=(),
        attempt="attempt",
        branch="refs/heads/story-640",
        source=SOURCE,
    )
    policy_content = CommittedFile(".aitm.toml", b"committed policy")
    policy = SimpleNamespace(
        revision=POLICY.commit,
        tree=POLICY.tree,
        source=policy_content,
        config=SimpleNamespace(test=SimpleNamespace(inputs=("*.json",))),
    )
    manifest = CaptureManifest(
        authority_store="test-store",
        story=640,
        attempt="attempt",
        binding="binding",
        generation=4,
        branch="refs/heads/story-640",
        source=SOURCE,
        policy=POLICY,
        policy_digest=sha256(b"committed policy").hexdigest(),
        declarations=("*.json",),
        output_roots=("artifacts", "reports"),
        entries=(
            CapturedInput(
                path=TRACKED_PATH,
                origin="tracked",
                digest=sha256(TRACKED_BYTES).hexdigest(),
                executable=True,
            ),
            CapturedInput(
                path=EXTRA_PATH,
                origin="extra",
                digest=sha256(EXTRA_BYTES).hexdigest(),
                executable=False,
            ),
        ),
    )

    def observe(actual_installation, actual_binding, actual_policy):
        assert (actual_installation, actual_binding, actual_policy) == (
            installation,
            binding,
            policy,
        )
        return SOURCE

    monkeypatch.setattr(capture, "_source", observe)
    return CurrentInputs(installation, binding, policy, manifest, repository, checkout)


@pytest.fixture
def exported(tmp_path, current):
    directory = tmp_path.resolve() / "export"
    root = directory / "source"
    (root / "bin").mkdir(parents=True)
    directory.chmod(0o700)
    receipt = directory / "manifest.json"
    receipt.write_bytes(current.manifest.content)
    receipt.chmod(0o444)
    (root / TRACKED_PATH).write_bytes(TRACKED_BYTES)
    (root / TRACKED_PATH).chmod(0o555)
    (root / EXTRA_PATH).write_bytes(EXTRA_BYTES)
    (root / EXTRA_PATH).chmod(0o444)
    (root / "bin").chmod(0o555)
    root.chmod(0o555)
    yield CapturedInputs(directory, current.manifest)

    for parent, _, _ in os.walk(directory):
        Path(parent).chmod(0o700)


@contextmanager
def writable(directory):
    mode = stat.S_IMODE(directory.stat().st_mode)
    directory.chmod(0o700)
    try:
        yield
    finally:
        directory.chmod(mode)


def test_retained_manifest_can_be_verified_without_an_export(current):
    assert current.retained() is True
    assert tuple(current.checkout.parent.iterdir()) == (current.checkout,)


@pytest.mark.parametrize(
    ("coordinate", "value"),
    [
        ("authority_store", "other-store"),
        ("story", 641),
        ("attempt", "other-attempt"),
        ("binding", "other-binding"),
        ("generation", 5),
        ("branch", "refs/heads/other-story"),
        ("source", SourceSnapshot(commit=SOURCE.commit, tree="f" * 40)),
        ("policy", SourceSnapshot(commit=POLICY.commit, tree="f" * 40)),
        ("policy_digest", "0" * 64),
        ("declarations", ("another/*.json",)),
    ],
)
def test_retained_manifest_rejects_stale_coordinates(current, coordinate, value):
    changed = current.manifest.model_copy(update={coordinate: value})
    assert current.retained(changed) is False


def test_retained_manifest_rejects_changed_tracked_membership(current):
    current.repository.tracked["main.py"] = (False, b"print('new input')\n")

    assert current.retained() is False


@pytest.mark.parametrize(
    "live_entry",
    [(True, b"changed"), (False, TRACKED_BYTES), (True, None)],
    ids=["changed-pinned-bytes", "changed-pinned-mode", "missing-pinned-bytes"],
)
def test_retained_manifest_rejects_changed_tracked_input(current, live_entry):
    current.repository.tracked[TRACKED_PATH] = live_entry

    assert current.retained() is False


def test_retained_manifest_rejects_changed_extra_membership(current):
    (current.checkout / "additional.json").write_bytes(b"{}")
    current.repository.inventory += ("additional.json",)

    assert current.retained() is False


@pytest.mark.parametrize("changed", ["bytes", "mode"])
def test_retained_manifest_rejects_changed_extra_input(current, changed):
    extra = current.checkout / EXTRA_PATH
    if changed == "bytes":
        extra.write_bytes(b"{}")
    else:
        extra.chmod(0o700)

    assert current.retained() is False


def test_retained_manifest_rejects_output_overlap(current):
    changed = current.manifest.model_copy(update={"output_roots": ("bin",)})

    assert current.retained(changed) is False


@pytest.mark.parametrize("with_export", [False, True], ids=["retained", "export"])
def test_applicability_rejects_source_drift_during_readback(
    current, exported, monkeypatch, with_export
):
    observations = iter((SOURCE, SourceSnapshot(commit=SOURCE.commit, tree="f" * 40)))

    def observe(installation, binding, policy):
        assert (installation, binding, policy) == (
            current.installation,
            current.binding,
            current.policy,
        )
        return next(observations)

    monkeypatch.setattr(capture, "_source", observe)
    assert (current.exported(exported) if with_export else current.retained()) is False
    assert next(observations, None) is None


def test_retained_manifest_holds_when_repository_observation_fails(
    current, monkeypatch
):
    def unavailable(*args):
        assert args == ("ls-tree", "-r", "-z", SOURCE.tree)
        raise GitCommandError("ls-tree", b"unavailable tree")

    monkeypatch.setattr(current.repository, "_git", unavailable)
    assert current.retained() is False


def test_export_accepts_exact_bytes_modes_and_normalized_output_roots(
    current, exported
):
    root = exported.source_directory
    assert (
        exported.directory / "manifest.json"
    ).read_bytes() == current.manifest.content
    assert (root / TRACKED_PATH).read_bytes() == TRACKED_BYTES
    assert (root / EXTRA_PATH).read_bytes() == EXTRA_BYTES
    assert stat.S_IMODE((root / TRACKED_PATH).stat().st_mode) == 0o555
    assert stat.S_IMODE((root / EXTRA_PATH).stat().st_mode) == 0o444
    assert current.exported(exported) is True
    assert (
        current.exported(exported, output_roots=("reports", "artifacts", "reports"))
        is True
    )
    assert current.exported(exported, output_roots=("reports",)) is False
    assert current.exported(exported, output_roots=("../reports",)) is False


def test_export_rejects_registered_worktree(current, exported):
    current.repository.worktrees += (exported.directory,)

    assert current.exported(exported) is False


def test_export_rejects_aliased_directory(current, exported, tmp_path):
    alias = tmp_path / "export-alias"
    alias.symlink_to(exported.directory.parent, target_is_directory=True)

    aliased = replace(exported, directory=alias / exported.directory.name)
    assert current.exported(aliased) is False


def test_export_rejects_non_directory_observed_after_resolution(
    current, exported, monkeypatch, tmp_path
):
    replacement = tmp_path / "replacement"
    replacement.touch()
    open_bundle = capture.BUNDLE_FILESYSTEM.open

    def open_replacement(path):
        return open_bundle(replacement if path == exported.directory else path)

    monkeypatch.setattr(capture.BUNDLE_FILESYSTEM, "open", open_replacement)
    assert current.exported(exported) is False


def test_export_rejects_nonprivate_export_directory(current, exported):
    exported.directory.chmod(0o750)

    assert current.exported(exported) is False


@pytest.mark.parametrize(
    "change", ["missing", "directory", "symlink", "hardlink", "mode", "bytes"]
)
def test_export_rejects_invalid_receipt(current, exported, tmp_path, change):
    receipt = exported.directory / "manifest.json"
    alternate = tmp_path / "other-receipt"
    if change == "missing":
        receipt.unlink()
    elif change == "directory":
        receipt.unlink()
        receipt.mkdir()
    elif change == "symlink":
        receipt.rename(alternate)
        receipt.symlink_to(alternate)
    elif change == "hardlink":
        alternate.hardlink_to(receipt)
    elif change == "mode":
        receipt.chmod(0o644)
    else:
        receipt.chmod(0o600)
        receipt.write_bytes(current.manifest.content + b"\n")
        receipt.chmod(0o444)

    assert current.exported(exported) is False


def test_export_rejects_aliased_source_root(current, exported):
    root = exported.source_directory
    moved = root.with_name("real-source")
    root.rename(moved)
    root.symlink_to(moved, target_is_directory=True)

    assert current.exported(exported) is False


def test_export_rejects_aliased_subdirectory(current, exported, tmp_path):
    root = exported.source_directory
    alternate = tmp_path / "real-bin"
    child = root / "bin"
    with writable(root):
        child.chmod(0o700)
        child.rename(alternate)
        child.symlink_to(alternate, target_is_directory=True)

    assert current.exported(exported) is False


@pytest.mark.parametrize("directory", ["source", "source/bin"])
def test_export_rejects_writable_source_directories(current, exported, directory):
    (exported.directory / directory).chmod(0o755)

    assert current.exported(exported) is False


@pytest.mark.parametrize(
    "change", ["missing-file", "unexpected-file", "empty-directory"]
)
def test_export_rejects_changed_inventory(current, exported, change):
    root = exported.source_directory
    with writable(root):
        if change == "missing-file":
            (root / EXTRA_PATH).unlink()
        elif change == "unexpected-file":
            unexpected = root / "unexpected"
            unexpected.touch()
            unexpected.chmod(0o444)
        else:
            (root / "empty").mkdir(mode=0o555)

    assert current.exported(exported) is False


@pytest.mark.parametrize("change", ["bytes", "mode", "hardlink", "symlink"])
def test_export_rejects_changed_file(current, exported, tmp_path, change):
    target = exported.source_directory / TRACKED_PATH
    alternate = tmp_path / "other-check"
    if change == "bytes":
        target.chmod(0o700)
        target.write_bytes(b"#!/bin/sh\nexit 1\n")
        target.chmod(0o555)
    elif change == "mode":
        target.chmod(0o444)
    elif change == "hardlink":
        alternate.hardlink_to(target)
    else:
        with writable(target.parent):
            target.rename(alternate)
            target.symlink_to(alternate)

    assert current.exported(exported) is False


@pytest.mark.parametrize("observed_entry", ["removed", "symlink"])
def test_export_rejects_file_replaced_between_stat_and_read(
    current, exported, tmp_path, monkeypatch, observed_entry
):
    root = exported.source_directory
    target = root / TRACKED_PATH
    replacement = tmp_path / "same-bytes"
    with writable(target.parent):
        target.rename(replacement)
        if observed_entry == "symlink":
            target.symlink_to(replacement)
        else:
            target.write_bytes(TRACKED_BYTES)
            target.chmod(0o555)

    open_bundle = capture.BUNDLE_FILESYSTEM.open

    @contextmanager
    def open_then_replace(actual_root):
        with open_bundle(actual_root) as bundle:
            if actual_root != root:
                yield bundle
                return

            def inventory():
                before = bundle.inventory()
                with writable(target.parent):
                    target.unlink()
                    if observed_entry == "symlink":
                        replacement.rename(target)
                return before

            yield SimpleNamespace(
                info=bundle.info, inventory=inventory, read=bundle.read
            )

    monkeypatch.setattr(capture.BUNDLE_FILESYSTEM, "open", open_then_replace)
    assert current.exported(exported) is False


def test_export_rejects_walk_error(current, exported, monkeypatch):
    open_bundle = capture.BUNDLE_FILESYSTEM.open

    @contextmanager
    def open_unreadable(path):
        with open_bundle(path) as bundle:
            if path != exported.source_directory:
                yield bundle
                return

            def blocked():
                raise PermissionError("cannot list the source directory")

            yield SimpleNamespace(info=bundle.info, inventory=blocked)

    monkeypatch.setattr(capture.BUNDLE_FILESYSTEM, "open", open_unreadable)
    with pytest.raises(PermissionError, match="cannot list the source directory"):
        capture._check_export(exported)
    assert current.exported(exported) is False
