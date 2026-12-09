"""Installed explanations use the same pinned guards with seeded read ports."""

from hashlib import sha256
from json import dumps, loads

import pytest

from aitm_core.cli import explanation, read
from aitm_core.description import DescriptionInput, DescriptionTarget, describe
from aitm_core.ext.api import (
    CapabilityScope,
    CapabilitySlot,
    DirectiveRegistration,
    Extension,
)
from aitm_core.services import ServicePorts, refresh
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


def seed_explain(
    topology,
    tmp_path,
    monkeypatch,
    kind,
    state,
    *,
    complete=True,
    profile=EXPLAIN_PROFILE,
    files=None,
    current_revision=None,
):
    repo = topology.repo
    code = repo.create_commit(
        repo.tip_at(DEFAULT), {WORKFLOW: profile, **(files or {})}, "Explain policy"
    )
    repo.refs[DEFAULT] = code.revision
    repo.remotes[repo.routes[CODE_REMOTE]][DEFAULT] = code.revision
    initial = loads(graduated())
    initial["data"]["kind"] = kind
    initial["data"]["initial_state"].update(
        workflow_id="project",
        revision=current_revision or sha256(profile).hexdigest(),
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
    assert "directives" not in first["read"]["transition"]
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


PLAN_DIRECTIVE = "fixture.plan"
NEXT_DIRECTIVE = "fixture.next"
ORDINARY_ACTION = "fixture.existing"
PLAN_MARKDOWN = ".aitm/directives/plan.md"
NEXT_MARKDOWN = ".aitm/directives/next.md"
DIRECTIVE_RAW = "# Vérifier le Plan\r\n\r\nGarder les preuves.\r\n".encode()


def directive_explain(
    topology,
    tmp_path,
    monkeypatch,
    *,
    state="plan",
    kind="story",
    current_slot=PLAN_DIRECTIVE,
    ordered=False,
    malformed=False,
    scope=("plan", "closed"),
    enabled=True,
    requirements=">=0.1,<0.2",
    raw=DIRECTIVE_RAW,
    current_revision=None,
):
    def registration(identifier, path, states):
        return DirectiveRegistration(
            slot=CapabilitySlot(
                id=identifier,
                version=2,
                kind="directive",
                placements=("action",),
                scope=CapabilityScope(state_ids=states, story_kinds=("story",)),
            ),
            markdown=path,
            requested_evidence=("exact-document",),
        )

    def effect():
        pytest.fail("Explain must not instantiate an effect factory")

    manifest = Extension(
        name="fixture",
        namespace="fixture",
        version="0.1",
        requires_core=requirements,
        capabilities=(
            CapabilitySlot(
                id=ORDINARY_ACTION,
                version=1,
                kind="action",
                placements=("action",),
                execution="queued",
            ),
        ),
        directives=(
            registration(PLAN_DIRECTIVE, PLAN_MARKDOWN, scope),
            registration(
                NEXT_DIRECTIVE, NEXT_MARKDOWN, ("dev", "plan") if ordered else ("dev",)
            ),
        ),
        cli_factory=effect,
        githost_factory=effect,
        backlog_factory=effect,
    )
    monkeypatch.setattr(
        explanation,
        "ServicePorts",
        lambda: ServicePorts(extension_declarations=(manifest,)),
    )
    profile = EXPLAIN_PROFILE.replace(
        b'id = "dev"\nlabel = "Implement"\n',
        b'id = "dev"\nlabel = "Implement"\naction = ["fixture.next"]\n',
    )
    slots = (
        (NEXT_DIRECTIVE, ORDINARY_ACTION, current_slot) if ordered else (current_slot,)
    )
    configured = ("action = " + dumps(slots)).encode()
    if malformed:
        profile = profile.replace(
            b'action = ["fixture.next"]', b'action = ["fixture.plan"]'
        )
    if state == "closed":
        profile = profile.replace(
            b'label = "Close"\n', b'label = "Close"\n' + configured + b"\n"
        )
    else:
        profile = profile.replace(b'action = ["core.backlog.project"]', configured)
    repo = topology.repo
    config = repo.read_blobs(repo.tip_at(DEFAULT).tree, (".aitm.toml",))[".aitm.toml"]
    if enabled:
        config = config.replace(b"enabled = []", b'enabled = ["fixture"]')
    return seed_explain(
        topology,
        tmp_path,
        monkeypatch,
        kind,
        state,
        profile=profile,
        files={
            ".aitm.toml": config,
            **({PLAN_MARKDOWN: raw} if raw is not None else {}),
            NEXT_MARKDOWN: b"# Later\n",
        },
        current_revision=current_revision,
    )


@pytest.mark.parametrize("state", ("plan", "closed"))
def test_current_directive_is_pinned_even_without_an_eligible_edge(
    topology, tmp_path, replay_commands, monkeypatch, state
):
    repo, options, code = directive_explain(
        topology, tmp_path, monkeypatch, state=state
    )
    before = repo.tip()
    result = replay_commands.cli(repo.root, "explain", "16", *options)
    transition = result["read"]["transition"]
    assert transition["source"] == state
    assert transition["target"] == ("dev" if state == "plan" else None)
    assert transition["outcome"] == "refused"
    assert transition["directives"] == [
        {
            "status": "available",
            "capability_id": PLAN_DIRECTIVE,
            "version": 2,
            "scope": {"state_ids": ["plan", "closed"], "story_kinds": ["story"]},
            "requested_evidence": ["exact-document"],
            "content": {
                "path": PLAN_MARKDOWN,
                "revision": code.revision,
                "tree": code.tree,
                "digest": sha256(DIRECTIVE_RAW).hexdigest(),
                "markdown": DIRECTIVE_RAW.decode(),
            },
            "reason": None,
        }
    ]
    assert DIRECTIVE_RAW.decode() in "\n".join(result["evidence"])
    assert any(
        PLAN_DIRECTIVE in line and PLAN_MARKDOWN in line for line in result["evidence"]
    )
    assert (result["read"]["commit"], result["read"]["tree"]) == (
        before.revision,
        before.tree,
    )
    assert repo.tip() == before and repo.transport == []


def test_directive_uses_admitted_code_tree_if_the_ref_moves(
    topology,
    tmp_path,
    replay_commands,
    monkeypatch,
):
    repo, options, code = directive_explain(topology, tmp_path, monkeypatch)
    other = repo.create_commit(
        code, {PLAN_MARKDOWN: b"# Later snapshot\n"}, "Move code"
    )
    observe = explanation.preflight_policy_observation

    def admitted(*args):
        checked = observe(*args)
        repo.refs[DEFAULT] = other.revision
        return checked

    monkeypatch.setattr(explanation, "preflight_policy_observation", admitted)
    result = replay_commands.cli(repo.root, "explain", "16", *options)
    (view,) = result["read"]["transition"]["directives"]
    assert view["content"]["revision"] == code.revision
    assert view["content"]["tree"] == code.tree
    assert view["content"]["markdown"] == DIRECTIVE_RAW.decode()
    assert repo.refs[DEFAULT] == other.revision


@pytest.mark.parametrize(
    ("kwargs", "status", "reason", "failure"),
    [
        ({"enabled": False}, "disabled", "disabled by committed policy", None),
        ({"requirements": ">=100"}, "incompatible", "requires Core", None),
        ({"raw": None}, "unavailable", "regular file", None),
        ({"raw": b"\xff"}, "unavailable", "UTF-8", None),
        ({}, "unavailable", "cannot read committed blob", "read"),
        ({}, "unavailable", "regular file", "nonregular"),
    ],
    ids=(
        "disabled",
        "incompatible",
        "missing-blob",
        "invalid-utf8",
        "unreadable-blob",
        "nonregular",
    ),
)
def test_current_directive_holds_without_releasing_content(
    topology,
    tmp_path,
    replay_commands,
    monkeypatch,
    kwargs,
    status,
    reason,
    failure,
):
    repo, options, code = directive_explain(topology, tmp_path, monkeypatch, **kwargs)
    read_blobs = repo.read_blobs
    regular = repo.has_regular_blob

    def read_committed(tree, paths):
        if PLAN_MARKDOWN in paths:
            if failure == "read":
                raise OSError("cannot read committed blob")
            assert status == "unavailable" and failure != "nonregular"
        return read_blobs(tree, paths)

    def regular_blob(tree, path):
        if path == PLAN_MARKDOWN:
            assert status == "unavailable"
            assert tree == code.tree
            if failure == "nonregular":
                return False
        return regular(tree, path)

    monkeypatch.setattr(repo, "read_blobs", read_committed)
    monkeypatch.setattr(repo, "has_regular_blob", regular_blob)
    result = replay_commands.cli(repo.root, "explain", "16", *options)
    transition = result["read"]["transition"]
    if status in {"disabled", "incompatible"}:
        assert transition["reason"] == "guard-refused", result["evidence"]
    (view,) = transition["directives"]
    assert view["capability_id"] == PLAN_DIRECTIVE
    assert view["status"] == status
    assert view["content"] is None and reason in view["reason"]
    assert any(PLAN_DIRECTIVE in line and reason in line for line in result["evidence"])


@pytest.mark.parametrize(
    ("kwargs", "expected_reason"),
    [
        (
            {"current_slot": "fixture.directive.unregistered"},
            "guard-refused",
        ),
        (
            {"current_slot": "fixture.directive.unregistered", "malformed": True},
            "invalid-configured-profile",
        ),
        ({"current_slot": ORDINARY_ACTION}, "guard-refused"),
        ({"state": "removed"}, "configured edge is unavailable"),
        ({"scope": ("review",)}, "invalid-configured-profile"),
        ({"kind": "spike"}, "deliverable-binding-unavailable"),
        ({"current_revision": "a" * 64}, "workflow reconciliation is required"),
    ],
    ids=(
        "missing-action",
        "invalid-profile",
        "ordinary-action",
        "absent-state",
        "state-scope",
        "kind-scope",
        "stale-workflow",
    ),
)
def test_unproven_current_directive_never_reads_markdown(
    topology,
    tmp_path,
    replay_commands,
    monkeypatch,
    kwargs,
    expected_reason,
):
    repo, options, _ = directive_explain(topology, tmp_path, monkeypatch, **kwargs)
    regular = repo.has_regular_blob

    def regular_blob(tree, path):
        assert path not in {PLAN_MARKDOWN, NEXT_MARKDOWN}
        return regular(tree, path)

    monkeypatch.setattr(repo, "has_regular_blob", regular_blob)
    result = replay_commands.cli(repo.root, "explain", "16", *options)
    transition = result["read"]["transition"]
    assert transition["reason"] == expected_reason, result["evidence"]
    assert "directives" not in transition
    if "unregistered" in kwargs.get("current_slot", ""):
        assert any(
            "fixture.directive.unregistered" in line
            and "missing" in line
            and "unregistered" in line
            for line in result["evidence"]
        )


def test_multiple_current_directives_follow_profile_order(
    topology,
    tmp_path,
    replay_commands,
    monkeypatch,
):
    repo, options, _ = directive_explain(topology, tmp_path, monkeypatch, ordered=True)
    result = replay_commands.cli(repo.root, "explain", "16", *options)
    views = result["read"]["transition"]["directives"]
    assert [view["capability_id"] for view in views] == [NEXT_DIRECTIVE, PLAN_DIRECTIVE]
    assert [view["content"]["path"] for view in views] == [NEXT_MARKDOWN, PLAN_MARKDOWN]
