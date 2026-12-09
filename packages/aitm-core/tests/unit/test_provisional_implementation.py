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


@pytest.fixture
def staged_first_holder(first_holder, monkeypatch):
    from aitm_core.models.attempts import BindingPurpose
    from aitm_core.models.binding import BoundPath
    from aitm_core.models.evidence import SessionStarted
    from aitm_core.store import binding_history as history

    prefix, holder, _ = first_holder
    raw = _retained(*prefix)[0]
    snap = Snapshot("refs/heads/planning", "d" * 40, "e" * 40)
    anchor = StoreAnchor(
        store_uuid="store",
        root_commit="f" * 40,
        code_default_ref="refs/heads/trunk",
        planning_ref=snap.store,
        planning_remote=None,
    )
    prior = Binding(
        identity="binding-1",
        generation=2,
        anchor=anchor,
        scope=StoryRef(story=7),
        purpose=BindingPurpose.PLANNING,
        session="first",
        worktree="/fixture",
        git_directory="/fixture/.git",
        planning=SourceSnapshot(commit=snap.revision, tree=snap.tree),
        paths=(BoundPath(path=PLAN_PATH, digest="c" * 64),),
    )
    candidate = prior.model_copy(
        update={
            "purpose": BindingPurpose.IMPLEMENTATION,
            "generation": 3,
            "source": SourceSnapshot(**SOURCE),
            "attempt": "a1",
            "branch": "refs/heads/work",
        }
    )
    read = ReadExpectation(path=PLAN_PATH, digest="c" * 64)
    journal = ReadExpectation(path=story_event_path(7), digest=sha256(raw).hexdigest())
    pin = SessionStarted.model_validate(
        holder[1], strict=False
    ).implementation.provisional
    repo = SimpleNamespace(
        ref=snap.store,
        tip=lambda: snap,
        read_blobs=lambda _, paths: dict.fromkeys(paths, raw),
    )
    setup = SimpleNamespace(store=anchor, repository=repo)
    checked = SimpleNamespace(
        outcome="completed",
        policy=SimpleNamespace(source=SimpleNamespace(digest=POLICY)),
        views=SimpleNamespace(planning=SimpleNamespace(observed_commit=snap.revision)),
    )
    pending = Path("/fixture/state/implementation-claims/pending.json")
    workspace = SimpleNamespace(
        repo=repo,
        installation=setup,
        state=Path("/fixture/state"),
        _lookup=lambda _: prior,
        _claim_path=lambda _: pending,
        _coordinates=lambda: (prior.worktree, prior.git_directory),
    )
    request = workspace_module.BindRequest(
        setup,
        prior.scope,
        candidate.purpose,
        prior.session,
        (PLAN_PATH,),
        candidate.attempt,
        candidate.branch,
        candidate.source,
        participant=Participant("declared", "first", "agent"),
    )
    monkeypatch.setattr(history, "preflight_policy", lambda _: checked)
    monkeypatch.setattr(
        implementation,
        "candidate_from_request",
        lambda *_: (candidate, pin, (journal, read)),
    )
    identity = history.claim_identity(
        workspace, request, (prior.identity, prior.generation)
    )
    export = (
        workspace.state / "recovery" / prior.identity / str(prior.generation) / identity
    )
    claim = history.prepare_claim(
        workspace, request, candidate, prior, identity, export, provisional=True
    )
    assert claim.operation.owner.generation == prior.generation
    assert len(claim.operation.change.events[0].records) == 1
    assert claim.operation.change.read_set == (journal, read)
    assert history.provisional_claim(claim) == pin
    return workspace, claim, pin, request, snap


def test_prepare_never_stages_a_mismatched_first_holder(staged_first_holder):
    from aitm_core.store import binding_history as history

    workspace, claim, _, request, _ = staged_first_holder
    wrong = claim.binding.model_copy(update={"generation": 4})
    with pytest.raises(workspace_module.BindingConflict, match="candidate differs"):
        history.prepare_claim(
            workspace, request, wrong, claim.prior, "competing", None, provisional=True
        )


@pytest.mark.parametrize(
    "mode",
    [
        "active",
        "already published",
        "completed",
        "lost receipt",
        "no origin",
        "stale snapshot",
        "stale lease",
        "missing export",
        "foreign export",
        "changed stage",
        "wrong intent id",
        "wrong reservation",
        "declined preliminary",
        "declined CAS",
        "lost commit",
        "stage moved after CAS",
        "nonobject legacy",
    ],
)
def test_registered_c16_stage_and_effect_require_exact_retained_claim(
    staged_first_holder, mode, monkeypatch
):
    from aitm_core.models.common import CommandResult, LocalOutcome
    from aitm_core.store import binding_history as history
    from aitm_core.store import gate
    from aitm_core.store.backend import OperationResult

    workspace, claim, pin, _, snap = staged_first_holder
    actions = []
    live = {
        "committed": mode
        in {
            "already published",
            "completed",
            "wrong reservation",
            "stage moved after CAS",
        },
        "stage_current": mode != "changed stage",
    }
    activate = mode not in {"completed", "no origin"}
    if mode == "stale lease":
        workspace._lookup = lambda _: None
    if mode == "missing export":
        claim = claim.model_copy(update={"export": None})
    if mode == "foreign export":
        claim = claim.model_copy(update={"export": "/foreign"})
    if mode == "stale snapshot":
        workspace.repo.tip = lambda: replace(snap, revision="new")
    if mode == "wrong intent id":
        monkeypatch.setattr(history, "claim_identity", lambda *_: "foreign")
    if mode == "nonobject legacy":
        injected = claim.operation.intent.model_copy(update={"payload": b"[]"})
        fixture = claim.model_copy(
            update={
                "operation": claim.operation.model_copy(update={"intent": injected})
            }
        )
        assert history.provisional_claim(fixture) is None
        return

    def read_stage(path):
        assert path.endswith(
            "pending.json" if activate else f"{claim.operation.operation_id}.json"
        )
        return history.claim_bytes(claim) if live["stage_current"] else b"other"

    workspace._read_binding_bytes = read_stage
    workspace._observe = lambda binding: actions.append(("observe", binding))
    workspace.persist = lambda binding: actions.append(("persist", binding))
    workspace.filesystem = SimpleNamespace(
        provision_recovery_export=lambda path, **_: actions.append(("export", path))
    )
    monkeypatch.setattr(
        gate, "_atomic_write", lambda path, raw: actions.append(("receipt", path, raw))
    )
    reserve = SimpleNamespace(operation=claim.operation, pin=pin)

    def read_reservation(*_):
        if mode == "wrong reservation":
            return SimpleNamespace(operation=None, pin=pin)
        if live["committed"] and mode != "lost receipt":
            return reserve
        return None

    monkeypatch.setattr(implementation, "read_reservation", read_reservation)

    def adopted(*_):
        if mode == "stage moved after CAS":
            live["stage_current"] = False
        return True if mode == "completed" else None

    monkeypatch.setattr(implementation, "read_adoption", adopted)
    monkeypatch.setattr(
        implementation, "_basis", lambda *_, **__: actions.append(("basis",))
    )
    auth_count = 0

    def authorized(_):
        nonlocal auth_count
        auth_count += 1
        if mode == "declined CAS" and auth_count > 1:
            raise OSError("source read unavailable at CAS")
        return mode != "declined preliminary"

    monkeypatch.setattr(
        implementation.ProvisionalImplementationIntake, "authorized", authorized
    )

    def mutate(_, operation, expected, *, ports):
        actions.append(("cas",))
        wrong = operation.owner.model_copy(update={"generation": 91})
        assert not ports.write_authorization(wrong, operation.change).allowed
        approval = ports.write_authorization(operation.owner, operation.change)
        assert approval.allowed == (mode != "declined CAS")
        live["committed"] = approval.allowed and mode != "lost commit"
        return OperationResult(
            CommandResult(
                operation_id=operation.operation_id,
                local=(
                    LocalOutcome.COMPLETED
                    if live["committed"]
                    else LocalOutcome.CONFLICT
                ),
            ),
            expected,
            None,
        )

    monkeypatch.setattr(history, "mutate", mutate)
    accepted = mode in {"active", "already published", "completed"}
    if accepted:
        assert (
            history.complete_claim(workspace, claim, activate=activate) == claim.binding
        )
        assert any(action[0] == "cas" for action in actions) == (mode == "active")
        assert [action[0] for action in actions[-4:]] == (
            ["export", "receipt", "observe", "persist"] if activate else []
        )
    else:
        with pytest.raises(
            (workspace_module.BindingConflict, workspace_module.AuthorityUnavailable)
        ):
            history.complete_claim(workspace, claim, activate=activate)
        assert all(
            action[0] not in {"export", "receipt", "observe", "persist"}
            for action in actions
        )


@pytest.mark.parametrize(
    "mode",
    ["attach", "final ref drift", "replay", "prior generation", "untrusted record"],
)
def test_cli_c27_binds_only_registered_pending_operation(
    staged_first_holder, first_holder, mode, monkeypatch
):
    from aitm_core.cli import plan
    from aitm_core.models.common import CommandResult, LocalOutcome
    from aitm_core.store.backend import OperationResult

    workspace, claim, pin, _, snap = staged_first_holder
    binding = claim.binding
    prefix, holder, _ = first_holder
    raw, state = _retained(*prefix, (holder,))
    workspace.lock = nullcontext
    workspace.require = lambda *_: binding
    monkeypatch.setattr(plan, "Repository", lambda *_: workspace.repo)
    monkeypatch.setattr(
        plan, "_active_installation", lambda _: (workspace.installation, None)
    )
    monkeypatch.setattr(plan, "Workspace", lambda _: workspace)
    monkeypatch.setattr(
        plan,
        "preflight_policy",
        lambda _: SimpleNamespace(
            outcome=LocalOutcome.COMPLETED,
            views=SimpleNamespace(
                planning=SimpleNamespace(observed_commit=snap.revision)
            ),
            policy=SimpleNamespace(source=SimpleNamespace(digest=POLICY)),
        ),
    )
    monkeypatch.setattr(
        plan, "backend", lambda *_: SimpleNamespace(read_tree=lambda _: snap)
    )
    monkeypatch.setattr(
        plan, "_state", lambda _: (raw, state, state.domains["lifecycle"])
    )
    reservation = SimpleNamespace(
        pin=pin,
        envelope=SimpleNamespace(id="e5", operation_id="origin"),
        record_read=ReadExpectation(
            path=".aitm/operations/reservation.json", digest=POLICY
        ),
    )

    def read_reservation(*_):
        if mode == "untrusted record":
            raise ValueError("contradictory retained operation")
        return reservation

    monkeypatch.setattr(plan, "read_reservation", read_reservation)
    stable_id = plan.adoption_identity(reservation)
    monkeypatch.setattr(
        plan,
        "read_adoption",
        lambda *_: (
            OperationResult(
                CommandResult(operation_id=stable_id, local=LocalOutcome.COMPLETED),
                snap,
                None,
            )
            if mode == "replay"
            else None
        ),
    )
    fresh = []
    monkeypatch.setattr(plan, "require_pending", lambda *_: fresh.append("checked"))

    def reconcile(context, *, attempt, generation, adoption, reservation_read):
        assert (attempt, generation, adoption.generation) == ("a1", 1, 3)
        assert (adoption.reservation_event, context.operation_id, reservation_read) == (
            "e5",
            stable_id,
            reservation.record_read,
        )
        incumbent = claim.operation
        operation = incumbent.model_copy(
            update={"owner": context.owner, "operation_id": stable_id}
        )
        return context.publish(operation, snap)

    monkeypatch.setattr(plan, "reconcile_attempt", reconcile)

    def authoritative(_):
        if mode == "final ref drift":
            raise workspace_module.BindingConflict("candidate moved at CAS")
        return True

    monkeypatch.setattr(
        plan.ProvisionalImplementationIntake, "authorized", authoritative
    )

    def mutate(_, operation, expected, *, ports):
        assert ports.provisional_implementation.reservation is reservation
        result = ports.write_authorization(operation.owner, operation.change)
        assert result.allowed == (mode != "final ref drift")
        return OperationResult(
            CommandResult(
                operation_id=operation.operation_id,
                local=(
                    LocalOutcome.COMPLETED if result.allowed else LocalOutcome.REFUSED
                ),
            ),
            expected,
            None,
        )

    monkeypatch.setattr(plan, "mutate", mutate)
    result = plan.handle(
        ("attempt", "reconcile"),
        (
            "--story",
            "7",
            "--binding",
            binding.identity,
            "--generation",
            "3",
            "--session",
            "first",
            "--attempt",
            "a1",
            "--attempt-generation",
            "5" if mode == "prior generation" else "1",
        ),
    )
    assert (
        result.local
        == {
            "attach": "completed",
            "replay": "completed",
            "final ref drift": "refused",
            "prior generation": "refused",
            "untrusted record": "integrity-error",
        }[mode]
    )
    if mode in {"attach", "replay"}:
        assert result.operation_id == stable_id
    assert fresh == (["checked"] if mode in {"attach", "final ref drift"} else [])


def test_implementation_adoption_refuses_non_utc_boundary():
    from aitm_core.models.attempts import ImplementationAdoption

    with pytest.raises(ValueError, match="requires UTC"):
        ImplementationAdoption(
            reservation_event="reserved",
            reservation_operation="operation",
            generation=2,
            observed_at=datetime.fromisoformat("2026-12-09T00:00:00+01:00"),
        )


def test_first_holder_uses_incumbent_delivery_fence_before_branch_checks(
    staged_first_holder, monkeypatch
):
    from aitm_core.machine import delivery_fence

    workspace, claim, _, _, snap = staged_first_holder
    monkeypatch.setattr(
        implementation, "_live_policy", lambda *_: SimpleNamespace(revision="source")
    )
    monkeypatch.setattr(
        implementation,
        "_raw",
        lambda repo, snapshot, path: repo.read_blobs(snapshot.tree, (path,))[path],
    )
    monkeypatch.setattr(
        delivery_fence,
        "implementation_binding_hold",
        lambda _: "verified-delivery-mutation-fenced",
    )
    monkeypatch.setattr(
        implementation,
        "_branch",
        lambda *_: pytest.fail("source work reached before incumbent fence"),
    )
    with pytest.raises(
        workspace_module.AuthorityUnavailable, match="verified-delivery-mutation-fenced"
    ):
        implementation._basis(
            workspace, object(), snap, claim.binding, None, ACTOR, reserved=False
        )
