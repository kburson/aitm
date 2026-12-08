"""Check capture admission and input reads with bounded repository facts."""

import errno
import os
import tomllib
from contextlib import nullcontext
from dataclasses import replace
from hashlib import sha256
from pathlib import Path
from subprocess import CompletedProcess
from types import SimpleNamespace

import pytest

from aitm_core.config import CommittedFile, PolicySnapshot
from aitm_core.models.attempts import BindingPurpose, SourceSnapshot
from aitm_core.models.binding import Binding, EntityRef, StoryRef
from aitm_core.models.common import RefObservation, RefreshResult
from aitm_core.models.config import CommittedConfig
from aitm_core.models.verification import CapturedInput, CaptureManifest
from aitm_core.store import workspace_filesystem
from aitm_core.store.backend import Snapshot
from aitm_core.store.objects import Repository
from aitm_core.verification import capture
from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW, WORKFLOW_BYTES, settings_at
from tests.support.c07 import installation as installed_at

ROOT = "a" * 40
START = "b" * 40
TIP = "c" * 40
TREE = "d" * 40
POLICY = "e" * 40
POLICY_TREE = "f" * 40
BRANCH = "refs/heads/story-16"
REMOTE_BRANCH = "refs/heads/central"
WORKTREES = ("worktree", "list", "--porcelain", "-z")
INDEX = ("ls-files", "-v", "-z")
INVENTORY = ("ls-files", "--cached", "--others", "-z")
HEAD = ("symbolic-ref", "-q", "HEAD")
ANCESTRY = ("merge-base", "--is-ancestor", START, TIP)
DIFF = (
    "--no-optional-locks",
    "diff",
    "--quiet",
    "--no-ext-diff",
    "--ignore-submodules=none",
    TIP,
    "--",
)


class CaptureRepository:
    validate_ref_name = Repository.validate_ref_name
    read_worktree_records = Repository.read_worktree_records
    read_index_status_records = Repository.read_index_status_records
    read_tree_entries = Repository.read_tree_entries
    read_cached_and_untracked_names = Repository.read_cached_and_untracked_names

    ref = PLANNING

    def __init__(self):
        self.commands = {
            ("check-ref-format", DEFAULT): b"",
            ("check-ref-format", REMOTE_BRANCH): b"",
            ("check-ref-format", "refs/remotes/central/HEAD"): b"",
        }
        self.results = {}
        self.blobs = {}
        self.blob_batches = []

    def _git(self, *args):
        assert args in self.commands, f"Unexpected Git command {args}"
        return self.commands[args]

    def _run(self, *args):
        assert args in self.results, f"Unexpected Git observation {args}"
        code, stdout = self.results[args]
        return CompletedProcess(args, code, stdout, b"")

    def _oid(self, oid):
        assert oid in {ROOT, START, TIP, POLICY}
        return oid

    def read_tree(self, revision):
        assert revision == TIP
        return Snapshot("fixture-planning", TIP, TREE)

    def read_blobs(self, tree, paths):
        assert tree == TREE
        self.blob_batches.append(tuple(paths))
        return {path: self.blobs[path] for path in paths}


@pytest.fixture
def admission(monkeypatch, tmp_path):
    def setup(*, hosted=False, binding_changes=None, drift=None):
        repo = CaptureRepository()
        installation = installed_at(repo, ROOT)
        if hosted:
            installation = replace(
                installation, code_remote="central", code_remote_ref=REMOTE_BRANCH
            )
        code_ref = installation.validated_code_ref or DEFAULT
        worktree = tmp_path / "story worktree"
        worktree.mkdir()
        parent = tmp_path / "story worktree-captures"
        parent.mkdir()
        repo.commands[WORKTREES] = (
            b"worktree "
            + os.fsencode(worktree)
            + b"\0branch "
            + BRANCH.encode()
            + b"\0\0"
        )
        repo.commands[INDEX] = b"H file.bin\0"
        tracked_listing = ("ls-tree", "-r", "-z", TREE)
        repo.commands[tracked_listing] = f"100755 blob {'1' * 40}\tfile.bin\0".encode()
        repo.blobs["file.bin"] = b"abc"
        repo.results.update(
            {
                ("symbolic-ref", "-q", code_ref): (1, b""),
                ("rev-parse", "--verify", "--quiet", code_ref): (
                    (1, b"")
                    if drift == "stale-policy"
                    else (0, POLICY.encode() + b"\n")
                ),
                ("symbolic-ref", "-q", BRANCH): (1, b""),
                ("rev-parse", "--verify", "--quiet", BRANCH): (0, TIP.encode() + b"\n"),
                HEAD: (0, BRANCH.encode() + b"\n"),
                ANCESTRY: (0, b""),
                DIFF: (0, b""),
            }
        )
        binding = Binding(
            identity="binding-16",
            generation=2,
            anchor=installation.store,
            scope=StoryRef(story=16),
            purpose=BindingPurpose.IMPLEMENTATION,
            session="fixture-session",
            worktree=str(worktree),
            git_directory=str(worktree / ".git"),
            planning=SourceSnapshot(commit=ROOT, tree="2" * 40),
            paths=(),
            attempt="attempt-16",
            branch=BRANCH,
            source=SourceSnapshot(commit=START, tree="3" * 40),
        )
        requested = binding.model_copy(update=binding_changes or {})
        coordinates = (
            requested.scope,
            requested.identity,
            requested.generation,
            requested.session,
        )

        class Workspace:
            def __init__(self, selected):
                assert selected is installation

            def lock(self):
                return nullcontext()

            def require(self, scope, identity, generation, session):
                assert (scope, identity, generation, session) == coordinates
                if drift == "superseded-binding":
                    return requested.model_copy(update={"attempt": "replacement"})
                return requested

        raw = settings_at(ROOT)
        if hosted:
            assert 'trunk = "trunk"' in raw
            raw = raw.replace('trunk = "trunk"', 'trunk = "central/central"')
        routing = installation.routing
        policy = PolicySnapshot(
            revision=POLICY,
            tree=POLICY_TREE,
            source=CommittedFile(".aitm.toml", raw.encode()),
            workflow=CommittedFile(WORKFLOW, WORKFLOW_BYTES),
            config=CommittedConfig.model_validate(tomllib.loads(raw)),
            routing=routing,
            proposed_routing=(
                routing.model_copy(update={"trunk": "replacement"})
                if drift == "fenced-policy"
                else routing
            ),
        )
        expected_refresh = RefreshResult(
            local=RefObservation(
                ref=REMOTE_BRANCH if hosted else DEFAULT,
                remote="central" if hosted else None,
                observed_commit=POLICY,
            )
        )

        def resolve_policy(selected, observed):
            assert selected is installation
            assert observed == expected_refresh
            if drift == "changed-policy":
                return replace(policy, workflow=CommittedFile(WORKFLOW, b"changed"))
            return policy

        monkeypatch.setattr(capture, "Workspace", Workspace)
        monkeypatch.setattr(capture, "resolve_policy", resolve_policy)
        return repo, installation, requested, policy, parent

    return setup


@pytest.fixture
def reject_before_export(monkeypatch):
    def forbid_export(*args, **kwargs):
        pytest.fail("Rejected admission allocated an export directory")

    monkeypatch.setattr(capture.BUNDLE_FILESYSTEM, "create_capture", forbid_export)


@pytest.mark.parametrize("hosted", [False, True], ids=["local", "hosted"])
def test_capture_admits_exact_binding_and_pinned_source(admission, hosted, request):
    _, installation, binding, policy, parent = admission(hosted=hosted)

    captured = capture.capture_inputs(installation, binding, policy, parent=parent)
    request.addfinalizer(lambda: capture._discard(captured.directory))

    assert captured.manifest == CaptureManifest(
        authority_store="fixture-store",
        story=16,
        attempt="attempt-16",
        binding="binding-16",
        generation=2,
        branch=BRANCH,
        source=SourceSnapshot(commit=TIP, tree=TREE),
        policy=SourceSnapshot(commit=POLICY, tree=POLICY_TREE),
        policy_digest=sha256(policy.source.content).hexdigest(),
        declarations=(),
        output_roots=(),
        entries=(
            CapturedInput(
                path="file.bin",
                origin="tracked",
                digest="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
                executable=True,
            ),
        ),
    )
    assert (captured.source_directory / "file.bin").read_bytes() == b"abc"


@pytest.mark.usefixtures("reject_before_export")
@pytest.mark.parametrize(
    ("binding_changes", "drift"),
    [
        pytest.param({"purpose": BindingPurpose.PLANNING}, None, id="planning-purpose"),
        pytest.param(
            {
                "scope": EntityRef(
                    identity="idea", document=".aitm/ideas/2026-11/idea.md"
                )
            },
            None,
            id="entity-scope",
        ),
        pytest.param({"source": None}, None, id="missing-source"),
        pytest.param({"branch": None}, None, id="missing-branch"),
        pytest.param({"attempt": None}, None, id="missing-attempt"),
        pytest.param(None, "superseded-binding", id="superseded-binding"),
    ],
)
def test_capture_holds_without_exact_implementation_binding(
    admission, binding_changes, drift
):
    _, installation, binding, policy, parent = admission(
        binding_changes=binding_changes, drift=drift
    )

    with pytest.raises(
        capture.CaptureUnavailable, match="exact current implementation"
    ):
        capture.capture_inputs(installation, binding, policy, parent=parent)


@pytest.mark.usefixtures("reject_before_export")
@pytest.mark.parametrize(
    ("drift", "diagnostic"),
    [
        ("stale-policy", "committed capture policy is stale"),
        ("changed-policy", "policy disagrees with the committed policy"),
        ("fenced-policy", "policy disagrees with the committed policy"),
    ],
)
def test_capture_holds_when_policy_no_longer_authorizes_export(
    admission, drift, diagnostic
):
    _, installation, binding, policy, parent = admission(drift=drift)

    with pytest.raises(capture.CaptureUnavailable, match=diagnostic):
        capture.capture_inputs(installation, binding, policy, parent=parent)


@pytest.mark.usefixtures("reject_before_export")
@pytest.mark.parametrize(
    ("command", "observation"),
    [
        pytest.param(
            ("rev-parse", "--verify", "--quiet", BRANCH), (1, b""), id="missing-tip"
        ),
        pytest.param(HEAD, (1, b""), id="detached-head"),
        pytest.param(HEAD, (1, BRANCH.encode() + b"\n"), id="failed-head-observation"),
        pytest.param(HEAD, (0, b"refs/heads/other\n"), id="wrong-head"),
        pytest.param(ANCESTRY, (1, b""), id="wrong-lineage"),
        pytest.param(ANCESTRY, (128, b""), id="unconfirmed-lineage"),
    ],
)
def test_capture_requires_bound_branch_and_proven_lineage(
    admission, command, observation
):
    repo, installation, binding, policy, parent = admission()
    repo.results[command] = observation

    with pytest.raises(
        capture.CaptureUnavailable, match="exact bound branch and source lineage"
    ):
        capture.capture_inputs(installation, binding, policy, parent=parent)


@pytest.mark.usefixtures("reject_before_export")
@pytest.mark.parametrize(
    ("indexed", "diff"),
    [
        pytest.param(b"S hidden.bin\0H file.bin\0", 0, id="skip-worktree"),
        pytest.param(b"h hidden.bin\0H file.bin\0", 0, id="assume-unchanged"),
        pytest.param(b"H file.bin\0", 1, id="dirty"),
        pytest.param(b"H file.bin\0", 128, id="unconfirmed-diff"),
    ],
)
def test_capture_holds_on_dirty_or_unqualified_tracked_state(admission, indexed, diff):
    repo, installation, binding, policy, parent = admission()
    repo.commands[INDEX] = indexed
    repo.results[DIFF] = (diff, b"")

    with pytest.raises(
        capture.CaptureUnavailable, match="dirty or unqualified tracked paths"
    ):
        capture.capture_inputs(installation, binding, policy, parent=parent)


@pytest.mark.usefixtures("reject_before_export")
@pytest.mark.parametrize("nested", [False, True], ids=["root", "descendant"])
def test_capture_holds_inside_registered_worktree(admission, nested):
    _, installation, binding, policy, _ = admission()
    parent = Path(binding.worktree)
    if nested:
        parent = parent / "nested"
        parent.mkdir()

    with pytest.raises(
        capture.CaptureUnavailable, match="outside registered worktrees"
    ):
        capture.capture_inputs(installation, binding, policy, parent=parent)


@pytest.mark.parametrize("path", ["nested/.GiT/config", "nested/../secret"])
def test_capture_rejects_unsafe_relative_input_paths(path):
    with pytest.raises(capture.CaptureUnavailable) as refusal:
        capture._relative(path)

    assert str(refusal.value) == f"Unsafe capture path: {path!r}."


def test_tracked_inventory_decodes_only_regular_tree_paths():
    repo = CaptureRepository()
    repo.commands[("ls-tree", "-r", "-z", TREE)] = (
        f"100644 blob {'1' * 40}\tdata/ñ name.txt\x00100755 blob {'2' * 40}\tbin/tool\0"
    ).encode()
    installation = installed_at(repo, ROOT)

    assert capture._tracked(installation, SourceSnapshot(commit=TIP, tree=TREE)) == {
        "data/ñ name.txt": False,
        "bin/tool": True,
    }


@pytest.mark.parametrize(
    ("mode", "kind"),
    [
        pytest.param("120000", "blob", id="symlink"),
        pytest.param("100644", "commit", id="wrong-kind"),
        pytest.param("100664", "blob", id="unsupported-mode"),
    ],
)
def test_tracked_inventory_rejects_unqualified_tree_entries(mode, kind):
    repo = CaptureRepository()
    repo.commands[("ls-tree", "-r", "-z", TREE)] = (
        f"{mode} {kind} {'1' * 40}\tfixtures/unsafe\0".encode()
    )
    installation = installed_at(repo, ROOT)

    with pytest.raises(
        capture.CaptureUnavailable, match="regular tracked file at fixtures/unsafe"
    ):
        capture._tracked(installation, SourceSnapshot(commit=TIP, tree=TREE))


def test_pinned_blob_reads_cover_every_path_and_preserve_digest_and_mode():
    repo = CaptureRepository()
    installation = installed_at(repo, ROOT)
    paths = tuple(f"path-{index:03d}" for index in range(129))
    repo.blobs = dict.fromkeys(paths, b"")
    repo.blobs[paths[-1]] = b"abc"
    tracked = dict.fromkeys(paths, False)
    tracked[paths[128]] = True

    rows = list(
        capture._tracked_files(
            installation, SourceSnapshot(commit=TIP, tree=TREE), tracked
        )
    )

    assert all(0 < len(batch) <= 128 for batch in repo.blob_batches)
    assert sorted(path for batch in repo.blob_batches for path in batch) == list(paths)
    assert [entry.path for entry, _ in rows] == list(paths)
    assert all(
        entry.origin == "tracked"
        and entry.digest
        == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        and not entry.executable
        and data == b""
        for entry, data in rows[:-1]
    )
    assert rows[-1] == (
        CapturedInput(
            path="path-128",
            origin="tracked",
            digest="ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
            executable=True,
        ),
        b"abc",
    )


def test_pinned_blob_read_reports_missing_path():
    repo = CaptureRepository()
    installation = installed_at(repo, ROOT)
    repo.blobs["fixtures/missing.bin"] = None

    with pytest.raises(
        capture.CaptureUnavailable,
        match="Pinned tracked bytes are missing at fixtures/missing.bin",
    ):
        list(
            capture._tracked_files(
                installation,
                SourceSnapshot(commit=TIP, tree=TREE),
                {"fixtures/missing.bin": False},
            )
        )


def test_extra_inventory_is_skipped_when_nothing_is_declared():
    assert capture._extra_paths(installed_at(CaptureRepository(), ROOT), ()) == set()


def test_extra_declarations_match_pinned_inventory_case_sensitively():
    repo = CaptureRepository()
    installation = installed_at(repo, ROOT)
    repo.commands[INVENTORY] = (
        b"fixtures/one.txt\0fixtures/nested/two.txt\0fixtures/upper.TXT\0"
        b"Fixtures/three.txt\0fixtures/one.txt\0unrelated.txt\0"
    )

    assert capture._extra_paths(
        installation, ("fixtures/**/*.txt", "fixtures/*.txt")
    ) == {
        "fixtures/one.txt",
        "fixtures/nested/two.txt",
    }


def test_each_extra_declaration_requires_a_case_sensitive_match():
    repo = CaptureRepository()
    installation = installed_at(repo, ROOT)
    repo.commands[INVENTORY] = b"fixtures/one.txt\0fixtures/upper.TXT\0"

    with pytest.raises(
        capture.CaptureUnavailable, match=r"fixtures/upper\.txt.*matched no files"
    ):
        capture._extra_paths(installation, ("fixtures/*.txt", "fixtures/upper.txt"))


def test_extra_glob_cannot_admit_a_reserved_path_from_inventory():
    repo = CaptureRepository()
    installation = installed_at(repo, ROOT)
    repo.commands[INVENTORY] = b"fixtures/.GiT/config\0"

    with pytest.raises(
        capture.CaptureUnavailable,
        match=r"Unsafe capture path: 'fixtures/\.GiT/config'",
    ):
        capture._extra_paths(installation, ("fixtures/**/config",))


@pytest.mark.parametrize(
    ("mode", "executable"), [(0o644, False), (0o645, False), (0o744, True)]
)
def test_extra_read_returns_exact_bytes_and_owner_executable_bit(
    tmp_path, mode, executable
):
    directory = tmp_path / "fixtures"
    directory.mkdir()
    path = directory / "sample.bin"
    path.write_bytes(b"abc\x00\r\n")
    path.chmod(mode)

    assert capture._read_extra(tmp_path, "fixtures/sample.bin") == (
        b"abc\x00\r\n",
        executable,
    )


@pytest.mark.parametrize("escaped", ["leaf", "parent", "missing"])
def test_extra_read_refuses_links_and_missing_inputs(tmp_path, escaped):
    worktree = tmp_path / "worktree"
    worktree.mkdir()
    outside = tmp_path / "outside"
    outside.mkdir()
    original = outside / "sample"
    original.write_bytes(b"outside")
    fixtures = worktree / "fixtures"
    if escaped == "parent":
        fixtures.symlink_to(outside, target_is_directory=True)
    else:
        fixtures.mkdir()
        if escaped == "leaf":
            (fixtures / "sample").symlink_to(original)

    with pytest.raises(
        capture.CaptureUnavailable,
        match="contained regular extra file at fixtures/sample",
    ):
        capture._read_extra(worktree, "fixtures/sample")


@pytest.mark.parametrize(
    "observation", ["stable", "nonregular", "open-file-changed", "entry-replaced"]
)
def test_extra_read_qualifies_both_metadata_observations_and_closes_descriptors(
    tmp_path, monkeypatch, observation
):
    directory = tmp_path / "fixtures"
    directory.mkdir()
    path = directory / "sample.bin"
    if observation == "nonregular":
        os.mkfifo(path)
    else:
        path.write_bytes(b"data")
    calls = []
    parents = []
    streams = []

    def open_path(name, flags, *, dir_fd=None):
        if name == "sample.bin":
            assert flags == os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
            parents.append(dir_fd)
        return os.open(name, flags, dir_fd=dir_fd)

    def fdopen(descriptor, mode):
        stream = os.fdopen(descriptor, mode)
        streams.append(stream)
        return stream

    def fstat(leaf):
        actual = os.fstat(leaf)
        calls.append(leaf)
        if observation == "open-file-changed" and len(calls) == 1:
            return SimpleNamespace(
                st_dev=actual.st_dev,
                st_ino=actual.st_ino,
                st_mode=actual.st_mode,
                st_size=actual.st_size,
                st_mtime_ns=actual.st_mtime_ns + 1,
                st_ctime_ns=actual.st_ctime_ns,
            )
        return actual

    def stat_entry(name, *, dir_fd, follow_symlinks):
        assert not follow_symlinks
        if observation == "entry-replaced":
            replacement = directory / "replacement"
            replacement.write_bytes(b"data")
            replacement.replace(path)
        return os.stat(name, dir_fd=dir_fd, follow_symlinks=follow_symlinks)

    descriptor_api = SimpleNamespace(
        O_RDONLY=os.O_RDONLY,
        O_NOFOLLOW=os.O_NOFOLLOW,
        O_NONBLOCK=os.O_NONBLOCK,
        O_DIRECTORY=os.O_DIRECTORY,
        open=open_path,
        close=os.close,
        fdopen=fdopen,
        fstat=fstat,
        stat=stat_entry,
    )
    monkeypatch.setattr(workspace_filesystem, "os", descriptor_api)

    if observation == "stable":
        assert capture._read_extra(tmp_path, "fixtures/sample.bin") == (b"data", False)
    else:
        diagnostic = (
            "Expected a regular extra file"
            if observation == "nonregular"
            else "Declared extra input changed"
        )
        with pytest.raises(
            capture.CaptureUnavailable, match=f"{diagnostic} at fixtures/sample.bin"
        ):
            capture._read_extra(tmp_path, "fixtures/sample.bin")

    (stream,) = streams
    assert stream.closed
    (parent,) = parents
    with pytest.raises(OSError) as closed:
        os.fstat(parent)
    assert closed.value.errno == errno.EBADF
