"""Use native sealed files with explicit Git and authority doubles for Spike capture."""

from contextlib import nullcontext
from hashlib import sha256
from types import SimpleNamespace

import pytest

from aitm_core.models.attempts import BindingPurpose, SourceSnapshot
from aitm_core.models.binding import Binding, BoundPath, StoryRef
from aitm_core.models.verification import DeliverableArtifact
from aitm_core.store.backend import Snapshot
from aitm_core.verification import capture as captures
from tests.support.c07 import PLANNING, installation
from tests.unit.test_c15 import graduated

SOURCE = SourceSnapshot(commit="a" * 40, tree="b" * 40)
POLICY = "c" * 40
ARTIFACT = ".aitm/stories/000/16/attachments/report.txt"
CHECK = "check.py"
FROZEN = b"print('exact Git blob')\n"
RESEARCH = b"Captured artifact\n"


class ResearchGit:
    ref = PLANNING

    def __init__(self, root):
        self.root = root
        self.research = {CHECK: FROZEN}

    def validate_ref_name(self, name):
        assert name == "refs/heads/trunk"

    def _oid(self, oid):
        assert len(oid) == 40
        return oid

    def common_directory(self):
        return self.root / ".git"

    def read_worktree_records(self):
        return f"worktree {self.root}".encode() + b"\0\0"

    def tip(self):
        return Snapshot("fixture-store", "e" * 40, "f" * 40)

    def read_tree(self, commit):
        assert commit == SOURCE.commit
        return Snapshot("fixture-store", SOURCE.commit, SOURCE.tree)

    def read_tree_entries(self, tree, *, full_tree):
        assert tree == SOURCE.tree and not full_tree
        return b"".join(
            f"100755 blob {'1' * 40}\t{path}".encode() + b"\0"
            for path in sorted(self.research)
        )

    def read_blobs(self, tree, paths):
        if tree == self.tip().tree:
            (path,) = paths
            assert path == ".aitm/stories/000/16/events.jsonl"
            return {path: graduated()}
        assert tree == SOURCE.tree
        return {path: self.research[path] for path in paths}

    def _run(self, *args):
        pytest.fail(f"branchless capture consulted working HEAD or index: {args!r}")

    def read_cached_and_untracked_names(self):
        pytest.fail("branchless capture enumerated ambient worktree inputs")


@pytest.fixture
def research_capture(tmp_path, monkeypatch):
    root = tmp_path / "worktree"
    root.mkdir()
    local = root / ARTIFACT
    local.parent.mkdir(parents=True)
    local.write_bytes(RESEARCH)
    (root / CHECK).write_bytes(b"raise SystemExit('wrong worktree bytes')\n")
    repo = ResearchGit(root)
    anchor = installation(repo, "e" * 40)
    lease = Binding(
        identity="fixture",
        generation=2,
        anchor=anchor.store,
        scope=StoryRef(story=16),
        purpose=BindingPurpose.DELIVERABLE,
        session="author",
        worktree=str(root),
        git_directory=str(root / ".git"),
        planning={"commit": "e" * 40, "tree": "f" * 40},
        paths=(BoundPath(path=ARTIFACT, digest=sha256(RESEARCH).hexdigest()),),
        attempt="research",
        source=SOURCE,
    )
    policy = SimpleNamespace(
        revision=POLICY,
        tree="d" * 40,
        source=SimpleNamespace(digest="a" * 64),
        writes_fenced=False,
        config=SimpleNamespace(test=SimpleNamespace(inputs=())),
    )
    checked = SimpleNamespace(policy=policy)

    class WorkspaceReader:
        def __init__(self, installation):
            assert installation == anchor

        def lock(self):
            return nullcontext()

        def require(self, scope, identity, generation, session):
            assert (scope, identity, generation, session) == (
                lease.scope,
                lease.identity,
                lease.generation,
                lease.session,
            )
            return lease

    def observe(installation, source, *, checked):
        assert installation == anchor and source == SOURCE and checked.policy is policy
        return SOURCE

    def holder(state, binding, *, authority_store, authority_ref):
        assert state.story_id == 16 and binding == lease
        return (authority_store, authority_ref) == (anchor.store.store_uuid, PLANNING)

    monkeypatch.setattr(captures, "Workspace", WorkspaceReader)
    monkeypatch.setattr(captures, "observe_deliverable_source", observe)
    monkeypatch.setattr(captures, "qualify_deliverable_holder", holder)
    monkeypatch.setattr(captures, "_direct_ref", lambda repository, ref: POLICY)
    monkeypatch.setattr(captures, "resolve_policy", lambda installation, viewed: policy)
    pin = DeliverableArtifact(path=ARTIFACT, raw_digest=sha256(RESEARCH).hexdigest())

    def capture(material=pin):
        return captures.capture_inputs(
            anchor, lease, policy, parent=tmp_path, deliverable=pin, checked=checked
        )

    return capture, (anchor, lease, policy), root, local, repo


def test_capture_uses_pinned_tree_and_bound_artifact(research_capture):
    capture, context, root, _local, _repo = research_capture
    exported = capture()
    try:
        assert exported.manifest.source == SOURCE
        assert exported.manifest.branch is None
        assert (exported.source_directory / CHECK).read_bytes() == FROZEN
        assert (exported.source_directory / CHECK).stat().st_mode & 0o777 == 0o555
        assert (exported.source_directory / ARTIFACT).read_bytes() == RESEARCH
        assert (root / CHECK).read_bytes() != FROZEN
        assert captures.capture_applicable(*context, exported)
    finally:
        captures._discard(exported.directory)


@pytest.mark.parametrize(
    "case",
    ["symlink", "symlink-ancestor", "changed", "missing", "collision", "ambient"],
)
def test_unsafe_artifact_refuses_before_provision(research_capture, case):
    capture, (_anchor, _lease, policy), root, local, repo = research_capture
    if case in {"symlink", "symlink-ancestor"}:
        foreign = root.parent / "foreign"
        foreign.mkdir()
        (foreign / local.name).write_bytes(RESEARCH)
        local.unlink()
        if case == "symlink":
            local.symlink_to(foreign / local.name)
        else:
            local.parent.rmdir()
            local.parent.symlink_to(foreign)
    elif case == "changed":
        local.write_bytes(b"Replaced report\n")
    elif case == "missing":
        local.unlink()
    elif case == "collision":
        repo.research[ARTIFACT] = RESEARCH
    elif case == "ambient":
        (root / "ambient.txt").write_text("Unauthorized extra input\n")
        policy.config.test.inputs = ("ambient.txt",)
    with pytest.raises(captures.CaptureUnavailable):
        capture()
    assert not list(root.parent.glob("aitm-capture-*"))


def test_plan_only_change_reuses_the_exact_c34_environment(research_capture):
    from aitm_core.models.verification import (
        DeliverableCapturePin,
        DeliverableVerificationSubject,
    )
    from aitm_core.verification.provision import provision
    from aitm_core.verification.uv import InstalledUv

    capture, (anchor, lease, policy), root, _local, repo = research_capture
    policy.config.test.prepare_network = "allow"
    repo.research.update(
        {
            "pyproject.toml": b'[project]\nname = "fixture"\nversion = "1"\n',
            "uv.lock": b'version = 1\n[[package]]\nname = "fixture"\nsource = { virtual = "." }\n',
        }
    )
    tool = root.parent / "uv-fixture"
    tool.write_bytes(b"fixture installer")
    calls = []

    class Installer:
        def installed(self):
            return InstalledUv(tool, "uv fixture")

        def prepare_locked(
            self, installer, python, project, environment, scratch, *, offline
        ):
            assert installer == tool and project.is_dir() and scratch.is_dir()
            calls.append(offline)
            (environment / "bin").mkdir(parents=True)
            (environment / "bin/python").write_bytes(b"fixture interpreter")
            (environment / "pyvenv.cfg").write_bytes(b"fixture environment")

    before = DeliverableVerificationSubject(
        story=16,
        attempt="research",
        binding=lease.identity,
        generation=lease.generation,
        source=SOURCE,
        check_id="verify",
        command="uv run python check.py",
        pin=DeliverableCapturePin(
            deliverable_id="report",
            path=ARTIFACT,
            raw_digest=sha256(RESEARCH).hexdigest(),
            plan_digest="1" * 64,
        ),
    )
    after = before.model_copy(
        update={
            "pin": before.pin.model_copy(update={"plan_digest": "2" * 64}),
            "command": "uv run python check.py --updated",
        }
    )
    first, second = capture(before.pin.artifact), capture(after.pin.artifact)
    try:
        assert first.manifest.content == second.manifest.content
        assert before.slot(
            anchor.store.store_uuid, PLANNING, policy.source.digest
        ) != after.slot(anchor.store.store_uuid, PLANNING, policy.source.digest)
        installer = Installer()
        first_prep = provision(anchor, lease, policy, first, installer=installer)
        assert first_prep.status == "ready", first_prep.reason
        second_prep = provision(
            anchor, lease, policy, second, installer=installer, offline=True
        )
        assert second_prep == first_prep
        assert calls == [False]
    finally:
        captures._discard(first.directory)
        captures._discard(second.directory)
