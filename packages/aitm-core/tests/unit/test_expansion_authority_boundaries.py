"""Exercise expansion scope and custody with injected planning and issuer ports."""

from dataclasses import replace
from types import SimpleNamespace as NS
from unittest.mock import Mock

import pytest

from aitm_core.graduation import GraduationConflict
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import EntityRef
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.config import BacklogIssuer, DeliveryTarget
from aitm_core.models.events import EventActor
from aitm_core.models.evidence import ExpansionReserved
from aitm_core.models.identity import DraftSource, FrozenFinalization
from aitm_core.models.operations import (
    AuthorityOrigin,
    FinalizationIntent,
    OperationOwner,
    PreflightOutcome,
    PreflightResult,
    story_event_path,
)
from aitm_core.providers.backlog import GraduationIntent
from aitm_core.providers.identity import IdentityConflict
from aitm_core.relationships import EventContext
from aitm_core.rules import expansion
from aitm_core.rules.trips import current_attempt
from aitm_core.store.backend import OperationResult, Snapshot
from tests.unit.test_c31 import make_graph

ORIGIN = 16
PATH = story_event_path(ORIGIN)
POLICY = "a" * 64
STAMP = "2026-12-06T10:00:00+00:00"
SNAPSHOT = Snapshot("test", "b" * 40, "c" * 40)
OWNER = OperationOwner(
    actor=EventActor(kind="tool", harness="test"), binding="operator", generation=1
)
DRAFT = DraftSource(
    entity=EntityRef(
        identity="draft", document=".aitm/drafts/2026-12/fixture/draft.md"
    ),
    snapshot=SourceSnapshot(commit="b" * 40, tree="c" * 40),
    draft_tree="d" * 40,
    document_digest="e" * 64,
)
ISSUER = BacklogIssuer(
    backlog="local", backlog_repository="example/work", numbering_namespace="test"
)
TARGET = DeliveryTarget(repository="example/work", ref="refs/heads/trunk")


def frozen(attempt, **changes):
    spec = expansion.ExpansionAuthority(
        origin=ORIGIN,
        attempt=attempt.started.attempt,
        generation=attempt.generation,
        reservation="expansion",
        kind="story",
        draft_handle="draft",
        reason="New scope",
        issuer_route="local",
    ).model_copy(update=changes)
    finalization = FinalizationIntent(
        kind=expansion.EXPANSION_FINALIZER,
        version=1,
        related_preconditions=(),
        payload=spec.model_dump_json().encode(),
    )
    return GraduationIntent(
        operation_id="expansion",
        issuer=ISSUER,
        shared=False,
        source=DRAFT,
        delivery_target=TARGET,
        finalization=FrozenFinalization.from_intent(finalization),
    )


@pytest.fixture
def boundary(monkeypatch):
    _, graph = make_graph()
    state = graph.states[ORIGIN]
    active = current_attempt(state)
    service = Mock(owner=OWNER, stamp=STAMP)
    service.installation = NS(
        repository=Mock(),
        issuer=ISSUER,
        code_repository="example/work",
        code_remote_ref=None,
        store=NS(planning_remote=None, code_default_ref="refs/heads/trunk"),
    )
    service.snapshot.return_value = SNAPSHOT
    service.policy.return_value = NS(
        policy=NS(
            source=NS(digest=POLICY), config=NS(limits=NS(expansions_per_attempt=1))
        )
    )

    def result(operation, snapshot, outcome, reason, publication):
        return OperationResult(
            CommandResult(
                operation_id=operation,
                local=outcome,
                publication=publication,
                evidence=(reason,),
            ),
            snapshot,
        )

    service.result.side_effect = result
    readback = Mock(return_value=None)
    monkeypatch.setattr(expansion, "completed_record", readback)
    view = expansion.ExpansionView(SNAPSHOT, graph, state, active, POLICY, 1)
    pinned = Mock(return_value=view)
    monkeypatch.setattr(expansion, "_view", pinned)
    monkeypatch.setattr(expansion, "read_graph", Mock(return_value=graph))
    observations = {}
    monkeypatch.setattr(
        expansion,
        "_facts",
        lambda state, kind: observations.get((state.story_id, kind), ()),
    )
    return NS(
        service=service,
        graph=graph,
        state=state,
        active=active,
        view=view,
        pinned=pinned,
        readback=readback,
        evidence=observations,
        final=frozen(active),
    )


def hold(boundary, intent=None, *, number=ORIGIN, clock="expansion-paused"):
    intent = intent or boundary.final
    spec = expansion._spec(intent.finalization.to_intent())
    fact = ExpansionReserved(
        attempt=spec.attempt,
        generation=spec.generation,
        reservation=spec.reservation,
        intent=intent.model_dump_json(),
        holder=OWNER.binding,
    )
    boundary.evidence[number, "core.expansion.reserved"] = (fact,)
    boundary.pinned.return_value = replace(
        boundary.view,
        attempt=boundary.active.model_copy(
            update={
                "clocks": (
                    boundary.active.clocks[-1].model_copy(update={"to_mode": clock}),
                )
            }
        ),
    )
    return fact


@pytest.mark.parametrize(
    "error, message",
    [
        ("no-attempt", "requires a current"),
        ("closed", "fenced"),
        ("recovery", "fenced"),
        ("wrong-binding", "fenced"),
    ],
)
def test_expansion_attempt_rejects_every_unqualified_custodian(
    boundary, error, message
):
    context = EventContext("test", OWNER, STAMP, POLICY)
    state = boundary.state
    if error == "no-attempt":
        state = replace(state, domains={})
    else:
        field = {
            "closed": "closed",
            "recovery": "recovery_bound",
            "wrong-binding": "binding",
        }[error]
        active = boundary.active.model_copy(
            update={field: True if error != "wrong-binding" else "other"}
        )
        attempts = state.domains["attempts"]
        attempts = attempts.model_copy(
            update={"attempts": {attempts.current_attempt: active}}
        )
        state = replace(state, domains={**state.domains, "attempts": attempts})
    with pytest.raises(GraduationConflict, match=message):
        expansion._attempt(state, context)


def test_reservation_rejects_contradictory_facts_and_invalid_finalizer(boundary):
    fact = hold(boundary)
    boundary.evidence[ORIGIN, "core.expansion.reserved"] = (fact, fact)
    with pytest.raises(GraduationConflict, match="contradictory"):
        expansion._reservation(boundary.state, boundary.active)
    finalization = boundary.final.finalization.to_intent()
    with pytest.raises(GraduationConflict, match="Unsupported"):
        expansion._spec(finalization.model_copy(update={"version": 2}))
    separate = fact.model_copy(update={"reservation": "foreign"})
    boundary.evidence[ORIGIN, "core.expansion.reserved"] = (separate,)
    with pytest.raises(GraduationConflict, match="no longer current"):
        expansion._frozen(
            boundary.state, boundary.active, expansion._spec(finalization)
        )


@pytest.mark.parametrize(
    "issue, message",
    [
        ("unfinished", "exact frozen draft"),
        ("missing", "exact expansion origin"),
        ("no-attempt", "no retained attempt"),
        ("generation", "generation changed"),
        ("unreserved", "outside the exact held intent"),
        ("still-active", "exact closed origin"),
    ],
)
def test_stopped_expansion_claim_requires_an_exact_retained_closed_origin(
    boundary,
    monkeypatch,
    issue,
    message,
):
    repo = boundary.service.installation.repository
    repo.read_blobs.return_value = {
        PATH: None if issue == "missing" else boundary.graph.logs[PATH]
    }
    intent = boundary.final
    state = boundary.state
    if issue == "unfinished":
        intent = intent.model_copy(update={"finalization": None})
    elif issue == "no-attempt":
        state = replace(state, domains={})
    elif issue == "generation":
        intent = frozen(boundary.active, generation=2)
    elif issue == "still-active":
        hold(boundary)
    monkeypatch.setattr(expansion, "fold", lambda *_: state)
    with pytest.raises(IdentityConflict, match=message):
        expansion.stopped_expansion_claim(repo, SNAPSHOT, intent)


@pytest.mark.parametrize(
    "issue, message",
    [
        ("empty", "frozen draft and finalization"),
        ("scope", "does not match the current attempt"),
        ("other-reservation", "different intent"),
    ],
)
def test_new_expansion_refuses_changed_intent_before_commit(boundary, issue, message):
    if issue == "empty":
        intent = boundary.final.model_copy(update={"finalization": None})
    elif issue == "scope":
        intent = frozen(boundary.active, origin=17)
    else:
        intent = frozen(boundary.active, reservation="different")
    with pytest.raises(GraduationConflict, match=message):
        expansion.reserve_expansion(boundary.service, ORIGIN, intent)
    boundary.service.commit.assert_not_called()


@pytest.mark.parametrize(
    "stage, status, expected",
    [
        ("allowance", PreflightOutcome.PASSED, LocalOutcome.REFUSED),
        ("allowance", PreflightOutcome.BLOCKED, LocalOutcome.REFUSED),
        ("allowance", PreflightOutcome.UNAVAILABLE, LocalOutcome.UNAVAILABLE),
        ("other-origin", PreflightOutcome.PASSED, LocalOutcome.CONFLICT),
        ("other-origin", PreflightOutcome.UNAVAILABLE, LocalOutcome.UNAVAILABLE),
    ],
)
def test_expansion_does_not_spend_allowance_when_scope_or_preflight_is_unqualified(
    boundary,
    monkeypatch,
    stage,
    status,
    expected,
):
    if stage == "allowance":
        boundary.pinned.return_value = replace(boundary.view, allowance=0)
    else:
        hold(boundary, number=17)
        boundary.pinned.return_value = boundary.view
    check = Mock(
        return_value=PreflightResult(outcome=status, origin=AuthorityOrigin.FIXTURE)
    )
    monkeypatch.setattr(expansion, "_preflight", check)
    boundary.service.installation.store.planning_remote = "origin"
    result = expansion.reserve_expansion(boundary.service, ORIGIN, boundary.final)
    assert (result.command.local, result.command.publication) == (
        expected,
        PublicationOutcome.PENDING,
    )
    assert not boundary.service.commit.called


@pytest.mark.parametrize(
    "fault, expected",
    [
        ("different-generation", "fenced attempt generation"),
        ("different-receipt", "different reservation"),
        ("running", "no longer paused"),
    ],
)
def test_expansion_retry_refuses_incompatible_history(
    boundary, monkeypatch, fault, expected
):
    intent = (
        frozen(boundary.active, generation=2)
        if fault == "different-generation"
        else boundary.final
    )
    hold(boundary, intent, clock="active" if fault == "running" else "expansion-paused")
    monkeypatch.setattr(expansion, "_check_request", lambda *_: None)
    if fault == "different-receipt":
        boundary.readback.return_value = NS(intent=object())
    with pytest.raises(GraduationConflict, match=expected):
        expansion.expand(boundary.service, ORIGIN, "draft", "story", "New scope")


def test_expansion_retry_replays_the_original_issued_child(boundary, monkeypatch):
    hold(boundary)
    monkeypatch.setattr(expansion, "_check_request", lambda *_: None)
    issue = object()
    boundary.readback.return_value = NS(intent=boundary.final, issue=issue)
    result = expansion.expand(boundary.service, ORIGIN, "draft", "story", "New scope")
    assert result.command.local == LocalOutcome.COMPLETED
    assert result.issue is issue
    boundary.service.prepare_draft.assert_not_called()
    boundary.service.commit.assert_not_called()


def test_expansion_start_refuses_missing_authority_and_requires_registered_finalizer(
    boundary,
):
    with pytest.raises(GraduationConflict, match="draft and a nonempty reason"):
        expansion.expand(boundary.service, ORIGIN, "draft", "story", " ")
    boundary.service.installation.issuer = NS(backlog="external")
    refused = expansion.expand(boundary.service, ORIGIN, "draft", "story", "New scope")
    assert refused.command.local == LocalOutcome.UNAVAILABLE
    assert "identity authority is unavailable" in refused.command.evidence[0]
    boundary.service.prepare_draft.assert_not_called()

    boundary.service.installation.issuer = ISSUER
    life = boundary.graph.stories[ORIGIN]
    boundary.graph.stories[ORIGIN] = life.model_copy(
        update={
            "graduation": life.graduation.model_copy(update={"delivery_target": None}),
        }
    )
    boundary.service.prepare_draft.return_value = boundary.final
    boundary.service.registry.require_finalizer.side_effect = GraduationConflict(
        "Uninstalled"
    )
    result = expansion.expand(boundary.service, ORIGIN, "draft", "story", "New scope")
    assert result.command.evidence == ("Uninstalled",)
    assert boundary.service.prepare_draft.call_args.args[2] == TARGET


@pytest.mark.parametrize("fault", ["missing-child", "foreign-child"])
def test_external_expansion_requires_the_exact_finalized_child(
    boundary, monkeypatch, fault
):
    external = Mock()
    intent = frozen(boundary.active, issuer_route="external")
    hold(boundary, intent)
    monkeypatch.setattr(expansion, "_check_request", lambda *_: None)
    finalized = OperationResult(
        CommandResult(operation_id=intent.operation_id, local=LocalOutcome.COMPLETED),
        SNAPSHOT,
    )
    boundary.service.finalize_external_identity.return_value = finalized
    boundary.readback.side_effect = [
        None,
        None if fault == "missing-child" else NS(intent=object()),
    ]
    with pytest.raises(GraduationConflict, match="no matching child receipt"):
        expansion.expand(
            boundary.service, ORIGIN, "draft", "story", "New scope", external=external
        )
    external.reserve_identity.assert_called_once_with(intent)


@pytest.mark.parametrize(
    "fault, expected",
    [
        ("unknown-child", "outside this expansion reservation"),
        ("missing-link", "dependency is not intact"),
    ],
)
def test_expansion_resolution_recognizes_only_the_retained_terminal_child(
    boundary, fault, expected
):
    hold(boundary)
    if fault == "missing-link":
        boundary.readback.return_value = NS(intent=boundary.final, issue=NS(number=17))
        boundary.graph.stories[17] = NS(
            workflow_state=NS(terminal=True),
            transitions=(NS(disposition="abandoned"),),
            relationships=boundary.graph.stories[17].relationships,
        )
    with pytest.raises(GraduationConflict, match=expected):
        expansion.resolve_expansion(boundary.service, ORIGIN, "expansion", child=17)


def test_expansion_resolution_refuses_stale_origin_or_external_nonissuance(boundary):
    hold(boundary, frozen(boundary.active, origin=17))
    with pytest.raises(GraduationConflict, match="belongs to another attempt"):
        expansion.resolve_expansion(boundary.service, ORIGIN, "expansion")
    hold(boundary)
    boundary.service.installation.repository.read_blobs.side_effect = (
        lambda _tree, paths: dict.fromkeys(paths, b"external reservation")
    )
    result = expansion.resolve_expansion(boundary.service, ORIGIN, "expansion")
    assert result.command.local == LocalOutcome.REFUSED
    assert "terminal non-issuance" in result.command.evidence[0]
    boundary.service.commit.assert_not_called()


@pytest.mark.parametrize(
    "fault, expected",
    [
        ("no-hold", "reservation is unavailable"),
        ("incomplete", "complete frozen intent"),
        ("wrong-origin", "different origin or reservation"),
        ("wrong-holder", "authorized reservation holder"),
        ("finalized", "finalized child"),
        ("foreign-provider", "cannot consume external custody"),
        ("foreign-terminal", "contradicts the expected authority"),
    ],
)
def test_stopped_local_custody_refuses_unqualified_terminal_evidence(
    boundary,
    monkeypatch,
    fault,
    expected,
):
    service = boundary.service
    intent = boundary.final
    if fault == "incomplete":
        intent = intent.model_copy(update={"delivery_target": None})
    elif fault == "wrong-origin":
        intent = frozen(boundary.active, origin=17)
    if fault != "no-hold":
        hold(boundary, intent)
    if fault == "wrong-holder":
        service.owner = OperationOwner(
            actor=OWNER.actor, binding="different", generation=1
        )
    elif fault == "finalized":
        boundary.readback.return_value = object()
    elif fault == "foreign-terminal":
        boundary.evidence[ORIGIN, "core.expansion.custody-recorded"] = (
            NS(
                reservation="expansion",
                disposition="issued",
                authority="provider-claim",
            ),
        )
    monkeypatch.setattr(
        expansion,
        "stopped_expansion_claim",
        lambda *_: (PATH, b"", boundary.state, None),
    )
    repository = service.installation.repository
    repository.read_blobs.side_effect = lambda _tree, paths: dict.fromkeys(paths)
    with pytest.raises(IdentityConflict, match=expected):
        expansion.reconcile_stopped_expansion(
            service,
            ORIGIN,
            "expansion",
            external=Mock() if fault == "foreign-provider" else None,
        )


@pytest.mark.parametrize(
    "fault, expected",
    [
        ("no-authority", "anchored identity authority"),
        ("moved", "stale against authoritative planning"),
        ("history-changed", "history changed"),
        ("issued-disagrees", "contradicts retained terminal custody"),
        ("absence-disagrees", "cannot confirm the retained terminal custody"),
        ("fence-disagrees", "differs from the retained claim proof"),
    ],
)
def test_stopped_external_custody_refuses_conflicting_observations(
    boundary,
    monkeypatch,
    fault,
    expected,
):
    service = boundary.service
    hold(boundary, frozen(boundary.active, issuer_route="external"))
    snapshot = replace(SNAPSHOT, revision="f" * 40) if fault == "moved" else SNAPSHOT
    claim = NS(token="claim")
    observation = NS(
        snapshot=snapshot,
        reads=(),
        claim=claim,
        issue=None,
        absence=None,
    )
    external = Mock(installation=service.installation)
    external.observe_stopped.return_value = observation

    stopped = Mock(return_value=(PATH, b"", boundary.state, None))
    if fault == "history-changed":
        foreign = NS(story_id=17)
        stopped.side_effect = [
            (PATH, b"", boundary.state, None),
            (PATH, b"", foreign, None),
        ]
        boundary.evidence[17, "core.expansion.custody-recorded"] = (object(),)
    if fault in ("issued-disagrees", "absence-disagrees", "fence-disagrees"):
        terminal = NS(
            reservation="expansion",
            disposition="sender-fenced" if fault == "fence-disagrees" else "no-child",
            claim="different",
            fence="different",
        )
        boundary.evidence[ORIGIN, "core.expansion.custody-recorded"] = (terminal,)
        if fault == "issued-disagrees":
            observation.issue = NS(number=17)
        elif fault == "fence-disagrees":
            observation.absence = NS(fence_proof="fence")
    monkeypatch.setattr(expansion, "stopped_expansion_claim", stopped)
    with pytest.raises(IdentityConflict, match=expected):
        expansion.reconcile_stopped_expansion(
            service,
            ORIGIN,
            "expansion",
            external=None if fault == "no-authority" else external,
        )


def test_authoritative_view_and_related_finalizer_refuse_missing_origin(
    boundary, monkeypatch
):
    monkeypatch.undo()
    monkeypatch.setattr(expansion, "read_graph", lambda *_: boundary.graph)
    with pytest.raises(GraduationConflict, match="initialized story or defect"):
        expansion._view(boundary.service, 50)
    finalization = boundary.final.finalization.to_intent()
    candidate = NS(child=17, tails={17: boundary.graph.states[17]})
    with pytest.raises(GraduationConflict, match="origin is unavailable"):
        expansion.build_expansion_related(Mock(), finalization, candidate)
