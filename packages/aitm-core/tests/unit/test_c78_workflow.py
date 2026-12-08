"""Installed explanations use the same pinned guards with seeded read ports."""

from hashlib import sha256
from json import dumps, loads

import pytest

from aitm_core.cli import read
from aitm_core.description import DescriptionInput, DescriptionTarget, describe
from aitm_core.services import refresh
from tests.integration.test_c08 import CODE_REMOTE
from tests.integration.test_c28 import PROFILE
from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW
from tests.support.history_reader import anchor_inputs
from tests.support.history_reader import topology as topology
from tests.support.replay import replay_commands as replay_commands
from tests.unit.test_c15 import DESCRIPTION, EVENTS, OWNER, POLICY, STAMP, graduated
from tests.unit.test_c18_workflow import FakeIndex

EXPLAIN_PROFILE = (
    PROFILE.replace(
        b'id = "design"\nlabel = "Design"\n',
        b'id = "design"\nlabel = "Design"\nonExit = ["core.story.identity-recorded", "core.story.description-complete"]\n',
    ).replace(
        b'id = "plan"\nlabel = "Prepare work"\n',
        b'id = "plan"\nlabel = "Prepare work"\naction = ["core.backlog.project"]\n',
    )
    + b"""
[[edges]]
from = "design"
to = "plan"

[[edges]]
from = "dev"
to = "review"
"""
)


def seed_explain(topology, tmp_path, monkeypatch, kind, state, *, complete=True):
    repo = topology.repo
    code = repo.create_commit(
        repo.tip_at(DEFAULT), {WORKFLOW: EXPLAIN_PROFILE}, "Explain policy"
    )
    repo.refs[DEFAULT] = code.revision
    repo.remotes[repo.routes[CODE_REMOTE]][DEFAULT] = code.revision
    initial = loads(graduated())
    initial["data"]["kind"] = kind
    initial["data"]["initial_state"].update(
        workflow_id="project",
        revision=sha256(EXPLAIN_PROFILE).hexdigest(),
        state_id=state,
        label=state.title(),
    )
    raw = dumps(initial).encode() + b"\n"
    if complete:
        operation = describe(
            DescriptionTarget(
                16, {EVENTS: raw, DESCRIPTION: None}, OWNER, POLICY, "describe", STAMP
            ),
            DescriptionInput(
                title="Pinned explanation",
                actor="operator",
                want="guard results",
                so_that="I can act on the pinned evidence",
                scope="Core explain",
            ),
        )
        raw += operation.change.events[0].records[0] + b"\n"
        topology.advance_planning(DESCRIPTION, operation.change.writes[0].content)
    topology.advance_planning(EVENTS, raw)
    anchor = topology.policy.installation
    refresh(anchor)
    options = anchor_inputs(tmp_path / "explicit", anchor)
    monkeypatch.setattr(read, "SQLITE_INDEX", FakeIndex())
    repo.transport.clear()
    return repo, options, code


@pytest.mark.parametrize(
    ("kind", "expected_code"),
    [
        ("story", "kind-capability-unavailable"),
        ("spike", "deliverable"),
        ("epic", "aggregate"),
    ],
)
def test_installed_explain_reports_the_registered_kind_guard(
    topology, tmp_path, replay_commands, monkeypatch, kind, expected_code
):
    repo, options, code = seed_explain(topology, tmp_path, monkeypatch, kind, "dev")
    before = repo.tip()
    result = replay_commands.cli(repo.root, "explain", "16", *options)
    view = result["read"]
    assert view["commit"] == before.revision and view["tree"] == before.tree
    assert "transition" in view, result["evidence"]
    transition = view["transition"]
    assert transition["policy_revision"] == code.revision
    assert transition["source"] == "dev" and transition["target"] == "review"
    assert any(expected_code in guard["code"] for guard in transition["guards"]), (
        transition["guards"],
        transition["reason"],
    )
    assert all(guard["status"] != "pass" for guard in transition["guards"])
    assert transition["next_command"][:3] == ["aitm", "promote", "16"]
    assert repo.transport == [] and repo.refs[PLANNING] == before.revision


def test_explain_reports_actions_and_explicit_refresh_repins(
    topology, tmp_path, replay_commands, monkeypatch
):
    repo, options, _ = seed_explain(topology, tmp_path, monkeypatch, "story", "design")
    before = repo.tip()
    first = replay_commands.cli(repo.root, "explain", "16", *options)
    assert first["read"]["transition"]["pending_actions"] == ["core.backlog.project"]
    assert first["read"]["transition"]["target"] == "plan"
    assert repo.transport == [] and repo.refs[PLANNING] == before.revision
    topology.advance_planning(".aitm/ideas/2026-12/refresh.md", b"# Refreshed view\n")
    second = replay_commands.cli(repo.root, "explain", "16", *options, "--refresh")
    assert second["read"]["tree"] != first["read"]["tree"]
    assert second["read"]["transition"]["target"] == "plan"
    assert any(item[0] == "fetch" for item in repo.transport)
    assert not any(item[0] == "push" for item in repo.transport)


def test_explain_closeout_names_required_inputs_without_running_it(
    topology, tmp_path, replay_commands, monkeypatch
):
    from aitm_core.models.attempts import SourceSnapshot
    from aitm_core.models.binding import Binding, StoryRef
    from aitm_core.store.workspace import Workspace

    repo, options, code = seed_explain(
        topology, tmp_path, monkeypatch, "story", "review"
    )
    installation = topology.policy.installation
    before = repo.tip()
    branch = "refs/heads/explain-candidate"
    repo.refs[branch] = code.revision
    Workspace(installation).persist(
        Binding(
            identity="explain-binding",
            generation=1,
            anchor=installation.store,
            scope=StoryRef(story=16),
            purpose="implementation",
            session="fixture-reader",
            attempt="open-review-attempt",
            branch=branch,
            source=SourceSnapshot(commit=code.revision, tree=code.tree),
            worktree=str(repo.root),
            git_directory=str(repo.common_directory()),
            planning={"commit": before.revision, "tree": before.tree},
            paths=(),
        )
    )
    outcome = replay_commands.cli(repo.root, "explain", "16", *options)
    transition = outcome["read"]["transition"]
    assert transition["source"] == "review" and transition["target"] == "closed"
    assert transition["operation"] == "core.story.finalize-delivery"
    assert transition["next_command"] == [
        "aitm",
        "signoff",
        "16",
        "--binding",
        "explain-binding",
        "--generation",
        "1",
        "--session",
        "fixture-reader",
        "--retro",
        "<retrospective>",
        "--confidence",
        "<confidence>",
    ]
    assert transition["required_inputs"] == ["retrospective", "confidence"]
    assert transition["pending_actions"] == []
    assert {item["status"] for item in transition["guards"]} == {"unknown"}
    assert repo.tip() == before and repo.transport == []


def test_explain_pickup_keeps_unproved_binding_and_source_unknown(
    topology, tmp_path, replay_commands, monkeypatch
):
    repo, options, _ = seed_explain(topology, tmp_path, monkeypatch, "story", "plan")
    before = repo.tip()
    result = replay_commands.cli(repo.root, "explain", "16", *options)
    transition = result["read"]["transition"]
    assert transition["source"] == "plan" and transition["target"] == "dev"
    guards = {row["guard"]: row for row in transition["guards"]}
    assert guards["core.plan.pickup-basis-current"]["status"] == "unknown"
    assert (
        guards["core.plan.pickup-basis-current"]["code"]
        == "current-bound-source-unavailable"
    )
    assert guards["core.dev.binding-ready"]["status"] == "unknown"
    assert transition["required_inputs"] == ["binding", "generation", "session"]
    assert repo.tip() == before and repo.transport == []


def test_explain_reports_pass_and_fail_without_projecting_actions(
    topology, tmp_path, replay_commands, monkeypatch
):
    repo, options, _ = seed_explain(
        topology, tmp_path, monkeypatch, "story", "design", complete=False
    )
    before = repo.tip()
    outcome = replay_commands.cli(repo.root, "explain", "16", *options)
    transition = outcome["read"]["transition"]
    guards = {row["guard"]: row["status"] for row in transition["guards"]}
    assert guards == {
        "core.story.identity-recorded": "pass",
        "core.story.description-complete": "fail",
    }
    assert transition["pending_actions"] == []
    assert repo.tip() == before and repo.transport == []
