"""The installed C28 route fences, syncs and publishes through real Git."""

from hashlib import sha256
from json import dumps, loads

from aitm_core.cli.lifecycle import handle
from aitm_core.events import core_reducers, fold
from aitm_core.models.operations import (
    AuthorityOrigin,
    PreflightOutcome,
    PreflightResult,
)
from aitm_core.services import ServicePorts
from tests.integration.test_c08 import topology as topology
from tests.integration.test_c28 import PLAN, PROFILE
from tests.support.lifecycle_workflows import lifecycle_workspace as lifecycle_workspace
from tests.support.workspace_publication import (
    workspace_publication as workspace_publication,
)
from tests.unit.test_c15 import EVENTS, graduated


def test_installed_transition_fences_started_attempts_and_keeps_authored_sync_on_refusal(
    lifecycle_worktree, monkeypatch
):
    initial = loads(graduated())
    initial["data"]["initial_state"] = {
        "workflow_id": "project",
        "revision": sha256(PROFILE).hexdigest(),
        "state_id": "plan",
        "label": "Prepare work",
    }
    fixture = lifecycle_worktree(
        {EVENTS: dumps(initial).encode() + b"\n", PLAN: b"Shared plan\n"},
        advisory=True,
    )
    repository, cli = fixture.repo, fixture.cli
    local = repository.root
    bound = cli(local, "bind", "16", "--session", "writer", "--path", PLAN)
    assert bound["local"] == "completed", bound
    lease = loads(bound["evidence"][0])
    options = (
        "16",
        "--binding",
        lease["identity"],
        "--generation",
        str(lease["generation"]),
        "--session",
        "writer",
    )
    workspace_plan = local / PLAN
    workspace_plan.write_bytes(b"First authored edit\n")
    first = cli(local, "promote", *options)
    assert first["local"] == "completed", first
    assert any(
        "Completed transition prerequisite operation" in line
        for line in first["evidence"]
    )
    recorded = repository.read_blobs(repository.tip().tree, (EVENTS, PLAN))
    assert recorded[PLAN] == b"First authored edit\n"
    state = fold(recorded[EVENTS].splitlines(keepends=True), core_reducers())
    assert state.domains["lifecycle"].workflow_state.state_id == "dev"
    attempts = state.domains["attempts"]
    started = attempts.attempts[attempts.current_attempt]
    assert started.started.provisional and len(started.clocks) == 1

    workspace_plan.write_bytes(b"Second authored edit\n")
    before = repository.tip().revision
    unavailable = cli(local, "promote", *options)
    assert unavailable["local"] == "unavailable", unavailable
    assert unavailable["evidence"] == ["attempt-preflight-unavailable"]
    assert repository.tip().revision == before

    calls = []

    def attempt_preflight(context):
        calls.append((context.operation.intent.kind, context.snapshot.revision))
        return PreflightResult(
            outcome=PreflightOutcome.PASSED, origin=AuthorityOrigin.FIXTURE
        )

    monkeypatch.chdir(local)
    illegal = handle(
        ("promote",),
        (*options, "--target", "closed"),
        ports=ServicePorts(attempt_preflight=attempt_preflight),
    )
    assert illegal.local == "refused", illegal
    assert calls == [("state.transition", before), ("workspace-sync", before)]
    after = repository.read_blobs(repository.tip().tree, (EVENTS, PLAN))
    assert after[PLAN] == b"Second authored edit\n"
    assert after[EVENTS] == recorded[EVENTS]
    assert repository.shared == repository.tip()

    repository.advance_shared(PLAN, b"Competing shared edit\n")
    shared = repository.shared
    workspace_plan.write_bytes(b"Unpublished competing local edit\n")
    guard_calls = []
    blocked = handle(
        ("promote",),
        (*options, "--target", "review"),
        ports=ServicePorts(
            attempt_preflight=attempt_preflight,
            story_exit_guards=guard_calls.append,
        ),
    )
    assert blocked.local == "conflict", blocked.evidence
    assert not guard_calls
    assert workspace_plan.read_bytes() == b"Unpublished competing local edit\n"
    assert repository.shared == shared
    assert (
        repository.read_blobs(shared.tree, (PLAN,))[PLAN] == b"Competing shared edit\n"
    )
    assert (
        repository.read_blobs(repository.tip().tree, (EVENTS,))[EVENTS]
        == recorded[EVENTS]
    )
