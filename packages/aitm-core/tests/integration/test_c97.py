"""Verify scoped preparation publication at the external Git boundary."""

from dataclasses import replace
from hashlib import sha256
from json import dumps, loads

import pytest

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
from aitm_core.store.git_backend import _record_path
from aitm_core.store.objects import Repository
from aitm_core.store.publication import Publisher, ReplayConflict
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

    def lost_effect_ack(published):
        effect(published)
        raise OSError("lost effect acknowledgement after verified publication")

    result = prepare_transition(
        PreparationRequest(repin(), store, publish, repin, lost_effect_ack)
    )
    assert result.outcome == LocalOutcome.UNAVAILABLE
    assert result.publication == PublicationOutcome.VERIFIED
    assert seen == [intent.identity]
    observed = result.snapshot
    assert store.read(observed, (EVENTS,))[EVENTS] == history

    shared = f"refs/remotes/origin/{PLANNING.removeprefix('refs/heads/')}"
    operation_record = loads(
        git(
            topology.planning,
            "show",
            f"{shared}:{_record_path(operation.operation_id)}",
        )
    )
    assert operation_record["request_digest"] == operation.request_digest
    assert git(topology.planning, "rev-parse", shared) == observed.revision

    # A cold process on the same authorized writer can recover using the authenticated
    # shared operation alone. Discard the fixture's process-local request ref.
    publisher = Publisher(installation)
    git(
        topology.local,
        "update-ref",
        "-d",
        publisher._request_ref(operation.operation_id),
    )
    cold_repo = Repository(topology.local, PLANNING)
    cold = replace(installation, repository=cold_repo)
    with pytest.raises(ReplayConflict):
        Publisher(cold).request(operation.operation_id)
    cold_store = backend(cold_repo, cold.store)
    restored = PreparationIntent.model_validate_json(
        cold_store.read(cold_store.snapshot(), (intent.path,))[intent.path]
    )
    assert restored.operation() == operation
    assert cold_repo is not repo and cold_store is not store

    def cold_repin():
        latest = preflight_policy(cold)
        assert latest.outcome == LocalOutcome.COMPLETED, latest
        return PreparationPin(
            cold_store.read_tree(latest.views.planning.observed_commit), restored
        )

    def cold_publish(candidate, expected):
        assert candidate == operation
        assert cold_store.read(expected, (intent.path,))[intent.path] == intent.content
        replayed = mutate(cold, candidate, expected, ports=ports)
        assert replayed.command.operation_id == operation.operation_id
        assert replayed.command.publication == PublicationOutcome.VERIFIED
        return replayed

    recovered = prepare_transition(
        PreparationRequest(cold_repin(), cold_store, cold_publish, cold_repin, effect)
    )
    assert recovered.outcome == LocalOutcome.COMPLETED, recovered.reason
    assert recovered.publication == PublicationOutcome.VERIFIED
    assert seen == [intent.identity, intent.identity]
    assert cold_store.snapshot().revision == observed.revision
    assert cold_store.read(recovered.snapshot, (EVENTS,))[EVENTS] == history
