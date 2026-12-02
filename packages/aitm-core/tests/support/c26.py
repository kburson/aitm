"""Exact review collateral and seed state for the C26 workflow tests."""

import json
import os
import sys
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from difflib import unified_diff
from pathlib import Path
from subprocess import CompletedProcess
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from aitm_core.cli import review_import, review_turns
from aitm_core.cli.app import build_cli
from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import Binding, BoundPath, StoryRef
from aitm_core.models.common import LocalOutcome, RefObservation
from aitm_core.reviews import patches
from aitm_core.services import preflight_policy
from aitm_core.store import fetch
from aitm_core.store.continuity import ContinuityStatus, SharedFrontier
from aitm_core.store.fetch import Freshness, RefreshedViews
from aitm_core.store.workspace import Workspace
from tests.support.c07 import DEFAULT, PLANNING, installation
from tests.support.planning_repository import REMOTE, DiscardRepository
from tests.unit.test_c15 import EVENTS, graduated
from tests.unit.test_c24 import digest

PLAN = ".aitm/stories/000/16/plan/current.md"
DESIGN = ".aitm/stories/000/16/design/current.md"


def raw_digest(raw):
    return digest(raw).removeprefix("sha256:")


def document(role, text):
    header = json.dumps(
        {"schema": "aitm.doc/v1", "story": 16, "role": role, "title": "Review"}
    )
    return f"---\n{header}\n---\n{text}\n".encode()


def _review(root, path, level, base, final):
    root.mkdir()
    rounds = 1 if base == final else 2
    identity = f"story: 16\nlevel: {level}\nartifact_path: {path}\n"
    (root / "review-manifest.md").write_text(
        f"---\nschema: aitm.review-manifest/v0\n{identity}"
        f"base_digest: {digest(base)}\nfinal_digest: {digest(final)}\nrounds: {rounds}\n"
        "outcome: exhausted\nauthority_assurance: declared-manual\n---\n"
    )
    base_patch = (
        f"diff --git a/{path} b/{path}\nnew file mode 100644\n--- /dev/null\n+++ b/{path}\n"
        f"@@ -0,0 +1,{len(base.splitlines())} @@\n"
    ).encode() + b"".join(b"+" + line for line in base.splitlines(keepends=True))
    (root / "patch-000.diff").write_bytes(base_patch)
    end = datetime.now(UTC).isoformat()
    for index in range(1, rounds + 1):
        if index < rounds:
            delta = "".join(
                unified_diff(
                    base.decode().splitlines(keepends=True),
                    final.decode().splitlines(keepends=True),
                    fromfile=f"a/{path}",
                    tofile=f"b/{path}",
                )
            )
            (root / f"patch-{index:03d}.diff").write_bytes(
                f"diff --git a/{path} b/{path}\n{delta}".encode()
            )
        else:
            (root / f"patch-{index:03d}.diff").write_bytes(b"")
        for role in ("reviewer", "author"):
            actor = "other" if level == "xpr" and role == "reviewer" else "fixture"
            data = base if role == "reviewer" and index == 1 else final
            verdict = "accepted" if index == rounds else "revisions-requested"
            extra = f"patch: patch-{index:03d}.diff\n" if role == "author" else ""
            body = f"## Decision\n\n{verdict}\n" if role == "reviewer" else ""
            (root / f"{role}-response-{index}.md").write_text(
                f"---\nschema: aitm.review-response/v0\n{identity}role: {role}\nround: {index}\n"
                f"artifact_digest: {digest(data)}\n{role}_session: {actor}\n"
                "session_identity_kind: recorded-session\n"
                f"submitted_at: {end}\nagent: {{host: fixture, provider: {actor}, model_id: fixture, effort: high}}\n"
                f"{extra}---\n{body}"
            )


def state(repo):
    events = repo.read_blobs(repo.tip().tree, (EVENTS,))[EVENTS]
    return fold(events.splitlines(keepends=True), core_reducers())


PLAN_A = document("plan", "A")
PLAN_B = document("plan", "B")
DESIGN_BYTES = document("design", "Own design")


class ReviewRepository(DiscardRepository):
    @property
    def root(self):
        return self.directory

    def advance_shared(self, path, raw):
        self.shared = self._commit(self.shared, {path: raw}, "Generated metadata")
        return self.shared.revision

    def advance_assurance(self):
        before = self.read_blobs(self.code.tree, (".aitm.toml",))[".aitm.toml"]
        after = before.replace(
            b'assurances = ["declared-manual"]',
            b'assurances = ["native-consensus-authority-unavailable"]',
            1,
        )
        assert before != after
        previous = self.code
        self.code = self._commit(
            previous, {".aitm.toml": after}, "Change review assurance"
        )
        assert self.parent(self.code) == previous.revision

    def _run(self, *args, data=None):
        match args:
            case ("rev-parse", "--show-toplevel" | "--absolute-git-dir"):
                return CompletedProcess(args, 0, os.fsencode(self.root) + b"\n", b"")
            case ("ls-tree", "-r", "--name-only", "-z", tree, "--", prefix):
                assert data is None and prefix.startswith(".aitm/stories/000/16/")
                assert prefix.endswith("/")
                files = self.trees[tree]
                names = sorted(path for path in files if path.startswith(prefix))
                return CompletedProcess(
                    args, 0, b"".join(name.encode() + b"\0" for name in names), b""
                )
            case _:
                return super()._run(*args, data=data)


class PatchProcess:
    """Map exact patch stdin to an independent expected before and after image."""

    def __init__(self, root):
        self.root = root
        self.expected = {}
        self.observed = set()

    def register(self, raw_patch, path, previous, revised):
        assert raw_patch
        expected = (path, previous, revised)
        assert self.expected.setdefault(raw_patch, expected) == expected

    def run(self, argv, *, cwd, input, capture_output, check, env):
        assert argv == ["git", "apply", "--whitespace=nowarn", "--", "-"]
        assert capture_output is True and check is False
        assert isinstance(cwd, Path) and cwd.resolve() == cwd and cwd.is_dir()
        assert cwd.name.startswith("aitm-review-")
        assert cwd != self.root and not (cwd / ".git").exists()
        assert env == {
            "PATH": os.environ.get("PATH", os.defpath),
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CEILING_DIRECTORIES": str(cwd.parent),
            "LC_ALL": "C",
        }
        path, previous, revised = self.expected[input]
        target = cwd / path
        assert (target.read_bytes() if target.is_file() else None) == previous
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(revised)
        self.observed.add(input)
        return CompletedProcess(argv, 0, b"", b"")


@dataclass
class DocumentReview:
    repo: ReviewRepository
    workspace: Workspace
    binding: Binding
    policy_digest: str
    anchor: Path
    mapping: Path
    scratch: Path
    process: PatchProcess

    @property
    def options(self):
        return (
            "--story",
            "16",
            "--binding",
            self.binding.identity,
            "--generation",
            str(self.binding.generation),
            "--session",
            self.binding.session,
        )

    def cli(self, *arguments):
        result = CliRunner().invoke(build_cli(), ["--json", *arguments])
        if not result.stdout:
            raise AssertionError(result.output) from result.exception
        return json.loads(result.stdout)

    def bundle(self, name, path, level, base, final):
        folder = self.scratch / name
        _review(folder, path, level, base, final)
        self.process.register(
            (folder / "patch-000.diff").read_bytes(), path, None, base
        )
        if base != final:
            self.process.register(
                (folder / "patch-001.diff").read_bytes(), path, base, final
            )
        return folder


@pytest.fixture(name="document_review")
def document_review(tmp_path, monkeypatch):
    active = True
    process = None

    def guard(event, _args):
        if active and event in {
            "subprocess.Popen",
            "os.exec",
            "os.posix_spawn",
            "os.spawn",
            "os.system",
            "os.fork",
            "os.forkpty",
        }:
            raise AssertionError(f"Unexpected process launch during C26: {event}")

    sys.addaudithook(guard)

    def setup(plan):
        nonlocal process
        root = tmp_path / "workspace"
        root.mkdir()
        repo = ReviewRepository(
            root, {EVENTS: graduated(), PLAN: plan, DESIGN: DESIGN_BYTES}
        )
        process = PatchProcess(root)
        anchor = installation(repo, repo.genesis.revision)
        anchor = replace(
            anchor, store=anchor.store.model_copy(update={"planning_remote": REMOTE})
        )
        anchor_file = tmp_path / "anchor.json"
        anchor_file.write_text(anchor.store.model_dump_json())
        mapping = tmp_path / "mapping.json"
        mapping.write_text(
            json.dumps(
                {
                    "evidence": "fixture identities",
                    "bindings": [
                        {
                            "participant": {
                                "namespace": "recorded-session",
                                "session": name,
                                "provider": name,
                            },
                            "session_id": name,
                            "provider_family": name,
                        }
                        for name in ("fixture", "other")
                    ],
                }
            )
        )

        def refresh(request):
            assert request.installation is anchor
            _, current = repo.observe_shared()
            shared = RefObservation(
                ref=PLANNING, remote=REMOTE, observed_commit=repo.shared.revision
            )
            return RefreshedViews(
                local=RefObservation(ref=DEFAULT, observed_commit=repo.code.revision),
                planning=RefObservation(ref=PLANNING, observed_commit=current.revision),
                shared=SharedFrontier(
                    ContinuityStatus.VERIFIED,
                    repo.genesis.revision,
                    repo.shared.revision,
                    shared,
                    False,
                ),
                code_freshness=Freshness.FRESH,
            )

        def select_repo(path, ref):
            assert path == root
            assert ref in (PLANNING, "refs/heads/aitm-review-probe")
            return repo

        def active_installation(selected):
            assert selected is repo
            return anchor, repo.code.revision

        def load_installation(selected, store, descriptor):
            assert selected is repo and store == anchor.store and descriptor is None
            return anchor

        monkeypatch.setattr(fetch, "refresh_refs", refresh)
        monkeypatch.setattr(patches, "subprocess", SimpleNamespace(run=process.run))
        monkeypatch.setattr(review_turns, "Repository", select_repo)
        monkeypatch.setattr(review_turns, "load_installation", load_installation)
        monkeypatch.setattr(review_import, "Repository", select_repo)
        monkeypatch.setattr(review_import, "_active_installation", active_installation)
        monkeypatch.chdir(root)
        prepared = preflight_policy(anchor)
        assert (
            prepared.outcome == LocalOutcome.COMPLETED and prepared.policy is not None
        )
        assert prepared.policy.revision == repo.code.revision

        snapshot = repo.tip()
        paths = []
        for path, raw in ((PLAN, plan), (DESIGN, DESIGN_BYTES)):
            file = root / path
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(raw)
            paths.append(
                BoundPath(path=path, digest=raw_digest(raw), revision=snapshot.revision)
            )
        binding = Binding(
            identity="fixture-c26-binding",
            generation=1,
            anchor=anchor.store,
            scope=StoryRef(story=16),
            purpose="planning",
            session="reviewer",
            worktree=str(root),
            git_directory=str(root),
            planning=SourceSnapshot(commit=snapshot.revision, tree=snapshot.tree),
            paths=tuple(paths),
        )
        workspace = Workspace(anchor)
        with workspace.lock():
            workspace.persist(binding)
            assert (
                workspace.require(binding.scope, binding.identity, 1, "reviewer")
                == binding
            )
        return DocumentReview(
            repo,
            workspace,
            binding,
            prepared.policy.source.digest,
            anchor_file,
            mapping,
            tmp_path,
            process,
        )

    yield setup
    active = False
    if process is not None:
        assert process.observed == set(process.expected)
