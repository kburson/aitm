"""Exercise installed epic scope admission and Review gating on a real Git store."""

from json import loads

from aitm_core.events import core_reducers, fold
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _record_installation
from aitm_core.setup.journal import state_directory
from aitm_core.store.objects import Repository
from tests.integration.test_c08 import (
    PLANNING,
    WORKFLOW,
    commit_file,
    empty_planning_root,
    git,
    identify,
)
from tests.integration.test_c16 import cli
from tests.integration.test_c28 import PROFILE
from tests.integration.test_c29 import PLAN, append, epic_fixture
from tests.integration.test_c42 import publish_fixture
from tests.support.c07 import installation, settings_at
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


def test_review_requires_the_accepted_resolution_on_the_installed_route(tmp_path):
    git(tmp_path, "init", "-q", "-b", "trunk")
    identify(tmp_path)
    genesis = empty_planning_root(tmp_path)
    git(tmp_path, "update-ref", PLANNING, genesis)
    commit_file(tmp_path, ".aitm.toml", settings_at(genesis).encode())
    commit_file(tmp_path, WORKFLOW, PROFILE)
    repo = Repository(tmp_path, PLANNING)
    anchor = installation(repo, genesis)
    policy = preflight_policy(anchor).policy
    assert policy is not None
    files, child_path, child_raw = epic_fixture(
        policy.source.digest,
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
    publish_fixture(repo, repo.tip(), files, "fixture-accepted-aggregate")
    state_directory(repo).mkdir(parents=True, exist_ok=True)
    _record_installation(anchor, policy.revision)
    bound = cli(tmp_path, "bind", "16", "--session", "epic-owner", "--path", PLAN)
    assert bound["local"] == "completed", bound
    lease = loads(bound["evidence"][0])
    options = (
        "16",
        "--binding",
        lease["identity"],
        "--generation",
        str(lease["generation"]),
        "--session",
        "epic-owner",
    )
    pickup = cli(tmp_path, "promote", *options)
    assert (pickup["local"], pickup["publication"]) == ("completed", "not-applicable")
    refused = cli(tmp_path, "promote", *options)
    assert refused["local"] == "refused", refused
    publish_fixture(
        repo,
        repo.tip(),
        {child_path: abandon(child_raw)},
        "fixture-resolved-required-child",
    )
    reviewed = cli(tmp_path, "promote", *options)
    assert (reviewed["local"], reviewed["publication"]) == (
        "completed",
        "not-applicable",
    ), reviewed
    end = repo.tip()
    events = repo.read_blobs(end.tree, (EVENTS,))[EVENTS]
    state = fold(events.splitlines(keepends=True), core_reducers())
    assert state.domains["lifecycle"].workflow_state.state_id == "review"
    assert "attempts" not in state.domains
