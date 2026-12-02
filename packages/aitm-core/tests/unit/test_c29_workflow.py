"""Installed production kind selection and terminal disposition on a seeded planning transport."""

from json import loads

from aitm_core.cli.lifecycle import handle
from aitm_core.events import core_reducers, fold
from aitm_core.machine.guards import GuardDecision
from aitm_core.services import ServicePorts, preflight_policy
from tests.integration.test_c29 import PLAN, epic_fixture
from tests.support.lifecycle_workflows import lifecycle_workspace as lifecycle_workspace
from tests.support.lifecycle_workflows import seed_planning
from tests.support.workspace_publication import (
    workspace_publication as workspace_publication,
)
from tests.unit.test_c15 import EVENTS


def test_installed_epic_uses_accepted_scope_and_explicit_nondelivery(
    lifecycle_worktree, monkeypatch
):
    fixture = lifecycle_worktree({})
    repository, cli = fixture.repo, fixture.cli
    local = repository.root
    selected = preflight_policy(fixture.installation)
    assert selected.policy is not None, selected.reason
    files, child_path, child_raw = epic_fixture(selected.policy.source.digest)
    seed_planning(repository, files)
    observed = preflight_policy(fixture.installation)
    assert (
        observed.policy is not None
        and observed.policy.revision == selected.policy.revision
    )
    bound = cli(local, "bind", "16", "--session", "epic-owner", "--path", PLAN)
    assert bound["local"] == "completed", bound["evidence"]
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
    pickup = cli(local, "promote", *options)
    assert pickup["local"] == "completed" and pickup["publication"] == "verified", (
        pickup
    )

    def replay():
        current = repository.read_blobs(repository.tip().tree, (EVENTS,))[EVENTS]
        return fold(current.splitlines(keepends=True), core_reducers())

    active = replay()
    assert active.domains["lifecycle"].workflow_state.state_id == "dev"
    assert "attempts" not in active.domains
    monkeypatch.chdir(local)
    missing_port = handle(
        ("promote",), options, ports=ServicePorts(aggregate_evidence=None)
    )
    assert missing_port.local == "refused", missing_port
    assert replay().domains["lifecycle"].workflow_state.state_id == "dev"
    calls = []

    def aggregate(call):
        calls.append(call)
        return GuardDecision("pass", "aggregate-fixture-current")

    review = handle(
        ("promote",), options, ports=ServicePorts(aggregate_evidence=aggregate)
    )
    assert review.local == "completed", review
    assert calls and calls[-1].identifier == "core.dev.review-candidate-current"
    assert replay().domains["lifecycle"].workflow_state.state_id == "review"
    disposed = cli(
        local,
        "duplicate",
        *options,
        "--reason",
        "Duplicate scope",
        "--replacement",
        "17",
    )
    assert disposed["local"] == "completed" and disposed["publication"] == "verified", (
        disposed
    )
    last = replay().domains["lifecycle"].transitions[-1]
    assert last.to_state.terminal and last.to_state.state_id == "closed"
    assert last.disposition == "duplicate" and last.replacement_story == 17
    assert last.reason == "Duplicate scope"
    assert (
        repository.read_blobs(repository.tip().tree, (child_path,))[child_path]
        == child_raw
    )
    assert repository.shared == repository.tip()
