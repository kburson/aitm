"""Exercise installed bootstrap and adoption using seeded Git facts."""

import sys
from json import loads
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest
from typer.testing import CliRunner

from aitm_core.cli import describe, planning, setup
from aitm_core.cli.app import build_cli
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.services import ServicePorts
from aitm_core.setup import adoption
from aitm_core.setup import init as bootstrap
from aitm_core.store.remote import GitRemoteAdapter
from aitm_core.store.state_filesystem import STATE_FILESYSTEM
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.support.c07 import DEFAULT
from tests.support.c11 import RECORDS, BootstrapRepository
from tests.unit.test_c15 import DESCRIPTION, EVENTS, graduated

LOCAL = ("--local", "--default-branch", "trunk")
TARGET = ("--planning-branch", "project/records")
CONFIG = ".aitm.toml"
WORKFLOW = "aitm-workflow.toml"


def test_lifecycle_implementation_guard_rechecks_exact_ref_then_checked_tree(
    monkeypatch,
):
    from contextlib import nullcontext
    from unittest.mock import Mock, call

    from aitm_core.cli import lifecycle
    from aitm_core.models.binding import BindingPurpose
    from aitm_core.models.common import CommandResult, LocalOutcome
    from aitm_core.store.objects import GitCommandError

    branch = "refs/heads/fixture-implementation"
    commit, tree, drift = "a" * 40, "b" * 40, "c" * 40
    repo = Mock()
    repo.try_read_exact_ref.return_value = commit
    repo.commit_tree_oid.return_value = tree
    binding = SimpleNamespace(
        branch=branch,
        source=SimpleNamespace(commit=commit, tree=tree),
        purpose=BindingPurpose.IMPLEMENTATION,
        attempt="fixture-attempt",
    )
    workspace = SimpleNamespace(repo=repo, lock=nullcontext, require=lambda *_: binding)
    installation = SimpleNamespace(store=object(), code_remote="origin")
    policy = SimpleNamespace(
        source=SimpleNamespace(digest="d" * 64),
        config=SimpleNamespace(
            limits=SimpleNamespace(leaf_agent_hours=4),
            enforcement=SimpleNamespace(mode="enforce"),
        ),
    )
    monkeypatch.setattr(lifecycle, "Repository", Mock())
    monkeypatch.setattr(
        lifecycle, "_active_installation", lambda _: (installation, None)
    )
    monkeypatch.setattr(lifecycle, "Workspace", lambda _: workspace)
    monkeypatch.setattr(
        lifecycle,
        "preflight_policy",
        lambda *_args, **_kwargs: SimpleNamespace(
            outcome=LocalOutcome.COMPLETED, policy=policy, views=None
        ),
    )
    for method in ("backend", "load_profile", "load_extensions"):
        monkeypatch.setattr(lifecycle, method, Mock())

    def guard(observation, *, implementation_binding, **_):
        return implementation_binding(observation)

    def transition(request):
        outcome = (
            LocalOutcome.COMPLETED if request.guard("fixture") else LocalOutcome.REFUSED
        )
        return SimpleNamespace(
            command=CommandResult(operation_id=request.operation_id, local=outcome)
        )

    monkeypatch.setattr(lifecycle, "core_guard", guard)
    monkeypatch.setattr(lifecycle, "transition", transition)
    observer = Mock(return_value=True)
    ports = ServicePorts(implementation_binding=observer)

    def promote():
        return lifecycle.handle(
            ("promote",),
            ("1", "--binding", "fixture", "--generation", "1", "--session", "owner"),
            ports=ports,
        )

    assert promote().local == LocalOutcome.COMPLETED
    assert repo.mock_calls == [
        call.try_read_exact_ref(branch),
        call.commit_tree_oid(commit),
    ]
    observer.assert_called_once_with("fixture", binding)
    observer.reset_mock()

    for head in (None, drift):
        repo.reset_mock()
        repo.try_read_exact_ref.return_value = head
        assert promote().local == LocalOutcome.REFUSED
        assert repo.mock_calls == [call.try_read_exact_ref(branch)]

    repo.reset_mock()
    repo.try_read_exact_ref.return_value = commit
    repo.commit_tree_oid.return_value = drift
    assert promote().local == LocalOutcome.REFUSED
    assert repo.mock_calls == [
        call.try_read_exact_ref(branch),
        call.commit_tree_oid(commit),
    ]

    repo.commit_tree_oid.side_effect = GitCommandError("rev-parse", b"tree unavailable")
    unavailable = promote()
    assert unavailable.local == LocalOutcome.INTEGRITY_ERROR
    assert unavailable.evidence == ("git rev-parse failed: tree unavailable",)
    observer.assert_not_called()


@pytest.fixture
def boundary(tmp_path, monkeypatch):
    active = True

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
            raise AssertionError(f"Unexpected process launch in C11: {event}")

    sys.addaudithook(guard)
    views = {}

    def register(repo):
        views[repo.root] = {None: repo}
        return repo

    def repository(path, ref):
        refs = views[path.resolve()]
        if ref not in refs:
            refs[ref] = refs[None].at_ref(ref)
        return refs[ref]

    for module in (setup, bootstrap, adoption, planning, describe):
        monkeypatch.setattr(module, "Repository", repository)

    def cli(repo, *args):
        with monkeypatch.context() as patch:
            patch.chdir(repo.root)
            result = CliRunner().invoke(build_cli(), ["--json", *args])
        if not result.stdout:
            raise AssertionError(result.output) from result.exception
        return result.exit_code, loads(result.stdout)

    def writer(*, hosted=False):
        return register(BootstrapRepository(tmp_path / "writer", hosted=hosted))

    yield SimpleNamespace(register=register, writer=writer, cli=cli)
    active = False


@pytest.mark.parametrize("symbolic_heads", [0, 1, 2])
def test_setup_requires_one_head_before_reading_selected_input_text(
    boundary, tmp_path, monkeypatch, symbolic_heads
):
    repo = boundary.writer(hosted=True)
    policy_path = tmp_path / "policy.toml"
    workflow_path = tmp_path / "workflow.toml"
    policy = "policy = 'ñ'\n"
    workflow = "workflow = 'exact'\n"
    endpoint = Mock(
        return_value=b"ref: refs/heads/release/next\tHEAD\n" * symbolic_heads
        + b"ref: refs/tags/rejected\tHEAD\n"
        + b"0123456789012345678901234567890123456789\tHEAD\n"
    )
    read_text = Mock(
        side_effect={policy_path: policy, workflow_path: workflow}.__getitem__
    )
    completed = CommandResult(operation_id="fixture", local=LocalOutcome.COMPLETED)
    adopt = Mock(return_value=SimpleNamespace(command=completed))
    monkeypatch.setattr(GitRemoteAdapter, "read_default_head", endpoint, raising=False)
    monkeypatch.setattr(STATE_FILESYSTEM, "read_input_text", read_text, raising=False)
    monkeypatch.setattr(setup, "adopt_committed", adopt)

    status, result = boundary.cli(
        repo,
        "init",
        "--review-policy",
        str(policy_path),
        "--workflow",
        str(workflow_path),
    )

    endpoint.assert_called_once_with("origin")
    if symbolic_heads != 1:
        assert status == 3 and "remote default is ambiguous" in result["evidence"][0]
        read_text.assert_not_called()
        adopt.assert_not_called()
        return
    assert status == 0 and result["local"] == "completed"
    assert read_text.call_args_list == [call(policy_path), call(workflow_path)]
    (request,) = adopt.call_args.args
    assert (request.default_branch, request.code_remote) == ("release/next", "origin")
    assert (request.review_policy, request.workflow) == (policy, workflow)


def test_init_resume_preserves_one_genesis_without_committing_policy(
    boundary, policy_inputs
):
    repo = boundary.writer()
    code = repo.tip_at(DEFAULT)
    status, proposal = boundary.cli(repo, "init", *LOCAL, *TARGET, *policy_inputs)
    assert status == 4
    assert (proposal["local"], proposal["publication"]) == ("completed", "pending")
    assert "git add -- .aitm.toml aitm-workflow.toml" in proposal["evidence"]
    assert (
        'git commit -m "Configure AITM" -- .aitm.toml aitm-workflow.toml'
        in proposal["evidence"]
    )
    assert "aitm init" in proposal["evidence"]
    initial = repo.tip_at(RECORDS)
    ancestry = tuple(repo._lineage(initial.revision))
    assert len(ancestry) == 2
    assert repo.subjects[ancestry[-1]] == "aitm-planning-root: v1"

    config = repo.root / CONFIG
    original = config.read_bytes()
    config.unlink()
    _, resumed = boundary.cli(repo, "init")
    assert resumed["operation_id"] == proposal["operation_id"], resumed
    assert repo.tip_at(RECORDS) == initial
    assert config.read_bytes() == original
    assert repo.tip_at(DEFAULT) == code
    assert repo.trees[code.tree] == {}

    repo.land_policy()
    _, ready = boundary.cli(repo, "init", *LOCAL, *TARGET)
    assert (ready["local"], ready["publication"]) == ("completed", "not-applicable")
    assert (repo.state / "bootstrap.json").read_bytes()
    assert (repo.state / "installation.json").is_file()

    story = boundary.register(
        repo.checkout(repo.root.with_name("story"), "refs/heads/story")
    )
    (story.root / CONFIG).write_text("untrusted story policy")
    (story.root / WORKFLOW).write_text("untrusted story workflow")
    _, checked = boundary.cli(story, "init", *LOCAL, *TARGET)
    assert checked["local"] == "completed", checked
    assert checked["operation_id"] == proposal["operation_id"]
    assert (story.root / CONFIG).read_text() == "untrusted story policy"
    assert (story.root / WORKFLOW).read_text() == "untrusted story workflow"


@pytest.mark.parametrize("name", ["trunk", "bad..name"])
def test_init_refuses_invalid_or_code_branch(boundary, name):
    repo = boundary.writer()
    before = dict(repo.refs)
    _, result = boundary.cli(repo, "init", *LOCAL, "--planning-branch", name)
    assert result["local"] == "integrity-error", result
    assert repo.refs == before
    assert not (repo.root / CONFIG).exists()


def test_init_preserves_unrecognized_local_planning_history(boundary):
    repo = boundary.writer()
    repo.refs[RECORDS] = repo.refs[DEFAULT]
    before = dict(repo.refs)
    _, result = boundary.cli(repo, "init", *LOCAL, *TARGET)
    assert result["local"] == "integrity-error", result
    assert repo.refs == before
    assert not (repo.root / CONFIG).exists()


def test_hosted_bootstrap_waits_for_landed_policy_and_retained_publication(
    boundary, policy_inputs
):
    writer = boundary.writer(hosted=True)
    unlanded = writer.refs[DEFAULT]
    _, proposal = boundary.cli(writer, "init", *TARGET, *policy_inputs)
    assert proposal["publication"] == "pending", proposal
    tip = writer.refs[RECORDS]
    assert writer.remote == {DEFAULT: unlanded}

    landed = writer.land_policy()
    _, still_pending = boundary.cli(writer, "init", *TARGET)
    assert still_pending["publication"] == "pending", still_pending
    assert writer.remote == {DEFAULT: unlanded} and writer.pushes == []
    writer.remote[DEFAULT] = landed.revision

    fresh = boundary.register(writer.clone(writer.root.with_name("fresh")))
    _, waiting = boundary.cli(fresh, "init")
    assert waiting["publication"] == "pending", waiting
    assert {ref for ref in fresh.refs if ref.startswith("refs/heads/")} == {DEFAULT}
    assert not (fresh.state / "installation.json").exists()

    alternate = boundary.register(writer.clone(writer.root.with_name("alternate")))
    original_config = writer.trees[landed.tree][CONFIG]
    original_root = tuple(writer._lineage(tip))[-1]
    assert original_root not in alternate.available
    _, replacement = boundary.cli(
        alternate,
        "init",
        "--reconfigure",
        "--replacement-branch",
        "replacement",
        *policy_inputs,
    )
    assert replacement["publication"] == "pending", replacement
    assert "committed-bootstrap-policy" in replacement["pending"]
    stage = alternate.state / "replacement"
    staged_config = (stage / CONFIG).read_bytes()
    assert b'branch = "replacement"' in staged_config
    assert staged_config != original_config
    assert (stage / WORKFLOW).is_file()
    assert (alternate.root / CONFIG).read_bytes() == original_config
    assert alternate.trees[alternate.tip_at(DEFAULT).tree][CONFIG] == original_config
    assert writer.remote == {DEFAULT: landed.revision}
    replacement_tip = alternate.refs["refs/heads/replacement"]

    _, published = boundary.cli(writer, "init", *TARGET)
    assert published["operation_id"] == proposal["operation_id"]
    assert published["publication"] == "verified", published
    assert writer.remote == {DEFAULT: landed.revision, RECORDS: tip}
    assert writer.pushes == [(RECORDS, f"--force-with-lease={RECORDS}:", tip)]

    _, original_recovered = boundary.cli(alternate, "init")
    assert original_recovered["publication"] == "verified", original_recovered
    assert alternate.refs[RECORDS] == tip
    assert (
        loads((alternate.state / "store-anchor.json").read_bytes())["planning_ref"]
        == RECORDS
    )
    assert alternate.refs["refs/heads/replacement"] == replacement_tip != tip
    assert writer.remote == {DEFAULT: landed.revision, RECORDS: tip}

    _, adopted = boundary.cli(fresh, "init")
    assert adopted["publication"] == "verified", adopted
    assert fresh.refs[RECORDS] == tip
    assert (fresh.state / "installation.json").is_file()

    anchor = fresh.state / "store-anchor.json"
    _, validation = boundary.cli(
        fresh, "planning", "validate", "--anchor", str(anchor), "--refresh"
    )
    assert validation["local"] == "completed", validation
    assert "Shared planning status: verified." in validation["evidence"]

    seed = fresh.create_commit(
        fresh.tip_at(RECORDS), {EVENTS: graduated()}, "fixture-story"
    )
    writer.remote[RECORDS] = seed.revision
    scope = fresh.root / "scope.md"
    scope.write_text("Verify publication against the configured planning ref.\n")
    status, description = boundary.cli(
        fresh,
        "describe",
        "16",
        "--title",
        "Non-default planning",
        "--as",
        "operator",
        "--want",
        "one route",
        "--so-that",
        "the store remains anchored",
        "--scope-file",
        str(scope),
        "--anchor",
        str(anchor),
    )
    assert status == 0, description
    assert description["publication"] == "verified"
    published_snapshot = fresh.read_tree(writer.remote[RECORDS])
    assert (
        scope.read_bytes().strip() in fresh.trees[published_snapshot.tree][DESCRIPTION]
    )
    assert fresh.pushes == [
        (
            RECORDS,
            f"--force-with-lease={RECORDS}:{seed.revision}",
            published_snapshot.revision,
        )
    ]

    del writer.remote[RECORDS]
    _, deleted = boundary.cli(writer, "init", *TARGET)
    assert deleted["publication"] == "pending", deleted
    assert writer.remote == {DEFAULT: landed.revision}
    assert writer.pushes == [(RECORDS, f"--force-with-lease={RECORDS}:", tip)]


def test_reconfigure_continuity_preserves_history_and_refuses_a_forged_anchor(
    boundary, policy_inputs
):
    repo = boundary.writer()
    _, proposal = boundary.cli(repo, "init", *LOCAL, *TARGET, *policy_inputs)
    assert proposal["publication"] == "pending", proposal
    repo.land_policy()
    _, ready = boundary.cli(repo, "init", *LOCAL, *TARGET)
    assert ready["local"] == "completed", ready
    config = repo.root / CONFIG
    original = config.read_text()
    stored = repo.at_ref(RECORDS)
    previous = stored.tip()
    seeded = stored.create_commit(previous, {EVENTS: graduated()}, "fixture-issued-id")
    assert stored.compare_and_swap(seeded.revision, previous.revision)
    next_ref = "refs/heads/next"
    repo.refs[next_ref] = repo.refs[DEFAULT]
    config.write_text(original.replace('"project/records"', '"next"'))
    repo.land_policy()
    _, fenced = boundary.cli(repo, "init", *LOCAL, *TARGET)
    assert fenced["local"] == "integrity-error", fenced
    _, invalid = boundary.cli(repo, "init", *LOCAL, "--reconfigure")
    assert invalid["local"] == "integrity-error", invalid
    anchor = repo.state / "store-anchor.json"
    assert loads(anchor.read_bytes())["planning_ref"] == RECORDS

    repo.refs[next_ref] = seeded.revision
    _, adopted = boundary.cli(repo, "init", *LOCAL, "--reconfigure")
    assert adopted["local"] == "completed", adopted
    assert loads(anchor.read_bytes())["planning_ref"] == next_ref
    assert repo.refs[next_ref] == repo.refs[RECORDS] == seeded.revision
    _, checked = boundary.cli(repo, "init", *LOCAL)
    assert checked["local"] == "completed", checked

    original = config.read_text()
    namespace = next(
        line for line in original.splitlines() if line.startswith("numbering_namespace")
    )
    config.write_text(original.replace(namespace, 'numbering_namespace = "new-issuer"'))
    repo.land_policy()
    _, ordinary = boundary.cli(repo, "init", *LOCAL)
    assert ordinary["local"] == "integrity-error", ordinary
    _, no_proof = boundary.cli(repo, "init", *LOCAL, "--reconfigure")
    assert no_proof["local"] == "integrity-error", no_proof

    def verify(current, candidate, prior_tip, next_tip):
        assert (
            current.issuer.numbering_namespace != candidate.issuer.numbering_namespace
        )
        assert candidate.issuer.numbering_namespace == "new-issuer"
        assert prior_tip == next_tip == seeded.revision
        return True

    verified = adoption.reconfigure(
        adoption.AdoptionProposal(
            bootstrap.InitRequest(repo.root, "trunk"),
            ServicePorts(init_provider=SimpleNamespace(verify_adoption=verify)),
        )
    )
    assert verified.command.local == "completed"
    assert stored.read_blobs(seeded.tree, (EVENTS,))[EVENTS] == graduated()
    assert repo.refs[next_ref] == repo.refs[RECORDS] == seeded.revision
    _, switched = boundary.cli(repo, "init", *LOCAL)
    assert switched["local"] == "completed", switched
