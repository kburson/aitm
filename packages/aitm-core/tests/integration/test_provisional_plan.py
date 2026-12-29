"""Installed authored Plan intake on the original advisory provisional attempt."""

from dataclasses import dataclass
from hashlib import sha256
from json import dumps
from os import devnull
from pathlib import Path

from aitm_core.documents import canonicalize
from aitm_core.events import core_reducers, fold
from aitm_core.models.binding import Binding
from aitm_core.models.documents import DocumentSchema
from aitm_core.models.operations import story_event_path
from aitm_core.rules.trips import current_attempt
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _active_installation
from aitm_core.setup.journal import state_directory
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import Workspace
from tests.integration.test_c08 import git
from tests.integration.test_c11 import policy_inputs as policy_inputs
from tests.integration.test_c28 import PROFILE
from tests.integration.test_c61 import (
    AUTHOR,
    CLOCK,
    PLANNING,
    TARGET,
    _added,
    _coords,
    _identity_map,
    _person,
    _root,
    _rows,
    _write,
    cli,
)
from tests.support.c26 import _review

START = "core.attempt.started"


def _applied(root, *args):
    result, status = cli(root, *args)
    assert (result["local"], result["publication"], status) == (
        "completed",
        "not-applicable",
        0,
    ), (args, result)
    return result


def _story(repo, path):
    snapshot = repo.tip()
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    return snapshot, raw, fold(raw.splitlines(keepends=True), core_reducers())


def _code_refs(root):
    rows = git(root, "for-each-ref", "--format=%(refname) %(objectname)", "refs/heads")
    return tuple(row for row in rows.splitlines() if row.split()[0] != PLANNING)


def _start_and_clock(raw):
    return tuple(
        line
        for line in raw.splitlines(keepends=True)
        if _rows(line)[0]["type"] in (START, CLOCK)
    )


def _portable_review(tmp_path, story, path, plan, level="sar"):
    bundle = tmp_path / level
    _review(bundle, path, level, plan, plan)
    for member in sorted(bundle.glob("*.md")):
        raw = member.read_bytes().replace(b"story: 16\n", f"story: {story}\n".encode())
        if member.name.startswith("reviewer-response-"):
            raw = raw.replace(
                b"reviewer_session: fixture\n", b"reviewer_session: plan-reviewer\n"
            )
        member.write_bytes(raw)
    mapping = _identity_map(
        tmp_path / f"{level}-identities.json",
        _person(AUTHOR, "fixture", "recorded-session"),
        _person("plan-reviewer", "fixture", "recorded-session")
        if level == "sar"
        else _person("other", "other", "recorded-session"),
    )
    return bundle, mapping


@dataclass(frozen=True)
class ProvisionalPlan:
    root: Path
    repo: Repository
    story: int
    path: str


def accept_fixture_design(tmp_path, root, repo, story, scope):
    journal = story_event_path(story)
    directory = Path(journal).parent
    design_path = str(directory / "design" / "current.md")
    acquired = _applied(root, "bind", story, "--session", AUTHOR, "--path", design_path)
    design_flags = _coords(Binding.model_validate_json(acquired["evidence"][0]))
    design = f"---\nschema: aitm.doc/v1\nstory: {story}\nrole: design\n---\n{scope}\n".encode()
    _write(root / design_path, design)
    _applied(root, "sync", story, *design_flags, "--path", design_path)
    bundle, mapping = _portable_review(tmp_path, story, design_path, design, "xpr")
    review_flags = (
        "--story",
        story,
        "--doc",
        design_path,
        *design_flags,
        "--identity-map",
        mapping,
    )
    _applied(
        root,
        "review",
        "import",
        bundle,
        *review_flags,
        "--expected-base",
        sha256(design).hexdigest(),
    )
    (design_id,) = _story(repo, journal)[2].domains["evidence"].document_reviews
    _applied(root, "design", "accept", *review_flags, "--review", design_id)
    _applied(root, "unbind", story, *design_flags, "--path", design_path)
    return design_id


def accept_provisional_plan(tmp_path, monkeypatch, policy_inputs) -> ProvisionalPlan:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", devnull)
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file")
    monkeypatch.delenv("PYTHONPATH", raising=False)
    root = tmp_path / "work"
    _root(root)
    workflow = _write(tmp_path / "workflow.toml", PROFILE)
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
        workflow,
    )
    proposal, status = cli(root, *init)
    assert (proposal["local"], proposal["publication"], status) == (
        "completed",
        "pending",
        4,
    )
    git(root, "add", ".aitm.toml", "aitm-workflow.toml", ".gitignore")
    git(root, "commit", "-qm", "Commit the exact C28 advisory workflow")
    _applied(root, *init)

    installation, _ = _active_installation(Repository(root, PLANNING))
    repo = installation.repository
    checked = preflight_policy(installation)
    policy = checked.policy
    assert (
        checked.views.shared.status == "local-only" and installation.code_remote is None
    )
    assert installation.store.planning_remote is None
    assert policy.config.enforcement.mode == "advisory"
    assert (
        git(root, "rev-parse", TARGET),
        git(root, "rev-parse", f"{TARGET}^{{tree}}"),
    ) == (
        policy.revision,
        policy.tree,
    )
    read = (
        "--anchor",
        _write(tmp_path / "anchor.json", installation.store.model_dump_json()),
        "--installation",
        state_directory(repo) / "installation.json",
    )
    body = _write(
        tmp_path / "draft.md", "# Provisional Plan\n\nRetain the exact scope.\n"
    )
    draft = _applied(
        root, "draft", "new", "Retain provisional Plan", *read, "--body-file", body
    )
    allocated = _applied(
        root,
        "graduate",
        "--draft",
        draft["entity"]["identity"],
        "--kind",
        "story",
        "--target",
        TARGET,
    )
    story = int(str(allocated["issue"]).rsplit("-", 1)[-1])
    journal = story_event_path(story)
    directory = Path(journal).parent
    path = str(directory / "plan" / "current.md")

    design_id = accept_fixture_design(
        tmp_path,
        root,
        repo,
        story,
        "Preserve the original attempt when accepting a late plan.",
    )
    acquired = _applied(root, "bind", story, "--session", AUTHOR, "--path", path)
    lease = Binding.model_validate_json(acquired["evidence"][0])
    assert lease.scope.story == story and lease.purpose == "planning"
    (leased_path,) = lease.paths
    assert leased_path.path == path and leased_path.digest is None
    flags = _coords(lease)
    _applied(root, "promote", story, "--target", "plan", *flags)
    promotion = _applied(root, "promote", story, "--target", "dev", *flags)
    entered, entered_raw, state = _story(repo, journal)
    refs = _code_refs(root)
    attempt = current_attempt(state)
    life = state.domains["lifecycle"]
    assert (
        life.workflow_state.state_id == "dev" and "plan" not in life.accepted_documents
    )
    assert (life.workflow_state.workflow_id, life.workflow_state.revision) == (
        "project",
        policy.workflow.digest,
    )
    assert repo.read_blobs(entered.tree, (path,))[path] is None
    assert (
        attempt.started.provisional
        and attempt.clock_mode == "active"
        and not attempt.closed
    )
    assert (
        attempt.binding
        is attempt.source
        is attempt.plan_generation
        is attempt.reconciliation
        is None
    )
    assert (
        attempt.started.binding
        is attempt.started.source
        is attempt.started.plan_generation
        is None
    )
    assert (
        not attempt.executions
        and not attempt.implementation_rebounds
        and not attempt.initial_implementation_event
    )
    start_row, clock_row = _start_and_clock(entered_raw)
    start, clock = _rows(start_row + clock_row)
    assert start["operation_id"] == clock["operation_id"] == promotion["operation_id"]
    assert clock["data"]["cause_event_id"] == start["id"]
    assert (
        clock["data"]["from"],
        clock["data"]["to"],
        clock["data"]["generation"],
    ) == (
        None,
        "active",
        attempt.generation,
    )

    header = {
        "schema": "aitm.doc/v1",
        "story": story,
        "role": "plan",
        "title": "Same provisional scope",
        "source": f"source:{policy.revision}:{policy.tree}",
    }
    plan = f"---\n{dumps(header)}\n---\n# Scope\n\nRetain this exact authored Plan.\n".encode()
    plan_file = _write(root / path, plan)
    raw_digest = sha256(plan).hexdigest()
    canonical = canonicalize(plan, DocumentSchema()).canonical_sha256

    synced = _applied(root, "sync", story, *flags, "--path", path)
    synced_tip, synced_log, _ = _story(repo, journal)
    assert synced_tip != entered and synced_log == entered_raw
    assert (
        repo.read_blobs(synced_tip.tree, (path,))[path]
        == plan_file.read_bytes()
        == plan
    )
    workspace = Workspace(installation)
    current = workspace.require(
        lease.scope, lease.identity, lease.generation, lease.session
    )
    (pinned_path,) = current.paths
    assert (pinned_path.path, pinned_path.digest) == (path, raw_digest)

    bundle, mapping = _portable_review(tmp_path, story, path, plan)
    review_flags = ("--story", story, "--doc", path, *flags, "--identity-map", mapping)
    imported = _applied(
        root, "review", "import", bundle, *review_flags, "--expected-base", raw_digest
    )
    pre_accept, imported_raw, state = _story(repo, journal)
    ((review_id, review),) = [
        item
        for item in state.domains["evidence"].document_reviews.items()
        if item[0] != design_id
    ]
    completion = review.completion
    assert (
        completion.level,
        completion.path,
        completion.outcome,
        completion.final_digest,
    ) == (
        "sar",
        path,
        "exhausted",
        canonical,
    )
    assert f"Review record {review_id}." in imported["evidence"]
    assert set(review.turns) == {(1, "author"), (1, "reviewer")}
    capsule = Path(completion.manifest_path).parent
    for member in bundle.iterdir():
        retained_path = str(capsule / member.name)
        assert (
            repo.read_blobs(pre_accept.tree, (retained_path,))[retained_path]
            == member.read_bytes()
        )
    assert plan_file.read_bytes() == plan

    map_bytes = mapping.read_bytes()
    map_digest = sha256(map_bytes).hexdigest()
    map_path = str(directory / "evidence" / "review-identities" / f"{map_digest}.json")
    assert repo.read_blobs(pre_accept.tree, (map_path,))[map_path] is None
    accept_args = ("plan", "accept", *review_flags, "--review", review_id)
    accepted = _applied(root, *accept_args)
    final, raw, state = _story(repo, journal)
    (event,) = _added(imported_raw, raw)
    assert (event["type"], event["operation_id"]) == (
        "core.doc.accepted",
        accepted["operation_id"],
    )
    fact = state.domains["lifecycle"].accepted_documents["plan"]
    assert (
        fact.path,
        fact.raw_digest,
        fact.canonical_digest,
        fact.source_planning_sha,
    ) == (
        path,
        raw_digest,
        canonical,
        pre_accept.revision,
    )
    assert fact.levels == ("sar",) and fact.policy_digest == policy.source.digest
    assert set(fact.review_refs) == {completion.manifest_path, map_path}
    assert repo.read_blobs(final.tree, (path, map_path)) == {
        path: plan,
        map_path: map_bytes,
    }
    design_map = state.domains["lifecycle"].accepted_documents["design"].review_refs[-1]
    assert set(repo.tree_path_names_under(final.tree, str(Path(map_path).parent))) == {
        design_map,
        map_path,
    }
    assert current_attempt(state) == attempt and _start_and_clock(raw) == (
        start_row,
        clock_row,
    )
    assert _code_refs(root) == refs and git(root, "symbolic-ref", "HEAD") == TARGET

    shown = _applied(root, "show", story, *read, "--refresh")
    assert (
        shown["read"]["commit"],
        shown["read"]["tree"],
        shown["read"]["rows"][0]["state"],
    ) == (
        final.revision,
        final.tree,
        "dev",
    )
    _applied(root, *accept_args)
    assert _story(repo, journal) == (final, raw, state)
    assert repo.read_blobs(final.tree, (path, map_path)) == {
        path: plan,
        map_path: map_bytes,
    }
    assert plan_file.read_bytes() == plan and _code_refs(root) == refs
    cold_install, _ = _active_installation(Repository(root, PLANNING))
    cold = Workspace(cold_install).require(
        lease.scope, lease.identity, lease.generation, lease.session
    )
    assert (
        cold.purpose,
        cold.worktree,
        cold.git_directory,
        cold.branch,
        cold.source,
    ) == (
        "planning",
        lease.worktree,
        lease.git_directory,
        None,
        None,
    )
    assert cold.paths == current.paths
    _write(
        tmp_path / "proof.json",
        dumps(
            {
                "story": story,
                "source": header["source"],
                "policy_digest": policy.source.digest,
                "workflow_digest": policy.workflow.digest,
                "refs": refs,
                "entered": {"commit": entered.revision, "tree": entered.tree},
                "synced": {
                    "commit": synced_tip.revision,
                    "operation": synced["operation_id"],
                },
                "imported": {
                    "commit": pre_accept.revision,
                    "operation": imported["operation_id"],
                    "sar": review_id,
                },
                "accepted": {
                    "commit": final.revision,
                    "tree": final.tree,
                    "operation": accepted["operation_id"],
                },
                "plan_digest": raw_digest,
                "identity_map": {"path": map_path, "sha256": map_digest},
                "attempt": attempt.started.model_dump(mode="json"),
                "start": start,
                "clock": clock,
                "journal_sha256": sha256(raw).hexdigest(),
            },
            indent=2,
        ),
    )
    return ProvisionalPlan(root, repo, story, path)


def test_provisional_plan_sync_review_and_accept(tmp_path, monkeypatch, policy_inputs):
    accept_provisional_plan(tmp_path, monkeypatch, policy_inputs)
