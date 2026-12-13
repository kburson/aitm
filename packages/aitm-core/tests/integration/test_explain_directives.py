"""Installed C78 reads C92 directives from the exact current workflow state."""

from dataclasses import dataclass
from hashlib import sha256
from json import dumps
from os import devnull
from pathlib import Path
from subprocess import run

from aitm_core.ext.api import DirectiveRegistration
from aitm_core.ext.discovery import PYTHON_ENTRY_POINTS
from aitm_core.ext.registry import load_extensions
from aitm_core.machine.profile import load_profile
from aitm_core.models.binding import Binding
from aitm_core.models.operations import story_event_path
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _active_installation
from aitm_core.setup.journal import state_directory
from aitm_core.store.objects import Repository
from tests.integration.test_c08 import git, identify
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.integration.test_c28 import PROFILE
from tests.integration.test_local_pickup import EXECUTABLE, cli, completed

DIRECTIVES = {
    "plan": "# Prepare the candidate\n\nRetain the reviewed Plan — exact bytes.\n",
    "dev": "# Implement the candidate\n\nPreserve the accepted scope.\n",
}
SUBSTITUTE = b"Uncommitted replacement instruction.\n"
DECLARATION = """
from pathlib import Path

from aitm_core.ext.api import CapabilityScope, CapabilitySlot, DirectiveRegistration, Extension


def trap():
    Path({trap!r}).write_text("An Explain read dispatched an extension factory")
    raise RuntimeError("Unexpected extension factory dispatch")


def declaration():
    return Extension(
        name="directive-{phase}", namespace="directive-{phase}", version="0.1",
        requires_core=">=0.1", cli_factory=trap,
        directives=(DirectiveRegistration(
            slot=CapabilitySlot(
                id="directive-{phase}.prepare", version=1, kind="directive",
                placements=("action",),
                scope=CapabilityScope(state_ids=("{phase}",), story_kinds=("story",)),
            ),
            markdown="{path}", requested_evidence=("retained-{phase}",),
        ),),
    )
"""


def _directive_path(phase):
    return f".aitm/directives/{phase}.md"


@dataclass(frozen=True)
class DirectiveStory:
    root: Path
    reader: Path
    repo: Repository
    story: int
    read_flags: tuple
    binding_flags: tuple
    code_revision: str
    code_tree: str
    trap: Path

    def promote(self, target):
        return completed(
            self.root, "promote", self.story, "--target", target, *self.binding_flags
        )

    def invariants(self):
        tip = self.repo.tip()
        journal_path = story_event_path(self.story)
        journal = self.repo.read_blobs(tip.tree, (journal_path,))[journal_path]
        return {
            "planning_revision": tip.revision,
            "planning_tree": tip.tree,
            "journal_sha256": sha256(journal).hexdigest(),
            "refs": git(self.root, "for-each-ref", "--format=%(refname) %(objectname)"),
            "heads": [
                git(root, "rev-parse", "HEAD") for root in (self.root, self.reader)
            ],
            "worktrees": [
                git(root, "status", "--porcelain=v1", "--untracked-files=all")
                for root in (self.root, self.reader)
            ],
            "directive_bytes": {
                phase: [
                    (root / _directive_path(phase)).read_bytes().hex()
                    for root in (self.root, self.reader)
                ]
                for phase in DIRECTIVES
            },
        }


def prepare_directive_story(tmp_path, monkeypatch, policy_inputs) -> DirectiveStory:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file")
    metadata = tmp_path / "extensions"
    metadata.mkdir()
    trap = tmp_path / "unexpected-dispatch"
    monkeypatch.setenv("PYTHONPATH", str(metadata))
    monkeypatch.syspath_prepend(str(metadata))
    workflow = PROFILE
    for phase, label in (("plan", b"Prepare work"), ("dev", b"Implement")):
        package = f"directive_{phase}"
        distribution = metadata / f"{package}-0.1.dist-info"
        distribution.mkdir()
        (distribution / "entry_points.txt").write_text(
            f"[aitm.extensions]\ndirective-{phase} = {package}:declaration\n"
        )
        (metadata / f"{package}.py").write_text(
            DECLARATION.format(phase=phase, path=_directive_path(phase), trap=str(trap))
        )
        old = b'label = "' + label + b'"'
        workflow = workflow.replace(
            old, old + f'\naction = ["directive-{phase}.prepare"]'.encode()
        )
    workflow_path = tmp_path / "workflow.toml"
    workflow_path.write_bytes(workflow)

    root = tmp_path / "work"
    root.mkdir()
    git(root, "init", "-q", "-b", "trunk")
    identify(root)
    git(
        root,
        "commit",
        "--allow-empty",
        "-qm",
        "Bootstrap the disposable directive repository",
    )
    init = (
        "init",
        "--local",
        "--default-branch",
        "trunk",
        "--planning-branch",
        "planning",
        "--review-policy",
        policy_inputs[1],
        "--workflow",
        workflow_path,
    )
    proposal, code = cli(root, *init)
    assert (proposal["local"], proposal["publication"], code) == (
        "completed",
        "pending",
        4,
    )
    git(root, "add", ".aitm.toml", "aitm-workflow.toml", ".gitignore")
    git(root, "commit", "-qm", "Commit the fixture workflow from native Init")
    completed(root, *init)

    config = root / ".aitm.toml"
    raw = config.read_bytes()
    assert b"[extensions]\nenabled = []" in raw
    config.write_bytes(
        raw.replace(
            b"[extensions]\nenabled = []",
            b'[extensions]\nenabled = ["directive-plan", "directive-dev"]',
        )
    )
    for phase, markdown in DIRECTIVES.items():
        path = _directive_path(phase)
        source = root / path
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_bytes(markdown.encode())
        git(root, "add", "-f", path)
    git(root, "add", ".aitm.toml")
    git(
        root,
        "commit",
        "-qm",
        "Enable the two installed metadata entries and commit directives",
    )

    installation, _ = _active_installation(Repository(root, "refs/heads/planning"))
    repo = installation.repository
    checked = preflight_policy(installation)
    policy = checked.policy
    assert policy is not None and checked.views.shared.status == "local-only"
    assert policy.config.enforcement.mode == "advisory"
    profile = load_profile(policy)
    source = profile.source
    # The test process may have discovered extensions before the fixture existed.
    registry = load_extensions(policy, runtime=PYTHON_ENTRY_POINTS)
    for phase, markdown in DIRECTIVES.items():
        identifier = f"directive-{phase}.prepare"
        (state,) = (state for state in profile.states if state.id == phase)
        assert state.action == (identifier,)
        assert isinstance(
            registry.resolve(identifier).registration, DirectiveRegistration
        )
        path = _directive_path(phase)
        assert repo.read_blobs(source.tree, (path,))[path] == markdown.encode()
    assert policy.config.extensions.enabled == ("directive-plan", "directive-dev")
    assert (source.revision, source.tree) == (
        git(root, "rev-parse", "refs/heads/trunk"),
        git(root, "rev-parse", "refs/heads/trunk^{tree}"),
    )
    anchor = tmp_path / "anchor.json"
    anchor.write_text(installation.store.model_dump_json())
    read_flags = (
        "--anchor",
        anchor,
        "--installation",
        state_directory(repo) / "installation.json",
    )
    draft = completed(
        root, "draft", "new", "Explain the current directive", *read_flags
    )
    allocated = completed(
        root,
        "graduate",
        "--draft",
        draft["entity"]["identity"],
        "--kind",
        "story",
        "--target",
        "refs/heads/trunk",
    )
    story = int(str(allocated["issue"]).rsplit("-", 1)[-1])
    plan_path = Path(story_event_path(story)).parent / "plan/current.md"
    bound = completed(
        root, "bind", story, "--path", plan_path, "--session", "directive-author"
    )
    lease = Binding.model_validate_json(bound["evidence"][0])
    assert lease.purpose == "planning"
    binding_flags = (
        "--binding",
        lease.identity,
        "--generation",
        lease.generation,
        "--session",
        lease.session,
    )
    reader = tmp_path / "reader"
    git(root, "worktree", "add", "-q", "--detach", str(reader), source.revision)
    for phase in DIRECTIVES:
        (reader / _directive_path(phase)).write_bytes(SUBSTITUTE)
    case = DirectiveStory(
        root,
        reader,
        repo,
        story,
        read_flags,
        binding_flags,
        source.revision,
        source.tree,
        trap,
    )
    case.promote("plan")
    return case


def _assert_directive(case, phase, result, plain):
    rows = result["read"]["transition"].get("directives")
    assert rows is not None, f"installed Explain omitted the current {phase} directive"
    (row,) = rows
    assert (row["capability_id"], row["status"], row["version"]) == (
        f"directive-{phase}.prepare",
        "available",
        1,
    )
    assert row["scope"] == {"state_ids": [phase], "story_kinds": ["story"]}
    assert row["requested_evidence"] == [f"retained-{phase}"]
    markdown = DIRECTIVES[phase]
    assert row["content"] == {
        "path": _directive_path(phase),
        "revision": case.code_revision,
        "tree": case.code_tree,
        "digest": sha256(markdown.encode()).hexdigest(),
        "markdown": markdown,
    }
    alternate = next(value for state, value in DIRECTIVES.items() if state != phase)
    for text in (plain, "\n".join(result["evidence"])):
        assert markdown.strip() in text
        assert _directive_path(phase) in text and case.code_revision in text
        assert alternate.strip() not in text and SUBSTITUTE.decode().strip() not in text
    return row


def test_explain_current_registered_directive(tmp_path, monkeypatch, policy_inputs):
    case = prepare_directive_story(tmp_path, monkeypatch, policy_inputs)
    proof = {}
    for phase in DIRECTIVES:
        before = case.invariants()
        if phase == "dev":
            assert before["planning_revision"] != proof["plan"]["planning_revision"]
        args = ("explain", str(case.story), *map(str, case.read_flags))
        explained = completed(case.reader, *args)
        transition = explained["read"]["transition"]
        assert transition["source"] == phase
        if phase == "plan":
            assert (transition["target"], transition["outcome"]) == ("dev", "completed")
            assert any(
                (guard["guard"], guard["status"], guard["code"])
                == ("core.dev.binding-ready", "fail", "local-pickup-custody-conflict")
                for guard in transition["guards"]
            )
        else:
            assert (transition["target"], transition["outcome"]) == (
                "review",
                "completed",
            )
            assert any(
                (guard["guard"], guard["status"], guard["code"])
                == (
                    "core.dev.review-candidate-current",
                    "unknown",
                    "candidate-attempt-unavailable",
                )
                for guard in transition["guards"]
            )
            assert transition["required_inputs"] == ["binding", "generation", "session"]
        plain = run(
            (EXECUTABLE, *args),
            cwd=case.reader,
            text=True,
            capture_output=True,
            check=False,
        )
        assert plain.returncode == 0, plain.stderr
        assert (explained["read"]["commit"], explained["read"]["tree"]) == (
            before["planning_revision"],
            before["planning_tree"],
        )
        assert case.invariants() == before
        assert not case.trap.exists()
        row = _assert_directive(case, phase, explained, plain.stdout)
        proof[phase] = {
            "operation": explained["operation_id"],
            "transition": transition,
            "plain": plain.stdout,
            "directive": row,
            **before,
        }
        if phase == "plan":
            promoted = case.promote("dev")
            proof[phase]["promoted"] = promoted["operation_id"]
    (tmp_path / "directive-proof.json").write_text(
        dumps(
            {
                "story": case.story,
                "repository": str(case.root),
                "reader": str(case.reader),
                "journal_path": story_event_path(case.story),
                "reads": proof,
                "factory_dispatched": False,
            },
            indent=2,
        )
        + "\n"
    )
