"""C16/C27 first implementation custody keeps the original clock."""

from contextlib import nullcontext
from dataclasses import replace
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace

import pytest

from aitm_core.activity import ActivityObservation
from aitm_core.attempts import attach_attempt_evidence
from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import (
    AttemptReconciled,
    AttemptRecord,
    AttemptStarted,
    ClockChanged,
    SourceSnapshot,
)
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import StoreAnchor
from aitm_core.models.events import EventActor, EventEnvelope
from aitm_core.models.evidence import ImplementationSession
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
from aitm_core.reducers.evidence import (
    implementation_participants,
)
from aitm_core.relationships import StoryGraph
from aitm_core.reviews.topology import Participant
from aitm_core.rules import provisional_implementation as implementation
from aitm_core.rules.timing import activity_in_attempt
from aitm_core.rules.trips import current_attempt, preflight_attempt
from aitm_core.store import workspace as workspace_module
from aitm_core.store.backend import OperationContext, Snapshot
from tests.unit.test_c55 import SOURCE, TIME, clock, fact
from tests.unit.test_c608_binding import started


def test_adoption_changes_holder_generation_without_restarting_the_clock():
    start = AttemptStarted(
        attempt="live",
        generation=1,
        plan_generation=None,
        source=None,
        binding=None,
        allowance_millis=14_400_000,
        provisional=True,
    )
    active = ClockChanged(
        attempt="live",
        generation=1,
        cause_event_id="start",
        observed_at=datetime(2026, 12, 9, 10, tzinfo=UTC),
        used_millis=0,
        **{"from": None, "to": "active"},
    )
    original = AttemptRecord(
        started=start,
        generation=1,
        binding=None,
        allowance_millis=start.allowance_millis,
        clocks=(active,),
    )
    attached = attach_attempt_evidence(
        original,
        attempt="live",
        generation=1,
        plan_generation=2,
        source=SourceSnapshot(commit="a" * 40, tree="b" * 40),
        binding="holder",
        adoption={
            "reservation_event": "reserved:holder:1",
            "reservation_operation": "reserved",
            "generation": 3,
            "observed_at": datetime(2026, 12, 9, 11, tzinfo=UTC),
        },
    )
    assert attached.generation == 3 and attached.reconciliation.generation == 1
    assert attached.started == original.started and attached.clocks == original.clocks
    assert (attached.allowance_millis, attached.used_millis) == (14_400_000, 0)
    assert attached.initial_implementation_event == "reserved:holder:1"
    assert attached.activity_generations == ((1, None), (3, "holder"))


POLICY = "a" * 64
PLAN_PATH = ".aitm/stories/000/7/plan/current.md"
ACTOR = EventActor(kind="tool", harness="aitm-cli", session="first")
CLOSED = "2026-11-27T08:01:00Z"


def _retained(*batches):
    raw = b""
    for index, batch in enumerate(batches, 1):
        for name, data in batch:
            sequence = len(raw.splitlines()) + 1
            row = EventEnvelope(
                v=1,
                id=f"e{sequence}",
                ts=TIME,
                type=name,
                story=7,
                actor=ACTOR,
                operation_id=f"op{index}",
                sequence=sequence,
                prior_log_digest=sha256(raw).hexdigest(),
                data=data,
                policy_digest=POLICY,
            )
            raw += row.model_dump_json(exclude_none=True).encode() + b"\n"
    return raw, fold(raw.splitlines(keepends=True), core_reducers())


@pytest.fixture
def first_holder():
    graduation = (
        "core.story.graduated",
        {
            "kind": "story",
            "source_kind": "draft",
            "source_id": "draft",
            "source_digest": POLICY,
            "issue": "repo#7",
            "initial_state": {
                "workflow_id": "project",
                "revision": POLICY,
                "state_id": "dev",
                "label": "Develop",
            },
        },
    )
    plan = (
        "core.doc.accepted",
        {
            "role": "plan",
            "path": PLAN_PATH,
            "canonical_version": "aitm.authored-content/v1",
            "canonical_digest": "b" * 64,
            "raw_digest": "c" * 64,
            "review_refs": ["proof"],
            "levels": ["sar"],
            "policy_digest": POLICY,
            "source_planning_sha": "d" * 40,
            "plan_generation": 1,
        },
    )
    open_attempt = fact(
        "core.attempt.started",
        provisional=True,
        binding=None,
        source=None,
        plan_generation=None,
        allowance_millis=60000,
    )
    holder = started("first", 3)
    holder[1]["allowed_paths"] = [PLAN_PATH]
    holder[1]["implementation"]["provisional"] = {
        "start_event": "e3",
        "attempt_generation": 1,
        "prior_binding": "binding-1",
        "prior_generation": 2,
        "git_directory": "/fixture/.git",
        "authority_ref": "refs/heads/planning",
        "plan_event": "e2",
        "plan_path": PLAN_PATH,
        "plan_generation": 1,
        "plan_raw_digest": "c" * 64,
        "plan_digest": "b" * 64,
        "policy": POLICY,
    }
    attached = fact(
        "core.attempt.reconciled",
        1,
        source=SOURCE,
        binding="binding-1",
        plan_generation=1,
        adoption={
            "reservation_event": "e5",
            "reservation_operation": "op4",
            "generation": 3,
            "observed_at": TIME,
        },
    )
    return (
        ((graduation,), (plan,), (open_attempt, clock("e3", None, "active"))),
        holder,
        attached,
    )


def test_fold_pending_starts_no_participation_then_adopts_and_rebounds(first_holder):
    prefix, holder, attached = first_holder
    pending = _retained(*prefix, (holder,))[1]
    old = current_attempt(pending)
    assert old.binding is None and old.generation == 1
    assert implementation_participants(pending, old, 3, authority_store="store") is None
    state = _retained(*prefix, (holder,), (attached,))[1]
    new = current_attempt(state)
    assert new.clocks == old.clocks and new.allowance_millis == old.allowance_millis
    expected = (Participant("declared", "first", "agent"),)
    assert (
        implementation_participants(state, new, 3, authority_store="store") == expected
    )
    assert implementation_participants(state, new, 3, authority_store="foreign") is None
    successor = started("second", 4)
    retired = fact(
        "core.session.ended",
        3,
        session="first",
        binding="binding-1",
        reason="implementation-recovery",
    )
    rebound = fact(
        "core.attempt.implementation-rebound",
        4,
        prior_generation=3,
        prior_binding="binding-1",
        binding="binding-1",
        source=SOURCE,
        branch="refs/heads/work",
        recovery_id="op6",
        observed_at=TIME,
    )
    after = _retained(*prefix, (holder,), (attached,), (retired, successor, rebound))[1]
    active = current_attempt(after)
    assert active.clocks == old.clocks
    assert active.activity_generations == (
        (1, None),
        (3, "binding-1"),
        (4, "binding-1"),
    )
    assert implementation_participants(after, active, 4, authority_store="store") == (
        *expected,
        Participant("declared", "second", "agent"),
    )


@pytest.mark.parametrize(
    "case",
    [
        "duplicate",
        "source",
        "foreign event",
        "early clock",
        "wrong plan",
        "no participant",
        "ended",
        "same batch",
    ],
)
def test_folding_rejects_rehashed_mismatched_reservation_or_adoption(
    first_holder, case
):
    prefix, holder, attached = first_holder
    if case == "duplicate":
        batches = ((holder,), (holder,), (attached,))
    elif case == "source":
        attached[1]["source"] = {**SOURCE, "tree": "c" * 40}
        batches = ((holder,), (attached,))
    elif case == "foreign event":
        attached[1]["adoption"]["reservation_event"] = "e4"
        batches = ((holder,), (attached,))
    elif case == "early clock":
        attached[1]["adoption"]["observed_at"] = "2026-11-27T07:59:00Z"
        batches = ((holder,), (attached,))
    elif case == "wrong plan":
        holder[1]["implementation"]["provisional"]["plan_raw_digest"] = POLICY
        batches = ((holder,), (attached,))
    elif case == "no participant":
        holder[1]["implementation"]["participant"] = None
        batches = ((holder,), (attached,))
    elif case == "ended":
        retired = fact(
            "core.session.ended",
            3,
            session="first",
            binding="binding-1",
            reason="occupied",
        )
        batches = ((holder,), (retired,), (attached,))
    else:
        batches = ((holder, attached),)
    with pytest.raises(ValueError):
        _retained(*prefix, *batches)


@pytest.mark.parametrize("known", [None, ()])
def test_pending_holder_blocks_unrelated_work_regardless_of_activity(
    first_holder, known
):
    prefix, holder, attached = first_holder
    raw, state = _retained(*prefix, (holder,))
    journal = story_event_path(7)
    read = ReadExpectation(path=journal, digest=sha256(raw).hexdigest())
    graph = StoryGraph({7: state.domains["lifecycle"]}, {7: state}, {journal: raw})
    operation = Operation(
        operation_id="unrelated",
        owner=OperationOwner(actor=ACTOR, binding="binding-1", generation=3),
        policy_digest=POLICY,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind="attempt.reconcile",
            version=1,
            payload=b"{}",
            related_preconditions=(read,),
        ),
        change=RelatedWriteSet(read_set=(read,)),
    )
    operation = OperationContext(
        operation,
        Snapshot("refs/heads/planning", "d" * 40, "e" * 40),
        (current_attempt(state),),
    )
    assert (
        preflight_attempt(
            operation, graph, known, datetime.fromisoformat(TIME), "advisory"
        ).preflight.reason
        == "provisional-implementation-pending"
    )
    prior_owner = operation.operation.owner.model_copy(update={"generation": 2})
    prior = replace(
        operation,
        operation=operation.operation.model_copy(update={"owner": prior_owner}),
    )
    result = preflight_attempt(
        prior, graph, known, datetime.fromisoformat(TIME), "advisory"
    )
    assert result.preflight.outcome == (
        PreflightOutcome.UNAVAILABLE if known is None else PreflightOutcome.PASSED
    )


@pytest.mark.parametrize(
    ("generation", "binding", "start", "finish", "recorded", "accepted"),
    [
        (1, None, TIME, TIME, TIME, True),
        (1, None, TIME, CLOSED, CLOSED, False),
        (1, None, TIME, TIME, CLOSED, False),
        (3, "binding-1", "2026-11-27T07:59:00Z", TIME, TIME, False),
        (3, "binding-1", TIME, CLOSED, CLOSED, True),
    ],
)
def test_activity_stays_with_the_observed_owner_across_adoption(
    first_holder, generation, binding, start, finish, recorded, accepted
):
    prefix, holder, attached = first_holder
    state = _retained(*prefix, (holder,), (attached,))[1]
    observation = ActivityObservation(
        source_id="scope",
        actor="first",
        actor_kind="agent",
        session="first",
        attempt="a1",
        generation=generation,
        binding=binding,
        observed_at=datetime.fromisoformat(start),
        ended_at=datetime.fromisoformat(finish),
        recorded_at=datetime.fromisoformat(recorded),
        evidence=("fixture",),
    )
    assert activity_in_attempt(current_attempt(state), observation) is accepted


def test_new_optional_members_preserve_legacy_wire_bytes():
    detail = ImplementationSession(
        authority_store="store", source=SourceSnapshot(**SOURCE)
    )
    assert (
        detail.model_dump_json()
        == '{"authority_store":"store","source":{"commit":"'
        + SOURCE["commit"]
        + '","tree":"'
        + SOURCE["tree"]
        + '"},"participant":null}'
    )
    earlier = AttemptReconciled(
        attempt="a1",
        generation=1,
        plan_generation=2,
        source=detail.source,
        binding="binding",
    )
    assert (
        earlier.model_dump_json()
        == '{"attempt":"a1","generation":1,"plan_generation":2,"source":{"commit":"'
        + SOURCE["commit"]
        + '","tree":"'
        + SOURCE["tree"]
        + '"},"binding":"binding"}'
    )


def test_ineligible_first_holder_is_refused_before_export_or_stage(monkeypatch):
    anchor = StoreAnchor(
        store_uuid="store",
        root_commit="f" * 40,
        code_default_ref="refs/heads/trunk",
        planning_ref="refs/heads/planning",
        planning_remote=None,
    )
    scope = StoryRef(story=7)
    source = SourceSnapshot(**SOURCE)
    lease = Binding(
        identity="binding-1",
        generation=2,
        anchor=anchor,
        scope=scope,
        purpose="planning",
        session="first",
        worktree="/fixture",
        git_directory="/fixture/.git",
        planning=source,
        paths=(),
    )
    repo = SimpleNamespace(
        tip=lambda: object(),
        worktree_coordinates=lambda: (lease.worktree, lease.git_directory),
    )
    install = SimpleNamespace(store=anchor, repository=repo)
    monkeypatch.setattr(
        workspace_module, "state_directory", lambda _: Path("/fixture/state")
    )
    monkeypatch.setattr(workspace_module.Workspace, "lock", lambda _: nullcontext())
    monkeypatch.setattr(workspace_module.Workspace, "lookup", lambda *_: lease)
    monkeypatch.setattr(
        workspace_module.Workspace, "verify_binding_worktree", lambda *_: None
    )
    monkeypatch.setattr(
        workspace_module.Workspace, "_retry_implementation", lambda *_: None
    )
    checked = SimpleNamespace(outcome="completed")
    monkeypatch.setattr(workspace_module, "preflight_policy", lambda _: checked)
    monkeypatch.setattr(implementation, "is_adoption_request", lambda *_: True)
    port = SimpleNamespace(
        provision_recovery_export=lambda *_, **__: pytest.fail(
            "exports before qualification"
        ),
        stage_claim=lambda *_, **__: pytest.fail("stages before qualification"),
    )
    owner = workspace_module.Workspace(install, filesystem=port)
    request = workspace_module.BindRequest(
        install,
        scope,
        "implementation",
        "first",
        attempt="a1",
        source=source,
        branch="refs/heads/new",
        branch_mode="create",
    )
    with pytest.raises(workspace_module.BindingConflict, match="existing work ref"):
        owner.recover_binding(request, lease.identity, lease.generation)


@pytest.mark.parametrize(
    "change",
    [None, "substituted receipt", "extra write", "wrong parent", "unregistered"],
)
def test_origin_authenticates_exact_registered_append_with_retained_line_terminator(
    first_holder, change
):
    from aitm_core.events import validate_envelope
    from aitm_core.models.common import CommandResult, LocalOutcome
    from aitm_core.models.operations import (
        AuthorityOrigin,
        PreflightResult,
        WriteAuthorization,
    )
    from aitm_core.store.git_backend import _Record, _record_path

    prefix, holder, _ = first_holder
    before = _retained(*prefix)[0]
    after = _retained(*prefix, (holder,))[0]
    row = validate_envelope(after.splitlines(keepends=True)[-1])
    journal = story_event_path(7)
    path = _record_path(row.operation_id)
    parent, origin, snap = (
        Snapshot("refs/heads/planning", "a" * 40, "b" * 40),
        Snapshot("refs/heads/planning", "c" * 40, "d" * 40),
        Snapshot("refs/heads/planning", "e" * 40, "f" * 40),
    )
    record = _Record(
        base=parent.revision,
        request_digest=POLICY,
        reason=None,
        guards=(),
        command=CommandResult(
            operation_id=row.operation_id, local=LocalOutcome.COMPLETED
        ),
        preflight=PreflightResult(
            outcome=PreflightOutcome.PASSED, origin=AuthorityOrigin.REGISTERED
        ),
        authorization=WriteAuthorization(
            allowed=True,
            origin=(
                AuthorityOrigin.FIXTURE
                if change == "unregistered"
                else AuthorityOrigin.REGISTERED
            ),
        ),
    )
    retained = record.model_dump_json().encode()
    blobs = {
        parent.tree: {journal: before, path: None},
        origin.tree: {journal: after, path: retained},
        snap.tree: {
            journal: after,
            path: retained + (b" " if change == "substituted receipt" else b""),
        },
    }
    changed = f"{journal}\0{path}\0".encode()
    repo = SimpleNamespace(
        read_blobs=lambda tree, paths: {name: blobs[tree][name] for name in paths},
        has_regular_blob=lambda tree, name: blobs[tree][name] is not None,
        record_origin=lambda *_: origin,
        parent=lambda _: snap.revision if change == "wrong parent" else parent.revision,
        read_tree=lambda _: parent,
        read_changed_path_records=lambda *_: (
            changed + (b"foreign\0" if change == "extra write" else b"")
        ),
    )
    if change is None:
        assert implementation._origin(repo, snap, row)[:3] == (parent, before, record)
    else:
        with pytest.raises(
            workspace_module.BindingConflict, match="registered original append"
        ):
            implementation._origin(repo, snap, row)


@pytest.mark.parametrize(
    "case", ["positive", "symbolic", "moved", "unrelated", "occupied", "default"]
)
def test_existing_branch_qualification_holds_unproved_history_without_ref_effects(
    monkeypatch, case
):
    from aitm_core.store.git_backend import ValidationRejected

    source = SourceSnapshot(**SOURCE)
    default, branch = "refs/heads/trunk", "refs/heads/work"
    anchor = SimpleNamespace(root_commit="root", code_default_ref=default)
    authority = "admitted-head"
    repo = SimpleNamespace(
        ref="refs/heads/planning",
        validate_ref_name=lambda _: None,
        is_commit=lambda _: True,
        commit_tree_oid=lambda _: source.tree,
    )
    owner = SimpleNamespace(
        repo=repo,
        installation=SimpleNamespace(store=anchor),
        _coordinates=lambda: ("/fixture", "/fixture/.git"),
    )

    def ref_read(_repo, name):
        assert name == branch
        if case == "symbolic":
            raise ValidationRejected("native row is symbolic at matching OID")
        return "different" if case == "moved" else source.commit

    monkeypatch.setattr(implementation, "read_enumerated_direct_ref", ref_read)
    monkeypatch.setattr(
        implementation,
        "_worktrees",
        lambda *_: ("/foreign",) if case == "occupied" else (),
    )
    monkeypatch.setattr(
        implementation,
        "_is_ancestor",
        lambda _, left, right: (
            (left, right) == (source.commit, authority) and case != "unrelated"
        ),
    )
    life = SimpleNamespace(delivery_target=None)
    if case == "positive":
        implementation._branch(owner, life, branch, source, authority)
    else:
        with pytest.raises(ValueError):
            implementation._branch(
                owner, life, default if case == "default" else branch, source, authority
            )
