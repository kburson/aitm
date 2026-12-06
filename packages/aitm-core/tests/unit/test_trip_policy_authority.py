"""Pin trip policy decisions to the correct attempt, history, and custody."""

from dataclasses import replace
from datetime import datetime
from types import SimpleNamespace

import pytest

from aitm_core.models.events import EventActor
from aitm_core.models.lifecycle import Relationships
from aitm_core.models.operations import (
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    PreflightOutcome,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.relationships import EventContext
from aitm_core.rules import trips
from aitm_core.store.backend import OperationContext, Snapshot
from tests.unit.test_c31 import STAMP, make_graph

_PIN = Snapshot("fixture", "a" * 40, "b" * 40)
_AT = datetime.fromisoformat(STAMP)
_OWNER = OperationOwner(actor=EventActor(kind="tool", harness="fixture"))
_STORY = 16
_CHILD = 17
_PATH = story_event_path(_STORY)


def _request(
    *,
    category=OperationCategory.NORMAL,
    kind="fixture.operation",
    owner=_OWNER,
    reads=(),
    payload=b"fixture",
):
    return Operation(
        operation_id="test-trip",
        owner=owner,
        policy_digest="a" * 64,
        category=category,
        intent=FinalizationIntent(
            kind=kind, version=1, related_preconditions=reads, payload=payload
        ),
        change=RelatedWriteSet(read_set=reads),
    )


def _edit_attempt(scope, **changes):
    found = scope.domains["attempts"]
    current = trips.current_attempt(scope)
    updated = current.model_copy(update=changes)
    attempts = found.model_copy(update={"attempts": {current.started.attempt: updated}})
    return replace(scope, domains={**scope.domains, "attempts": attempts})


@pytest.mark.parametrize("case", ["guards", "invalid exact marker"])
def test_stop_packet_rejects_extra_effects_or_invalid_marker(case):
    request = _request(
        kind="core.attempt.trip", category=OperationCategory.STOP_RECONCILIATION
    )
    if case == "guards":
        request = request.model_copy(update={"guards": ("unrelated guard",)})
    assert not trips.qualified_stop(request)


@pytest.mark.parametrize(
    ("case", "status", "reason"),
    [
        ("stop exempt", PreflightOutcome.PASSED, None),
        ("scoped no attempt", PreflightOutcome.PASSED, None),
        ("typed under limit", PreflightOutcome.PASSED, None),
        (
            "paused by child",
            PreflightOutcome.BLOCKED,
            "Expansion resolution is pending",
        ),
        ("binding fallback", PreflightOutcome.PASSED, "activity-unknown"),
        (
            "ambiguous active scope",
            PreflightOutcome.UNAVAILABLE,
            "attempt-preflight-unavailable",
        ),
        ("expansion retry", PreflightOutcome.PASSED, None),
    ],
)
def test_trip_preflight_distinguishes_known_empty_activity_and_missing_authority(
    case, status, reason, monkeypatch
):
    _, graph = make_graph()
    scope = graph.states[_STORY]
    readers = (ReadExpectation(path=_PATH, digest=None),)
    request = _request(reads=readers)
    observations = ()
    if case == "stop exempt":
        request = request.model_copy(
            update={"category": OperationCategory.STOP_RECONCILIATION}
        )
    elif case == "scoped no attempt":
        graph.states[_STORY] = replace(
            scope, domains={"lifecycle": scope.domains["lifecycle"]}
        )
    elif case == "paused by child":
        clock = trips.current_attempt(scope).clocks[-1]
        graph.states[_STORY] = _edit_attempt(
            scope, clocks=(clock.model_copy(update={"to_mode": "expansion-paused"}),)
        )
    elif case in {"binding fallback", "ambiguous active scope"}:
        owner = OperationOwner(
            actor=_OWNER.actor, binding="fixture-binding", generation=1
        )
        request = _request(owner=owner if case == "binding fallback" else _OWNER)
        observations = None
    elif case == "expansion retry":
        proposed = trips.ExpansionAuthority(
            origin=_STORY,
            attempt="fixture-attempt",
            generation=1,
            reservation="held",
            kind="story",
            draft_handle="draft",
            reason="reconcile held",
            issuer_route="local",
        )
        request = _request(kind="expand", payload=proposed.model_dump_json().encode())
        monkeypatch.setattr(
            trips,
            "facts",
            lambda state, name: (
                (SimpleNamespace(attempt="fixture-attempt", reservation="held"),)
                if state is scope and name == "core.expansion.reserved"
                else ()
            ),
        )
    context = OperationContext(request, _PIN, (trips.current_attempt(scope),))
    if case == "binding fallback":
        assert trips._scope(context, graph) == (_STORY, _CHILD)
    finding = trips.preflight_attempt(context, graph, observations, _AT, "enforce")
    assert finding.preflight.outcome == status
    assert finding.cause is None
    if reason is not None:
        assert reason in finding.preflight.reason


@pytest.mark.parametrize(
    "case",
    [
        "no attempt domain",
        "no reciprocal link",
        "open child",
        "terminal child",
        "continue",
        "no child with action",
        "no explicit action",
        "workflow drift",
    ],
)
def test_expansion_stop_disposition_preserves_exact_reciprocal_links_and_workflow(
    case, monkeypatch
):
    profile, graph = make_graph()
    if case == "no attempt domain":
        scope = graph.states[_STORY]
        graph.states[_STORY] = replace(
            scope, domains={"lifecycle": scope.domains["lifecycle"]}
        )
        monkeypatch.setattr(
            trips,
            "facts",
            lambda _, name: (
                (SimpleNamespace(attempt="active", child=_CHILD),)
                if name == "core.expansion.recorded"
                else ()
            ),
        )
        assert trips.expansion_child(graph.states[_STORY], "active") == _CHILD
        return
    left, right = graph.stories[_STORY], graph.stories[_CHILD]
    child = None if case == "no child with action" else _CHILD
    right_state = right.workflow_state
    if case == "terminal child":
        right_state = right_state.model_copy(update={"terminal": True})
    elif case == "workflow drift":
        right_state = right_state.model_copy(update={"revision": "9" * 64})
    graph.stories[_STORY] = left.model_copy(
        update={"relationships": Relationships(blocked_by=(_CHILD, 18))}
    )
    graph.stories[_CHILD] = right.model_copy(
        update={
            "relationships": Relationships()
            if case == "no reciprocal link"
            else Relationships(blocking=(_STORY, 18)),
            "graduation": right.graduation.model_copy(
                update={"initial_state": right_state}
            ),
        }
    )
    action = (
        None
        if case == "no explicit action"
        else "continue"
        if case == "continue"
        else "fold"
    )
    additions = {}
    expected = {
        "no reciprocal link": "not reciprocal",
        "no child with action": "no expansion child",
        "no explicit action": "explicit disposition",
        "workflow drift": "configured workflow revision",
    }
    if case in expected:
        with pytest.raises(ValueError, match=expected[case]):
            trips.expansion_disposition(
                graph, profile, _STORY, child, "enforce", action, "resolved", additions
            )
    else:
        trips.expansion_disposition(
            graph, profile, _STORY, child, "enforce", action, "resolved", additions
        )
        if case == "continue":
            assert not additions
        else:
            assert additions[_STORY][0][1].after.blocked_by == (18,)
            assert additions[_CHILD][0][1].after.blocking == (18,)
            assert [item[0] for item in additions[_CHILD]] == ["core.link.changed"] + (
                ["core.state.changed"] if case == "open child" else []
            )


@pytest.mark.parametrize(
    "case",
    ["ambiguous envelope", "missing authoritative commit", "earliest exact commit"],
)
def test_admission_commit_requires_exact_earliest_authoritative_event(
    case, monkeypatch
):
    marker = b"admitted marker"
    execution = SimpleNamespace(
        execution_id="execution", request_id="request", attempt="attempt", generation=1
    )
    observed = SimpleNamespace(
        type="core.execution.recorded",
        id="admitted-event",
        raw_record=marker + b"\n",
        data={"phase": "admitted", **vars(execution)},
    )
    monkeypatch.setattr(trips, "validate_envelope", lambda _: observed)
    graph = SimpleNamespace(
        logs={
            _PATH: marker + b"\n"
            if case != "ambiguous envelope"
            else marker + b"\n" + marker + b"\n"
        }
    )
    candidates = ("later", "earliest", "first")

    def search(revision, path, event):
        assert (revision, path, event) == (_PIN.revision, _PATH, observed.id)
        return candidates

    def read(tree, paths):
        assert paths == (_PATH,)
        return dict.fromkeys(
            paths,
            marker + b"\n"
            if tree in {"earliest", "later"} and case == "earliest exact commit"
            else b"other\n",
        )

    repo = SimpleNamespace(
        search_first_parent_history=search,
        read_tree=lambda commit: SimpleNamespace(tree=commit),
        read_blobs=read,
    )
    if case == "earliest exact commit":
        assert (
            trips.admission_commit(repo, _PIN, graph, _STORY, execution) == "earliest"
        )
    else:
        with pytest.raises(
            ValueError,
            match="unique retained envelope|authoritative commit is unavailable",
        ):
            trips.admission_commit(repo, _PIN, graph, _STORY, execution)


@pytest.mark.parametrize(
    "case",
    [
        "missing clock",
        "already stopped clock",
        "missing admission proof",
        "qualified resolver",
    ],
)
def test_stop_rows_close_the_clock_and_refuse_unproven_cancellation(case):
    event = EventContext("stop", _OWNER, STAMP, "a" * 64)
    last = SimpleNamespace(
        phase="admitted", admission_commit=None, model_copy=lambda *, update: update
    )
    active = SimpleNamespace(
        started=SimpleNamespace(attempt="fixture-attempt"),
        generation=1,
        used_millis=0,
        clock_mode=None
        if case == "missing clock"
        else "terminal-closed"
        if case == "already stopped clock"
        else "active",
        executions={}
        if case in {"missing clock", "already stopped clock"}
        else {"action": (last,)},
    )
    if case in {"missing clock", "missing admission proof"}:
        with pytest.raises(
            ValueError,
            match="lacks its retained clock|requires the witnessed admission commit",
        ):
            trips._stop_rows(event, _STORY, active, "time limit", "trip")
    else:
        result = trips._stop_rows(
            event, _STORY, active, "time limit", "trip", lambda *_: "2" * 40
        )
        expected = ["core.attempt.closed"]
        if case == "qualified resolver":
            expected += ["core.attempt.clock.changed", "core.execution.recorded"]
            assert result[-1][1]["admission_commit"] == "2" * 40
        assert [row[0] for row in result] == expected


@pytest.mark.parametrize(
    "case",
    [
        "missing finding",
        "closed origin",
        "duplicate trip",
        "advisory",
        "child already stopped",
        "no admission witness",
        "witnessed admission",
    ],
)
def test_trip_recording_stops_only_affected_current_attempts(case, monkeypatch):
    from aitm_core.events import validate_envelope
    from aitm_core.models.attempts import ExecutionRecorded, SourceSnapshot
    from aitm_core.models.operations import AuthorityOrigin, PreflightResult

    profile, graph = make_graph()
    scope = graph.states[_STORY]
    proof = "c" * 40
    finding = trips.TripResult(
        PreflightResult(
            outcome=PreflightOutcome.BLOCKED, origin=AuthorityOrigin.FIXTURE
        ),
        origin=None if case == "missing finding" else _STORY,
        cause="second-expansion",
        child=_CHILD if case == "child already stopped" else None,
        proof=("planning:exact",),
    )
    repository = None
    if case == "closed origin":
        graph.states[_STORY] = _edit_attempt(scope, closed=True)
    elif case == "duplicate trip":
        monkeypatch.setattr(
            trips,
            "facts",
            lambda *args: (
                SimpleNamespace(attempt="fixture-attempt", cause="second-expansion"),
            ),
        )
    elif case == "child already stopped":
        graph.states[_CHILD] = _edit_attempt(graph.states[_CHILD], closed=True)
        life = graph.stories[_STORY]
        state = life.workflow_state.model_copy(
            update={"state_id": profile.recovery.trip}
        )
        graph.stories[_STORY] = life.model_copy(
            update={
                "graduation": life.graduation.model_copy(
                    update={"initial_state": state}
                )
            }
        )
    elif case in {"no admission witness", "witnessed admission"}:
        active = trips.current_attempt(scope)
        execution = ExecutionRecorded(
            attempt=active.started.attempt,
            generation=active.generation,
            source=SourceSnapshot(commit="e" * 40, tree="f" * 40),
            executor="selected",
            expected_prior_version="a" * 40,
            execution_id="execution",
            request_id="request",
            phase="admitted",
            action_key="action",
            authority_store="fixture",
            authority_ref="refs/heads/planning",
            candidate=None,
        )
        graph.states[_STORY] = _edit_attempt(
            scope, executions={execution.execution_id: (execution,)}
        )
        if case == "witnessed admission":
            repository = object()
            monkeypatch.setattr(trips, "admission_commit", lambda *_: proof)
    context = OperationContext(_request(), _PIN, ())
    mode = "advisory" if case == "advisory" else "enforce"
    if case in {"missing finding", "no admission witness"}:
        with pytest.raises(
            ValueError, match="confirmed origin and cause|witnessed admission commit"
        ):
            trips.record_trip(
                context, finding, graph, profile, mode, _AT, repository=repository
            )
    else:
        result = trips.record_trip(
            context, finding, graph, profile, mode, _AT, repository=repository
        )
        if case in {"closed origin", "duplicate trip"}:
            assert result is None
        else:
            assert (
                len(result.change.events) == 1
                and result.change.events[0].story == _STORY
            )
            rows = [validate_envelope(raw) for raw in result.change.events[0].records]
            assert rows[0].type == "core.trip.recorded"
            if case == "advisory":
                assert len(rows) == 1
            if case == "child already stopped":
                assert "core.state.changed" not in [row.type for row in rows]
            if case == "witnessed admission":
                cancelled = next(
                    row for row in rows if row.type == "core.execution.recorded"
                )
                assert cancelled.data["phase"] == "cancel-requested"
                assert cancelled.data["admission_commit"] == proof


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("attempt still running", "no recorded stopped trip"),
        ("no current trip", "does not belong to the current stopped attempt"),
        ("trip already decided", "already has a decision"),
        ("wrong analysis path", "rationale and an analysis"),
        ("analysis absent", "analysis is absent"),
        ("unlinked issue needs scope decision", "explicit scope decision"),
        ("unlinked issue preserved", None),
    ],
)
def test_trip_decision_requires_own_stopped_generation_pinned_analysis_and_explicit_scope(
    case, reason, monkeypatch
):
    profile, graph = make_graph()
    scope = graph.states[_STORY]
    attempt = trips.current_attempt(scope)
    graph.states[_STORY] = _edit_attempt(scope, closed=case != "attempt still running")
    path = (
        "some-other-plan.md"
        if case == "wrong analysis path"
        else ".aitm/stories/000/16/plan/analysis.md"
    )
    repo = SimpleNamespace(
        read_blobs=lambda _, paths: dict.fromkeys(
            paths, None if case == "analysis absent" else b"analysis"
        )
    )
    marker = SimpleNamespace(
        attempt="superseded" if case == "no current trip" else attempt.started.attempt
    )

    def facts(_, kind):
        if (
            kind == "core.trip.recorded"
            or kind == "core.trip.decided"
            and case == "trip already decided"
        ):
            return (marker,)
        return ()

    monkeypatch.setattr(trips, "facts", facts)
    monkeypatch.setattr(
        trips, "stopped_custody_inputs", lambda *_: ({"issuer.json": b"retained"}, True)
    )
    expansion = "continue" if case == "unlinked issue preserved" else None
    args = (
        repo,
        _PIN,
        graph,
        profile,
        "enforce",
        _OWNER,
        "a" * 64,
        _STORY,
        "refactor",
        path,
        "recover intent",
        expansion,
    )
    if reason is not None:
        with pytest.raises(ValueError, match=reason):
            trips.decide_trip(*args, at=_AT)
    else:
        operation = trips.decide_trip(*args, at=_AT)
        assert operation.intent.kind == "core.trip.decide"
        assert "issuer.json" in {read.path for read in operation.change.read_set}
        assert len(operation.change.events[0].records) == 1


@pytest.fixture
def stopped_provider(monkeypatch):
    from aitm_core.models.attempts import SourceSnapshot
    from aitm_core.models.binding import EntityRef
    from aitm_core.models.config import BacklogIssuer
    from aitm_core.models.evidence import ExpansionCustody, ExpansionReserved
    from aitm_core.models.identity import DraftSource
    from aitm_core.providers.backlog import (
        IdentityReservation,
        IdentityResult,
        IssueRef,
    )
    from aitm_core.providers.identity import (
        DispatchClaim,
        IssuedRecord,
        IssueOwner,
        ReservationRecord,
        _owner_path,
    )

    _, graph = make_graph()
    scope = graph.states[_STORY]
    attempt = trips.current_attempt(scope)
    source = DraftSource(
        entity=EntityRef(
            identity="held-draft", document=".aitm/drafts/2026-12/held-draft/draft.md"
        ),
        snapshot=SourceSnapshot(commit="c" * 40, tree="d" * 40),
        draft_tree="b" * 40,
        document_digest="d" * 64,
    )
    issuer = BacklogIssuer(
        backlog="local", backlog_repository="fixture", numbering_namespace="issues"
    )
    intent = trips.GraduationIntent(
        operation_id="held", source=source, shared=False, issuer=issuer
    )
    semantic = source.semantic_key
    reservation = IdentityReservation(intent=intent, key=semantic)
    coordinates = {
        "attempt": attempt.started.attempt,
        "generation": attempt.generation,
        "reservation": "held",
    }
    hold = ExpansionReserved(
        **coordinates, intent=intent.model_dump_json(), holder=attempt.binding
    )
    issue = IssueRef(issuer=issuer, number=19)
    custody = ExpansionCustody(
        **coordinates,
        semantic_key=semantic,
        disposition="issued",
        authority="provider-claim",
        verified_at=_PIN.revision,
        claim="provider-token",
        issue=issue.number,
        proof_refs=(f"issued-ownership:{_PIN.revision}",),
    )
    root = trips.reservation_root(semantic)
    paths = SimpleNamespace(
        reservation=f"{root}/reservation.json",
        introduced=f"{root}/claim-1.json",
        advanced=f"{root}/claim-2.json",
        issuer=f"{root}/issue.json",
        paired=f"{root}/graduated.json",
        owner=_owner_path(issue),
    )
    issued = IssuedRecord(
        claim=custody.claim,
        result=IdentityResult(reservation=reservation, issue=issue, status="issued"),
    )
    marker = DispatchClaim(key=semantic, generation=1, token=custody.claim)
    contents = {
        paths.reservation: ReservationRecord(reservation=reservation)
        .model_dump_json()
        .encode(),
        paths.introduced: marker.model_dump_json().encode(),
        paths.issuer: issued.model_dump_json().encode(),
        paths.owner: IssueOwner(issue=issue, key=semantic).model_dump_json().encode(),
    }
    rows = {
        "core.expansion.reserved": (hold,),
        "core.expansion.custody-recorded": (custody,),
    }
    monkeypatch.setattr(trips, "facts", lambda _, kind: rows.get(kind, ()))
    repo = SimpleNamespace(
        read_blobs=lambda _, names: {path: contents.get(path) for path in names},
        scoped_tree_path_names=lambda *_: (paths.introduced,),
    )
    return scope, attempt, repo, paths, contents, rows, marker, issued


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("resolved hold", None),
        ("issuer receipt qualified", None),
        ("no proof", "Reconcile the still-pending identity"),
        ("repository unavailable", "Reconcile the still-pending identity"),
        ("semantic key changed", "contradicts the exact held reservation"),
        ("already finalized", "already finalized child"),
        ("missing reservation", "lacks its provider reservation"),
        ("changed reservation", "no longer matches stopped custody"),
        ("claim missing", "provider claim changed"),
        ("new generation", "claimed a new generation"),
        ("no-send contradicted", "contradicts the no-send custody proof"),
        ("issuer absent", "lacks current issuer proof"),
        ("issuer changed", "retained issue no longer matches"),
        ("issuer ownership missing", "lacks its exact ownership record"),
    ],
)
def test_stopped_provider_custody_pins_exact_reservation_generation_and_issuer(
    stopped_provider, case, reason
):
    scope, attempt, repo, paths, contents, rows, marker, issued = stopped_provider
    (custody,) = rows["core.expansion.custody-recorded"]
    if case == "resolved hold":
        rows["core.expansion.reservation-resolved"] = (custody,)
    elif case == "no proof":
        rows["core.expansion.custody-recorded"] = ()
    elif case == "repository unavailable":
        repo = None
    elif case == "semantic key changed":
        rows["core.expansion.custody-recorded"] = (
            custody.model_copy(update={"semantic_key": "1" * 64}),
        )
    elif case == "already finalized":
        contents[paths.paired] = b"linked"
    elif case == "missing reservation":
        contents.pop(paths.reservation)
    elif case == "changed reservation":
        reservation = issued.result.reservation.model_copy(update={"key": "2" * 64})
        contents[paths.reservation] = (
            trips.ReservationRecord(reservation=reservation).model_dump_json().encode()
        )
    elif case == "claim missing":
        contents.pop(paths.introduced)
    elif case == "new generation":
        contents[paths.advanced] = (
            marker.model_copy(update={"generation": 2}).model_dump_json().encode()
        )
    elif case == "no-send contradicted":
        rows["core.expansion.custody-recorded"] = (
            trips.ExpansionCustody(
                attempt=custody.attempt,
                generation=custody.generation,
                reservation=custody.reservation,
                semantic_key=custody.semantic_key,
                disposition="no-child",
                authority="local-allocation",
                verified_at=custody.verified_at,
                proof_refs=(f"local-allocation-fenced:{custody.verified_at}",),
            ),
        )
    elif case == "issuer absent":
        contents.pop(paths.issuer)
    elif case == "issuer changed":
        contents[paths.issuer] = (
            issued.model_copy(update={"claim": "other"}).model_dump_json().encode()
        )
    elif case == "issuer ownership missing":
        contents.pop(paths.owner)
    if reason is not None:
        with pytest.raises(ValueError, match=reason):
            trips.stopped_custody_inputs(repo, _PIN, scope, attempt)
    else:
        reads, unlinked = trips.stopped_custody_inputs(repo, _PIN, scope, attempt)
        if case == "resolved hold":
            assert reads == {} and not unlinked
        else:
            assert unlinked and reads == contents | {
                paths.paired: None,
                paths.advanced: None,
            }
