"""Terminal custody and host effect progress survive a cold planning reader."""

from dataclasses import replace

from aitm_core.managed.incarnations import ManagedAuthority
from aitm_core.managed.retirement_fence import RetirementAuthority
from aitm_core.store.objects import Repository
from tests.integration.test_c08 import CODE_REMOTE, PLANNING_REMOTE, git
from tests.integration.test_c08 import topology as topology
from tests.support.c07 import PLANNING
from tests.unit.test_c81 import CUSTODY, KEY
from tests.unit.test_c84 import TERMINAL, owned_branch
from tests.unit.test_c85 import (
    Host,
    Worktrees,
    abandoned,
    settle_branch_and_draft,
)
from tests.unit.test_c85 import (
    retirement_api as retirement_api,
)


def test_terminal_cleanup_restarts_lost_effects_from_the_published_intent(
    topology, retirement_api
):
    api = retirement_api
    host, worktrees = Host(api), Worktrees(api)
    intent = abandoned(api)

    installation = topology.policy.installation

    def service(actor=installation):
        managed = ManagedAuthority(actor, lambda *_: True)
        authority = RetirementAuthority(
            managed,
            authorize=lambda *_: True,
            observe_branch=lambda parent, receipt: (
                None if host.absent else owned_branch(parent, receipt)
            ),
        )
        return api.RetirementService(
            authority, host, worktrees, verify_terminal=lambda *_: True
        )

    first = service()
    settle_branch_and_draft(first.authority.managed)
    first.authority.managed.rebind(KEY, CUSTODY, TERMINAL)

    host.lost.add(api.ClosePullRequest)
    assert first.run(intent).status == "pending"
    assert not host.absent
    assert host.pull_request.state == "closed"
    cursor = first.authority.managed.read(KEY).retirement.cleanup
    assert cursor.intent == intent.digest
    assert [effect.kind for effect in cursor.effects] == ["close-pr"]
    assert cursor.effects[0].evidence is None

    host.lost.add(api.DeleteSourceRef)
    git(topology.code, "remote", "rename", "origin", CODE_REMOTE)
    planning_remote = git(topology.local, "remote", "get-url", PLANNING_REMOTE)
    git(topology.code, "remote", "add", PLANNING_REMOTE, planning_remote)
    git(topology.code, "fetch", "-q", PLANNING_REMOTE, f"{PLANNING}:{PLANNING}")
    cold_installation = replace(
        installation, repository=Repository(topology.code, PLANNING)
    )
    second = service(cold_installation)
    assert second.run(intent).status == "pending"
    assert host.absent
    assert not worktrees.effects
    assert [
        effect.kind
        for effect in second.authority.managed.read(KEY).retirement.cleanup.effects
    ] == ["close-pr", "delete-source"]

    worktrees.lose_response = True
    third = service()
    assert third.run(intent).status == "pending"
    cold = service(cold_installation)
    completed = cold.run(intent)
    assert completed.status == "verified"
    assert cold.run(intent) == completed
    assert len(host.effects) == 2
    assert len(worktrees.effects) == 1
    assert worktrees.effects[0].owned == intent.worktree
    assert host.effects[0].pull_request == intent.pull_request
    assert host.effects[1].parent == intent.parent
    assert host.effects[1].control.deletion == "expected-oid"

    conflict = intent.model_copy(update={"terminal_event": "another-terminal-fact"})
    assert cold.run(conflict).status == "held"
    assert cold.authority.managed.read(KEY).retirement.cleanup.intent == intent.digest
