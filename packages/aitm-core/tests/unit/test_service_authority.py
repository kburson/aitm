"""Qualify service preflight, activity and publication with isolated registered ports."""

from dataclasses import replace
from types import SimpleNamespace

import pytest

from aitm_core import services
from aitm_core.models.common import (
    CommandResult,
    LocalOutcome,
    PublicationOutcome,
    RefObservation,
)
from aitm_core.models.events import EventActor
from aitm_core.models.operations import (
    AuthorityOrigin,
    EventAppend,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    PreflightOutcome,
    PreflightResult,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.store import fetch, publication
from aitm_core.store.backend import OperationResult
from tests.unit.test_c08_preflight import CONTENT, PIN
from tests.unit.test_c08_preflight import prepared as prepared


def operation(kind="test.operation", *, category=OperationCategory.NORMAL, records=()):
    paths = (ReadExpectation(path=story_event_path(16), digest="e" * 64),)
    return Operation(
        operation_id="fixture-op",
        policy_digest=CONTENT,
        category=category,
        owner=OperationOwner(actor=EventActor(kind="tool", harness="test")),
        change=RelatedWriteSet(
            read_set=paths,
            events=(EventAppend(story=16, records=records),) if records else (),
        ),
        intent=FinalizationIntent(
            kind=kind,
            version=1,
            related_preconditions=paths,
            payload=b"reviewed payload",
        ),
    )


@pytest.mark.parametrize(
    "case",
    ["not callable", "untyped decision", "typed decision", "default repair verifier"],
)
def test_refresh_requires_typed_registered_observation_and_preserves_default_verifier(
    case, monkeypatch
):
    from aitm_core.store import repair

    anchor = SimpleNamespace(repository=object())
    ref = RefObservation(ref="refs/heads/trunk", observed_commit="f" * 40)
    refreshed = fetch.RefreshedViews(
        local=ref,
        planning=ref,
        shared=None,
        code_freshness=fetch.Freshness.FRESH,
    )
    invalid_decision = object()

    def refresh(request):
        assert (
            request.installation is anchor
            and request.trusted_checkpoint == "trusted-tip"
        )
        return invalid_decision if case == "untyped decision" else refreshed

    def verifier(repo):
        assert repo is anchor.repository

        def verify(store, diagnosed, candidate):
            assert (store, diagnosed, candidate) == ("store", "diagnosis", PIN)
            return "repair-admitted"

        return verify

    if case == "default repair verifier":

        def refresh_selected(request):
            assert (
                request.forward_repair_verifier("store", "diagnosis", PIN)
                == "repair-admitted"
            )
            return refresh(request)

        monkeypatch.setattr(repair, "repair_verifier", verifier)
        monkeypatch.setattr(fetch, "refresh_refs", refresh_selected)
        assert services.refresh(anchor, trusted_checkpoint="trusted-tip") is refreshed
    elif case == "typed decision":
        assert (
            services.refresh(
                anchor,
                ports=services.ServicePorts(policy_refresh=refresh),
                trusted_checkpoint="trusted-tip",
            )
            is refreshed
        )
    else:
        selected = invalid_decision if case == "not callable" else refresh
        with pytest.raises(services.UnavailablePort, match="policy_refresh"):
            services.refresh(
                anchor,
                ports=services.ServicePorts(policy_refresh=selected),
                trusted_checkpoint="trusted-tip",
            )


@pytest.mark.parametrize(
    ("kind", "case", "result", "reason"),
    [
        (
            "core.attempt.trip",
            "changed stop profile",
            LocalOutcome.CONFLICT,
            "recovery workflow changed",
        ),
        ("unregistered.stop", "ordinary stop category", LocalOutcome.COMPLETED, None),
        (
            "state.transition",
            "changed mode",
            LocalOutcome.CONFLICT,
            "workflow or guard mode changed",
        ),
    ],
)
def test_service_mutation_respects_current_workflow_and_enforcement_mode(
    prepared, kind, case, result, reason, monkeypatch
):
    from aitm_core.models import events, lifecycle

    prepared.policy.workflow = SimpleNamespace(digest="current-workflow")
    prepared.policy.config = SimpleNamespace(
        enforcement=SimpleNamespace(mode="enforce")
    )
    state = SimpleNamespace(
        to_state=SimpleNamespace(
            revision="old-workflow"
            if case == "changed stop profile"
            else "current-workflow"
        ),
        mode="advisory" if case == "changed mode" else "enforce",
    )
    category = (
        OperationCategory.NORMAL
        if kind == "state.transition"
        else OperationCategory.STOP_RECONCILIATION
    )
    records = (
        (b"state transition",)
        if category == OperationCategory.STOP_RECONCILIATION
        else ()
    )
    request = operation(kind, category=category, records=records)

    def read(raw):
        assert raw == b"state transition" and case == "changed stop profile"
        return SimpleNamespace(
            type="core.state.changed", data={"transition": "fixture"}
        )

    monkeypatch.setattr(events, "validate_envelope", read)
    monkeypatch.setattr(
        lifecycle, "StateChange", SimpleNamespace(model_validate_json=lambda _: state)
    )
    observed = services.prepare_mutation(prepared.anchor, request, PIN)
    assert observed.outcome == result and observed.expected == PIN
    if reason is not None:
        assert reason in observed.reason


@pytest.mark.parametrize(
    "case",
    [
        "untyped fence",
        "blocked fence",
        "unavailable fence",
        "untyped usage",
        "retained usage",
    ],
)
def test_installed_attempt_observations_honor_fences_and_registered_activity(
    case, monkeypatch
):
    from aitm_core import activity, relationships
    from aitm_core.machine import delivery_fence
    from aitm_core.rules import trips

    snapshot = object()
    attempt = SimpleNamespace(
        started=SimpleNamespace(attempt="attempt"), activity_generations=((1, "lease"),)
    )
    context = SimpleNamespace(
        snapshot=snapshot, attempts=(attempt,), operation=object()
    )
    monkeypatch.setattr(
        delivery_fence,
        "admit_after_delivery_observation",
        lambda *_: PreflightResult(outcome=PreflightOutcome.NOT_APPLICABLE),
    )
    repository = object()
    graph = SimpleNamespace(states={16: object()})
    monkeypatch.setattr(
        relationships,
        "read_graph",
        lambda repo, observed: (
            graph if repo is repository and observed is snapshot else None
        ),
    )
    registered = PreflightResult(
        outcome=PreflightOutcome.BLOCKED
        if case == "blocked fence"
        else PreflightOutcome.UNAVAILABLE,
        reason="delivery not verified",
    )
    ports = services.ServicePorts(
        post_delivery_fence=(
            lambda _: object() if case == "untyped fence" else registered
        )
        if case.endswith("fence")
        else None,
        activity_observations=(lambda _: (object(),))
        if case == "untyped usage"
        else None,
    )
    retained = SimpleNamespace(qualified=True)
    provenance = SimpleNamespace(generation=1, binding="lease")
    selected = SimpleNamespace(attempt="attempt", provenance=provenance)
    monkeypatch.setattr(
        trips, "facts", lambda *_: (selected,) if case == "retained usage" else ()
    )
    monkeypatch.setattr(
        activity,
        "retained_activity",
        lambda fact: retained if fact == selected else None,
    )

    def qualify(observed, selected_graph, observations, at, mode):
        assert case == "retained usage" and mode == "enforce"
        assert (
            observed is context
            and selected_graph is graph
            and observations == (retained,)
        )
        return registered

    monkeypatch.setattr(trips, "preflight_attempt", qualify)
    if case in {"untyped fence", "untyped usage"}:
        with pytest.raises(
            ValueError, match="unqualified decision|untyped observations"
        ):
            services.installed_attempt_observation(
                repository, context, object(), "enforce", ports, object()
            )
    else:
        finding, observed = services.installed_attempt_observation(
            repository, context, object(), "enforce", ports, object()
        )
        assert observed is graph
        assert (
            finding if case == "retained usage" else finding.preflight
        ) == registered


@pytest.mark.parametrize(
    "case",
    [
        "planning moved",
        "trip pending",
        "trip conflicted",
        "trip without stop",
        "trip absent",
    ],
)
def test_bound_attempt_preflight_keeps_unverified_stop_results_blocked(
    prepared, case, monkeypatch
):
    from aitm_core.machine import profile

    prepared.policy.config = SimpleNamespace(
        enforcement=SimpleNamespace(mode="enforce")
    )
    preflight = PreflightResult(
        outcome=PreflightOutcome.PASSED, origin=AuthorityOrigin.FIXTURE
    )
    if case == "planning moved":
        prepared.views.planning.observed_commit = None
    request = operation()
    context = SimpleNamespace(snapshot=PIN, operation=request)
    ports = services.ServicePorts(attempt_installation=prepared.anchor)
    monkeypatch.setattr(profile, "load_profile", lambda _: object())
    monkeypatch.setattr(
        services,
        "installed_attempt_observation",
        lambda *_: (
            SimpleNamespace(
                cause=None if case == "trip absent" else "time-limit",
                preflight=preflight,
            ),
            object(),
        ),
    )

    def stop(installation, incoming, snapshot, policy, received):
        assert (installation, incoming, snapshot, received) == (
            prepared.anchor,
            request,
            PIN,
            ports,
        )
        assert case not in {"planning moved", "trip absent"}
        if case == "trip without stop":
            return None
        return SimpleNamespace(
            command=CommandResult(
                operation_id="stop",
                local=LocalOutcome.COMPLETED
                if case == "trip pending"
                else LocalOutcome.CONFLICT,
                publication=PublicationOutcome.PENDING
                if case == "trip pending"
                else PublicationOutcome.VERIFIED,
            )
        )

    monkeypatch.setattr(services, "_stop_before_dispatch", stop)
    result = services.bound_attempt_check(context, ports)
    if case == "planning moved":
        assert result.outcome == PreflightOutcome.UNAVAILABLE
    elif case == "trip pending":
        assert (
            result.outcome == PreflightOutcome.BLOCKED
            and result.reason == "The trip outcome is not verified."
        )
    else:
        assert result == preflight


@pytest.mark.parametrize(
    "case", ["request retention failed", "publication not applicable"]
)
def test_command_service_preserves_preflight_publication_and_refuses_unretained_requests(
    prepared, case, monkeypatch
):
    prepared.anchor.store = prepared.anchor.store.model_copy(
        update={"planning_remote": "origin"}
    )
    policy = replace(
        services.preflight_policy(prepared.anchor),
        publication=PublicationOutcome.PENDING,
    )
    request = operation()
    retained = []

    def retain(selected):
        assert selected == request
        if case == "request retention failed":
            raise OSError("blob storage unavailable")
        retained.append(selected.operation_id)

    def publish(identity):
        assert retained == [identity]
        return publication.PublicationResult(
            identity, publication.PublicationStatus.NOT_APPLICABLE
        )

    record = SimpleNamespace(retain_request=retain, publish=publish)
    monkeypatch.setattr(publication, "Publisher", lambda *_: record)

    def transact(chosen, pin):
        assert case == "publication not applicable" and retained == [
            request.operation_id
        ]
        assert (chosen, pin) == (request, PIN)
        return OperationResult(
            CommandResult(
                operation_id=request.operation_id, local=LocalOutcome.COMPLETED
            ),
            PIN,
        )

    runtime = services.CommandService(
        prepared.anchor, SimpleNamespace(transact=transact)
    )
    result = runtime.execute(request, PIN, policy)
    assert result.command.publication == PublicationOutcome.PENDING
    if case == "request retention failed":
        assert result.command.local == LocalOutcome.UNAVAILABLE
        assert "blob storage unavailable" in result.reason
    else:
        assert result.command.local == LocalOutcome.COMPLETED


@pytest.mark.parametrize(
    ("case", "outcome", "message"),
    [
        ("no trip", None, None),
        ("trip unavailable", None, None),
        ("unpublished stop", LocalOutcome.UNAVAILABLE, "local stop pending"),
        ("recorded advisory", LocalOutcome.CONFLICT, "Advisory trip recorded"),
        ("recorded enforced", LocalOutcome.REFUSED, "allowance exceeded"),
    ],
)
def test_pre_dispatch_trip_records_only_current_stop_authority(
    prepared, case, outcome, message, monkeypatch
):
    from aitm_core.machine import profile
    from aitm_core.rules import trips
    from aitm_core.store import backend

    request = operation()
    stop = operation(
        "core.attempt.trip", category=OperationCategory.STOP_RECONCILIATION
    ).model_copy(update={"operation_id": "stop"})
    story = story_event_path(16)

    def read(tree, paths):
        assert tree == PIN.tree and paths == (story,)
        return {story: b"attempt stream"}

    prepared.anchor.repository = SimpleNamespace(read_blobs=read)
    prepared.policy.config = SimpleNamespace(
        enforcement=SimpleNamespace(mode="enforce")
    )
    checked = services.preflight_policy(prepared.anchor)
    attempt = object()
    selected_profile = object()
    graph = object()
    preflight = PreflightResult(
        outcome=PreflightOutcome.PASSED
        if case == "recorded advisory"
        else PreflightOutcome.BLOCKED,
        origin=AuthorityOrigin.FIXTURE,
        reason="allowance exceeded",
    )
    finding = SimpleNamespace(
        cause=None if case == "no trip" else "time-limit", preflight=preflight
    )
    monkeypatch.setattr(
        backend,
        "_read_attempts",
        lambda blobs: (attempt,) if blobs == {story: b"attempt stream"} else (),
    )
    monkeypatch.setattr(profile, "load_profile", lambda _: selected_profile)
    monkeypatch.setattr(
        services, "installed_attempt_observation", lambda *_: (finding, graph)
    )

    def propose(
        context, observed, chosen_graph, candidate_profile, mode, at, *, repository
    ):
        assert context.attempts == (attempt,) and context.snapshot == PIN
        assert (observed, chosen_graph, candidate_profile, mode, repository) == (
            finding,
            graph,
            selected_profile,
            "enforce",
            prepared.anchor.repository,
        )
        return None if case == "trip unavailable" else stop

    def mutate(installation, chosen, expected, *, ports):
        assert (installation, chosen, expected) == (prepared.anchor, stop, PIN)
        assert ports.write_authorization(stop.owner, stop.change).allowed
        assert not ports.write_authorization(stop.owner, object()).allowed
        pending = case == "unpublished stop"
        return OperationResult(
            CommandResult(
                operation_id=stop.operation_id,
                local=LocalOutcome.UNAVAILABLE if pending else LocalOutcome.COMPLETED,
                publication=PublicationOutcome.PENDING
                if pending
                else PublicationOutcome.VERIFIED,
                evidence=("local stop pending",) if pending else (),
            ),
            PIN,
        )

    monkeypatch.setattr(trips, "record_trip", propose)
    monkeypatch.setattr(services, "mutate", mutate)
    observed = services._stop_before_dispatch(
        prepared.anchor, request, PIN, checked, services.ServicePorts()
    )
    if outcome is None:
        assert observed is None
    else:
        assert observed.command.local == outcome
        assert message in observed.command.evidence[0]
