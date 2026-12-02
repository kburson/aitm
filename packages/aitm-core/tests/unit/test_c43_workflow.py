"""Exercise installed sync and action retry against a cold seeded worker."""

from dataclasses import replace
from hashlib import sha256
from json import dumps, loads

from aitm_core.services import preflight_policy
from aitm_core.setup.init import _record_installation
from tests.integration.test_c08 import CODE_REMOTE, PLANNING_REMOTE, configured_settings
from tests.support.c07 import DEFAULT, PLANNING, WORKFLOW, WORKFLOW_BYTES, installation
from tests.support.replay import ReplayRepository
from tests.support.replay import replay_commands as replay_commands
from tests.unit.test_c15 import EVENTS, graduated

PLAN = ".aitm/stories/000/16/plan/current.md"


def test_installed_sync_replays_a_published_action_after_restart(
    tmp_path, replay_commands
):
    history = graduated()
    pending = {
        "v": 1,
        "id": "project-on-backlog",
        "ts": "2026-11-29T12:00:00Z",
        "type": "core.action.pending",
        "story": 16,
        "actor": {"kind": "tool"},
        "operation_id": "project-on-backlog",
        "sequence": 2,
        "prior_log_digest": sha256(history).hexdigest(),
        "data": {
            "origin_operation": "project-on-backlog",
            "owner": "core",
            "action_id": "core.backlog.project",
            "owner_version": "1",
            "target_version": 1,
            "attempt": None,
            "workflow": {
                **loads(history)["data"]["initial_state"],
                "terminal": False,
                "capability": None,
            },
        },
    }
    original = ReplayRepository(tmp_path / "publisher")
    genesis = original.genesis.revision
    code = original.create_commit(
        original.tip_at(DEFAULT),
        {".aitm.toml": configured_settings(genesis).encode(), WORKFLOW: WORKFLOW_BYTES},
        "Committed restart policy",
    )
    original.refs[DEFAULT] = code.revision
    original.anchor_remote(CODE_REMOTE, DEFAULT)
    original.anchor_remote(PLANNING_REMOTE, PLANNING)
    pending_bytes = history + dumps(pending).encode() + b"\n"
    authored = b"Unchanged authored plan.\n"
    original.publish(PLANNING_REMOTE, PLANNING, {EVENTS: pending_bytes})
    retained = original.publish(PLANNING_REMOTE, PLANNING, {PLAN: authored})
    shared = original.remotes[original.routes[PLANNING_REMOTE]]
    restarted = original.restart(tmp_path / "restarted")
    replay_commands.register(restarted)
    assert restarted.refs[PLANNING] == genesis
    assert retained not in restarted.available
    assert not restarted.state.exists()
    base = installation(restarted, genesis)
    anchor = replace(
        base,
        store=base.store.model_copy(update={"planning_remote": PLANNING_REMOTE}),
        code_remote=CODE_REMOTE,
        code_remote_ref=DEFAULT,
    )
    policy = preflight_policy(anchor).policy
    assert policy is not None and policy.revision == code.revision
    assert restarted.tip().revision == shared[PLANNING] == retained
    _record_installation(anchor, policy.revision)
    cli = replay_commands.cli

    bound = cli(restarted.root, "bind", "16", "--session", "writer", "--path", PLAN)
    assert bound["local"] == "completed", bound
    lease = loads(bound["evidence"][0])
    result = cli(
        restarted.root,
        "sync",
        "16",
        "--binding",
        lease["identity"],
        "--generation",
        str(lease["generation"]),
        "--session",
        "writer",
    )
    assert result["local"] == "completed", result
    published = shared[PLANNING]
    assert published != retained and restarted.tip().revision == published
    committed = original.trees[original.commits[published].tree]
    log = committed[EVENTS]
    assert log.startswith(pending_bytes)
    assert committed[PLAN] == authored
    completed = [
        event
        for row in log.splitlines()
        if (event := loads(row))["type"] == "core.action.completed"
    ]
    assert len(completed) == 1, result
    assert completed[0]["data"] == {
        **pending["data"],
        "outcome": "completed",
        "proof_refs": ["projection:local-no-op"],
    }

    retry = cli(
        restarted.root,
        "actions",
        "retry",
        "16",
        "project-on-backlog",
        "core",
        "core.backlog.project",
        "1",
        "1",
    )
    assert retry["local"] == "completed", retry
    assert shared[PLANNING] == published == restarted.tip().revision
    assert original.trees[original.commits[shared[PLANNING]].tree][EVENTS] == log
    assert original.trees[original.commits[shared[PLANNING]].tree][PLAN] == authored
