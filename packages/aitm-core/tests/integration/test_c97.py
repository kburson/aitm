"""Verify scoped preparation publication at the external Git boundary."""

from hashlib import sha256
from json import dumps, loads

from aitm_core.machine.preparation import (
    PreparationAction,
    PreparationIntent,
    PreparationPin,
    PreparationReceipt,
    PreparationRequest,
    PreparationScope,
    prepare_transition,
)
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.models.lifecycle import WorkflowObservation
from aitm_core.models.operations import (
    AuthorityOrigin,
    ReadExpectation,
    WriteAuthorization,
)
from aitm_core.services import ServicePorts, backend, mutate, preflight_policy
from aitm_core.store.publication import Publisher
from tests.integration.test_c08 import git
from tests.integration.test_c08 import topology as topology
from tests.support.c07 import PLANNING
from tests.unit.test_c15 import EVENTS, OWNER, graduated


def test_published_intent_is_visible_to_second_clone_while_source_remains_plan(
    topology,
    monkeypatch,
):
    installation = topology.policy.installation
    repo = installation.repository
    record = loads(graduated())
    flow = record["data"]["initial_state"]
    flow.update(state_id="plan", label="Plan")
    history = dumps(record).encode() + b"\n"
    topology.advance_planning(EVENTS, history)
    preflight = preflight_policy(installation)
    assert preflight.outcome == LocalOutcome.COMPLETED, preflight
    store = backend(repo, installation.store)
    seen = []

    intent = PreparationIntent(
        scope=PreparationScope(
            store=store.snapshot().store,
            story=16,
            owner=OWNER,
            policy=preflight.policy.source.digest,
            workflow=WorkflowObservation.model_validate(flow),
            destination="dev",
            operation="core.attempt.begin-or-resume",
            source=None,
            target=None,
            branch=None,
            attempt=None,
            plan_generation=1,
            mode="enforce",
        ),
        actions=(PreparationAction(identifier="core.dev.prepare-binding", version=1),),
        reads=(ReadExpectation(path=EVENTS, digest=sha256(history).hexdigest()),),
    )
    operation = intent.operation()
    ports = ServicePorts(
        write_authorization=lambda owner, change: WriteAuthorization(
            allowed=owner == OWNER and change == operation.change,
            origin=AuthorityOrigin.REGISTERED,
        )
    )

    def publish(candidate, expected):
        return mutate(installation, candidate, expected, ports=ports)

    def repin():
        current = preflight_policy(installation)
        assert current.outcome == LocalOutcome.COMPLETED, current
        return PreparationPin(
            store.read_tree(current.views.planning.observed_commit), intent
        )

    def effect(published):
        git(topology.planning, "fetch", "-q", "origin")
        shared = f"refs/remotes/origin/{PLANNING.removeprefix('refs/heads/')}"
        assert (
            git(topology.planning, "show", f"{shared}:{published.path}")
            == published.content.decode()
        )
        assert (
            git(topology.planning, "show", f"{shared}:{EVENTS}")
            == history.decode().strip()
        )
        seen.append(published.identity)
        return PreparationReceipt(published.digest, ("observed-shared-publication",))

    pending = repin()

    def fail_before_remote_write(*args):
        raise OSError("injected remote failure before push")

    with monkeypatch.context() as patch:
        patch.setattr(Publisher, "_push", fail_before_remote_write)
        failure = prepare_transition(
            PreparationRequest(pending, store, publish, repin, effect)
        )
    assert failure.outcome == LocalOutcome.UNAVAILABLE
    assert failure.publication == PublicationOutcome.PENDING
    assert failure.failure.command.operation_id == operation.operation_id
    assert not seen and store.snapshot() != pending.snapshot
    assert git(topology.planning, "rev-parse", "HEAD") == pending.snapshot.revision

    request = PreparationRequest(repin(), store, publish, repin, effect)
    result = prepare_transition(request)
    assert result.outcome == LocalOutcome.COMPLETED, result.reason
    assert result.publication == PublicationOutcome.VERIFIED
    assert seen == [intent.identity]
    assert store.read(result.snapshot, (EVENTS,))[EVENTS] == history
