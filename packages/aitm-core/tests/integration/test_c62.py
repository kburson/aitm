"""Exercise installed epic scope admission and Review gating on shared Git."""

from json import loads
from pathlib import Path

from aitm_core.events import core_reducers, fold
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _record_installation
from aitm_core.store.objects import Repository
from tests.integration.test_c08 import PLANNING, PLANNING_REMOTE, git
from tests.integration.test_c08 import topology as topology
from tests.integration.test_c09 import cloned
from tests.integration.test_c16 import cli
from tests.integration.test_c29 import PLAN, append, installed_epic
from tests.unit.test_c15 import EVENTS
from tests.unit.test_c72 import ENTRIES


def abandon(raw):
    initial = loads(raw)["data"]["initial_state"]
    return append(
        raw,
        "core.state.changed",
        {
            "from": initial,
            "to": initial | {"state_id": "closed", "label": "Close", "terminal": True},
            "edge": {
                "id": "core.story.abandon",
                "workflow_id": initial["workflow_id"],
                "revision": initial["revision"],
                "source": initial["state_id"],
                "target": "closed",
                "kind": "terminal",
            },
            "mode": "enforce",
            "reason": "Obsolete variant",
            "disposition": "abandoned",
        },
    )


def test_review_requires_the_accepted_resolution_on_the_installed_route(
    topology, tmp_path
):
    local, options, child_path, child_raw = installed_epic(
        topology,
        entries=ENTRIES,
        prepare_child=lambda key, raw: abandon(raw) if key == "second" else raw,
        aggregation={
            "scope_resolutions": {
                "first": {
                    "story": 17,
                    "disposition": "abandoned",
                    "reason": "The accepted plan retires the obsolete required variant.",
                    "resolved_dependents": ["second"],
                },
                "second": {
                    "story": 18,
                    "disposition": "abandoned",
                    "reason": "The same accepted plan retires the dependent variant.",
                },
            }
        },
    )
    remote = Path(git(local, "remote", "get-url", PLANNING_REMOTE))

    pickup = cli(local, "promote", *options)
    assert (pickup["local"], pickup["publication"]) == ("completed", "verified")
    refused = cli(local, "promote", *options)
    assert refused["local"] == "refused", refused

    abandoned = abandon(child_raw)
    git(topology.planning, "pull", "-q", "--ff-only", "origin", PLANNING)
    topology.advance_planning(child_path, abandoned)
    second = cloned(topology, tmp_path)
    installed = second.policy.installation
    policy = preflight_policy(installed).policy
    assert policy is not None
    _record_installation(installed, policy.revision)
    new_binding = cli(
        second.local, "bind", "16", "--session", "epic-restart", "--path", PLAN
    )
    assert new_binding["local"] == "completed", new_binding
    lease = loads(new_binding["evidence"][0])
    reviewed = cli(
        second.local,
        "promote",
        "16",
        "--binding",
        lease["identity"],
        "--generation",
        str(lease["generation"]),
        "--session",
        "epic-restart",
    )
    repo = Repository(second.local, PLANNING)
    assert (reviewed["local"], reviewed["publication"]) == ("completed", "verified"), (
        reviewed
    )
    end = repo.tip()
    events = repo.read_blobs(end.tree, (EVENTS,))[EVENTS]
    state = fold(events.splitlines(keepends=True), core_reducers())
    assert state.domains["lifecycle"].workflow_state.state_id == "review"
    assert "attempts" not in state.domains
    assert git(remote, "rev-parse", PLANNING) == end.revision
