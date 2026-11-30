"""Prove installed replay against a retained action in a real planning repository."""

from hashlib import sha256
from json import dumps, loads
from pathlib import Path

from aitm_core.services import preflight_policy
from aitm_core.setup.init import _record_installation
from tests.integration.test_c08 import PLANNING, git
from tests.integration.test_c08 import topology as topology
from tests.integration.test_c09 import cloned
from tests.integration.test_c16 import cli
from tests.unit.test_c15 import EVENTS, graduated

PLAN = ".aitm/stories/000/16/plan/current.md"


def test_installed_sync_replays_a_published_action_after_restart(topology, tmp_path):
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
    topology.advance_planning(EVENTS, history + dumps(pending).encode() + b"\n")
    topology.advance_planning(PLAN, b"Unchanged authored plan.\n")
    restarted = cloned(topology, tmp_path)
    installation = restarted.policy.installation
    policy = preflight_policy(installation).policy
    assert policy is not None
    _record_installation(installation, policy.revision)

    bound = cli(restarted.local, "bind", "16", "--session", "writer", "--path", PLAN)
    assert bound["local"] == "completed", bound
    lease = loads(bound["evidence"][0])
    result = cli(
        restarted.local,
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
    remote = Path(git(topology.planning, "remote", "get-url", "origin"))
    log = git(remote, "show", f"{PLANNING}:{EVENTS}")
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
        restarted.local,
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
    assert git(remote, "show", f"{PLANNING}:{EVENTS}") == log
