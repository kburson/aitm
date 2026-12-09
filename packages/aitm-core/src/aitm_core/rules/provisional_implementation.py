"""Exact local authority for an ordinary provisional attempt's first holder."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from hashlib import sha256
from json import dumps
from pathlib import Path
from typing import TYPE_CHECKING

from aitm_core.decomposition import pin_accepted_document
from aitm_core.events import core_reducers, fold, validate_envelope
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.profile import load_profile
from aitm_core.models.attempts import AttemptReconciled, BindingPurpose
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import LocalOutcome
from aitm_core.models.events import EventEnvelope
from aitm_core.models.evidence import ProvisionalImplementation, SessionStarted
from aitm_core.models.lifecycle import DocumentAcceptance, StateChange
from aitm_core.models.operations import (
    AuthorityOrigin,
    EventAppend,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    PreflightOutcome,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.reducers.evidence import EvidenceState, provisional_implementation_rows
from aitm_core.rules.trips import current_attempt
from aitm_core.store.fetch import Freshness, _is_ancestor
from aitm_core.store.gate import RefIdentity, _worktrees
from aitm_core.store.git_backend import _Record, _record_path
from aitm_core.store.objects import GitCommandError
from aitm_core.store.remote import read_enumerated_direct_ref
from aitm_core.store.workspace import AuthorityUnavailable, BindingConflict

if TYPE_CHECKING:
    from aitm_core.relationships import StoryGraph
    from aitm_core.services import PolicyPreflight
    from aitm_core.store.backend import OperationContext, Snapshot
    from aitm_core.store.workspace import BindRequest, Workspace


def _require(condition: bool, reason: str) -> None:
    if not condition:
        raise BindingConflict(reason)


def _raw(repo, snapshot, path):
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    if raw is None or not repo.has_regular_blob(snapshot.tree, path):
        raise AuthorityUnavailable(f"Missing regular retained evidence at {path}.")
    return raw


def _read(path, raw):
    return ReadExpectation(path=path, digest=sha256(raw).hexdigest())


def _live_policy(workspace, checked, snapshot):
    install, repo = workspace.installation, workspace.repo
    policy, views = checked.policy, checked.views
    anchor = install.store
    _require(
        install.code_remote is None
        and anchor.planning_remote is None
        and checked.outcome == LocalOutcome.COMPLETED
        and policy is not None
        and not policy.writes_fenced
        and policy.config.enforcement.mode == "advisory"
        and views.code_freshness == Freshness.LOCAL_ONLY
        and (repo.identity, repo.ref, views.planning.observed_commit)
        == (snapshot.store, anchor.planning_ref, snapshot.revision)
        and (views.local.ref, views.local.observed_commit)
        == (anchor.code_default_ref, policy.revision)
        and read_enumerated_direct_ref(repo, repo.ref) == snapshot.revision
        and read_enumerated_direct_ref(repo, anchor.code_default_ref) == policy.revision
        and repo.commit_tree_oid(snapshot.revision) == snapshot.tree
        and repo.commit_tree_oid(policy.revision) == policy.tree,
        "Provisional implementation requires current local advisory authority.",
    )
    return policy


def _branch(workspace, life, branch, source, code_revision):
    repo, anchor = workspace.repo, workspace.installation.store
    _require(
        branch is not None
        and branch.startswith("refs/heads/")
        and branch
        not in {
            repo.ref,
            anchor.code_default_ref,
            getattr(life.delivery_target, "ref", None),
        }
        and source is not None,
        "Provisional implementation requires an independent existing work branch.",
    )
    repo.validate_ref_name(branch)
    _require(
        read_enumerated_direct_ref(repo, branch) == source.commit
        and repo.is_commit(source.commit)
        and repo.commit_tree_oid(source.commit) == source.tree
        and _is_ancestor(repo, anchor.root_commit, source.commit) is False
        and _is_ancestor(repo, source.commit, code_revision) is True
        and all(
            Path(path).resolve() == Path(workspace._coordinates()[0])
            for path in _worktrees(repo, RefIdentity(branch))
        ),
        "The exact existing work branch is stale, foreign or unavailable.",
    )


def _events(raw):
    return tuple(validate_envelope(line) for line in raw.splitlines())


def _plan(revision, scope, raw, state, pin):
    life = state.domains["lifecycle"]
    accepted = life.accepted_documents.get("plan")
    acceptance = next(
        (
            row
            for row in reversed(_events(raw))
            if row.type == "core.doc.accepted" and row.data.get("role") == "plan"
        ),
        None,
    )
    _require(
        accepted is not None
        and accepted.path == scope
        and accepted.policy_digest == revision
        and acceptance is not None
        and acceptance.policy_digest == revision
        and DocumentAcceptance.model_validate_json(dumps(acceptance.data)) == accepted,
        "No exact current accepted Plan for provisional implementation.",
    )
    if pin is not None:
        _require(
            (
                acceptance.id,
                accepted.path,
                accepted.plan_generation,
                accepted.raw_digest,
                accepted.canonical_digest,
                accepted.policy_digest,
            )
            == (
                pin.plan_event,
                pin.plan_path,
                pin.plan_generation,
                pin.plan_raw_digest,
                pin.plan_digest,
                pin.policy,
            ),
            "The reserved Plan acceptance changed.",
        )
    return life, accepted, acceptance


def _plan_read(repo, snapshot, story, accepted, source):
    statement, read = pin_accepted_document(
        story, accepted, _raw(repo, snapshot, accepted.path)
    )
    _require(
        read.digest == accepted.raw_digest
        and statement.get("source") == f"source:{source.commit}:{source.tree}",
        "The retained Plan bytes or source differ from accepted custody.",
    )
    return read


def _entry(life, attempt, raw, profile, actor, revision):
    events = _events(raw)
    last = next(
        (row for row in reversed(events) if row.type == "core.state.changed"), None
    )
    _require(last is not None, "No retained advisory implementation entry.")
    change = StateChange.model_validate_json(dumps(last.data))
    (clock,) = attempt.clocks
    start = next((row for row in events if row.id == clock.cause_event_id), None)
    clock_event = next(
        (
            row
            for row in events
            if row.type == "core.attempt.clock.changed"
            and row.data.get("cause_event_id") == clock.cause_event_id
        ),
        None,
    )
    _require(
        last.actor == actor
        and last.policy_digest == revision
        and change.mode == "advisory"
        and change.attempt == attempt.started.attempt
        and change.to_state == life.workflow_state
        and (
            change.to_state.workflow_id,
            change.to_state.revision,
            change.to_state.state_id,
        )
        == (profile.id, profile.source.digest, HOSTED_DELIVERY.implementation)
        and any(
            edge.kind == change.edge.kind == "normal"
            and edge.operation == HOSTED_DELIVERY.start
            and (edge.source, edge.target) == (change.edge.source, change.edge.target)
            for edge in profile.ordinary_edges
        )
        and start is not None
        and start.type == "core.attempt.started"
        and clock_event is not None
        and all(
            row.operation_id == last.operation_id
            and row.actor == actor
            and row.policy_digest == revision
            for row in (start, clock_event)
        ),
        "The live attempt does not retain its exact advisory entry.",
    )
    return start.id


def _basis(workspace, checked, snapshot, binding, pin, actor, *, reserved):
    from aitm_core.machine.delivery_fence import implementation_binding_hold

    policy = _live_policy(workspace, checked, snapshot)
    repo = workspace.repo
    _require(
        isinstance(binding.scope, StoryRef)
        and binding.active
        and binding.anchor == workspace.installation.store
        and (binding.worktree, binding.git_directory) == workspace._coordinates()
        and binding.session == actor.session
        and binding.source is not None
        and (actor.kind, actor.harness) == ("tool", "aitm-cli"),
        "Provisional implementation lacks the exact workspace holder.",
    )
    story = binding.scope.story
    path = story_event_path(story)
    raw = _raw(repo, snapshot, path)
    state = fold(raw.splitlines(keepends=True), core_reducers())
    if reason := implementation_binding_hold(state):
        raise AuthorityUnavailable(reason)
    attempt = current_attempt(state)
    life = state.domains["lifecycle"]
    evidence = state.domains.get("evidence")
    sessions = (
        tuple(
            row
            for row in evidence.facts.get("core.session.started", ())
            if row.payload.attempt == binding.attempt
            and row.payload.purpose != BindingPurpose.PLANNING
        )
        if isinstance(evidence, EvidenceState)
        else ()
    )
    _require(
        life.kind in {"story", "defect"}
        and life.graduation.source_kind == "draft"
        and attempt is not None
        and attempt.started.attempt == binding.attempt
        and not attempt.closed
        and attempt.clock_mode == "active"
        and len(attempt.clocks) == 1
        and not attempt.executions
        and attempt.started.provisional
        and attempt.binding is None
        and attempt.source is None
        and attempt.plan_generation is None
        and attempt.reconciliation is None
        and attempt.recovery is None
        and attempt.initial_implementation_event is None
        and len(sessions) == int(reserved)
        and sessions == provisional_implementation_rows(state, binding.attempt)
        and not (
            reserved
            and any(
                (row.payload.binding, row.payload.generation)
                == (binding.identity, binding.generation)
                for row in evidence.facts.get("core.session.ended", ())
            )
        ),
        "No unique open unbound provisional implementation attempt.",
    )
    source = binding.source
    _branch(workspace, life, binding.branch, source, policy.revision)
    start = _entry(
        life, attempt, raw, load_profile(policy), actor, policy.source.digest
    )
    _require(
        len(binding.paths) == 1,
        "Provisional implementation requires one selected Plan.",
    )
    (bound,) = binding.paths
    _, accepted, plan_event = _plan(policy.source.digest, bound.path, raw, state, pin)
    read = _plan_read(repo, snapshot, story, accepted, source)
    _require(bound.digest == read.digest, "The selected Plan scope has a stale base.")
    local = workspace.filesystem.read(Path(binding.worktree), bound.path)
    _require(
        local is not None and sha256(local).hexdigest() == read.digest,
        "The worktree Plan differs from its accepted bytes.",
    )
    return start, attempt, plan_event, accepted, (_read(path, raw), read)


def is_adoption_request(workspace, request: BindRequest, prior: Binding) -> bool:
    if (request.purpose, prior.purpose) != (
        BindingPurpose.IMPLEMENTATION,
        BindingPurpose.PLANNING,
    ):
        return False
    if not isinstance(request.scope, StoryRef):
        return False
    repo = workspace.repo
    path = story_event_path(request.scope.story)
    raw = repo.read_blobs(repo.tip().tree, (path,))[path]
    if not raw:
        return False
    state = fold(raw.splitlines(keepends=True), core_reducers())
    attempt = current_attempt(state)
    return (
        attempt is not None
        and attempt.started.provisional
        and attempt.started.binding is None
        and (not attempt.closed or request.attempt == attempt.started.attempt)
    )


def candidate_from_request(workspace, request, prior, checked, snapshot):
    from aitm_core.models.attempts import SourceSnapshot
    from aitm_core.models.events import EventActor

    participant = request.participant
    _require(
        request.branch_mode == "existing"
        and prior.purpose == BindingPurpose.PLANNING
        and prior.active
        and request.session == prior.session
        and request.scope == prior.scope
        and workspace._lookup(prior.scope) == prior
        and (prior.worktree, prior.git_directory) == workspace._coordinates()
        and tuple(item.path for item in prior.paths) == request.paths
        and prior.attempt is None
        and prior.branch is None
        and participant is not None
        and participant.session == prior.session
        and participant.namespace.strip()
        and participant.provider.strip(),
        "Provisional implementation requires the exact Planning lease, selected Plan and existing work ref.",
    )
    binding = prior.model_copy(
        update={
            "generation": prior.generation + 1,
            "purpose": BindingPurpose.IMPLEMENTATION,
            "attempt": request.attempt,
            "branch": request.branch,
            "source": request.source,
            "planning": SourceSnapshot(commit=snapshot.revision, tree=snapshot.tree),
        }
    )
    actor = EventActor(kind="tool", harness="aitm-cli", session=prior.session)
    start, attempt, accepted_event, plan, reads = _basis(
        workspace, checked, snapshot, binding, None, actor, reserved=False
    )
    return (
        binding,
        ProvisionalImplementation(
            start_event=start,
            attempt_generation=attempt.generation,
            prior_binding=prior.identity,
            prior_generation=prior.generation,
            git_directory=prior.git_directory,
            authority_ref=workspace.repo.ref,
            plan_event=accepted_event.id,
            plan_path=plan.path,
            plan_generation=plan.plan_generation,
            plan_raw_digest=plan.raw_digest,
            plan_digest=plan.canonical_digest,
            policy=plan.policy_digest,
        ),
        reads,
    )


def _operation(row, kind, owner, payload, reads):
    return Operation(
        operation_id=row.operation_id,
        owner=owner,
        policy_digest=row.policy_digest,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind=kind,
            version=1,
            related_preconditions=reads,
            payload=payload.model_dump_json().encode(),
        ),
        change=RelatedWriteSet(
            read_set=reads,
            events=(
                EventAppend(
                    story=row.story, records=(row.raw_record.removesuffix(b"\n"),)
                ),
            ),
        ),
    )


def _origin(repo, snapshot, row):
    path = _record_path(row.operation_id)
    raw = _raw(repo, snapshot, path)
    record = _Record.model_validate_json(raw)
    origin = repo.record_origin(snapshot, path)
    parent = repo.read_tree(record.base)
    journal = story_event_path(row.story)
    before = _raw(repo, parent, journal)
    after = _raw(repo, origin, journal)
    actual = _raw(repo, snapshot, journal)
    _require(
        repo.parent(origin) == record.base
        and _raw(repo, origin, path) == raw
        and repo.read_blobs(parent.tree, (path,))[path] is None
        and set(repo.read_changed_path_records(parent.tree, origin.tree).split(b"\0"))
        == {b"", path.encode(), journal.encode()}
        and after
        == before.removesuffix(b"\n")
        + b"\n"
        + row.raw_record.removesuffix(b"\n")
        + b"\n"
        and actual.startswith(after)
        and record.authorization is not None
        and record.authorization.allowed
        and record.authorization.origin == AuthorityOrigin.REGISTERED
        and record.preflight is not None
        and record.preflight.outcome == PreflightOutcome.PASSED
        and record.preflight.origin == AuthorityOrigin.REGISTERED
        and record.command.operation_id == row.operation_id
        and record.command.local == LocalOutcome.COMPLETED,
        "The first implementation operation lacks its exact registered original append.",
    )
    return parent, before, record, _read(path, raw)


@dataclass(frozen=True, slots=True)
class Reservation:
    envelope: EventEnvelope
    holder: SessionStarted
    operation: Operation
    record_read: ReadExpectation

    @property
    def pin(self) -> ProvisionalImplementation:
        assert self.holder.implementation is not None
        assert self.holder.implementation.provisional is not None
        return self.holder.implementation.provisional


def _holder_matches(workspace, binding, holder):
    detail = holder.implementation
    pin = detail.provisional
    _require(
        binding.purpose == BindingPurpose.IMPLEMENTATION
        and workspace.installation.code_remote is None
        and workspace.installation.store.planning_remote is None
        and binding.anchor == workspace.installation.store
        and detail.authority_store == binding.anchor.store_uuid
        and pin.authority_ref == workspace.repo.ref
        and (
            holder.attempt,
            holder.binding,
            holder.generation,
            holder.session,
            holder.worktree,
            holder.branch,
            detail.source,
            pin.git_directory,
        )
        == (
            binding.attempt,
            binding.identity,
            binding.generation,
            binding.session,
            binding.worktree,
            binding.branch,
            binding.source,
            binding.git_directory,
        )
        and holder.allowed_paths == tuple(item.path for item in binding.paths),
        "The retained reservation differs from the implementation receipt.",
    )


def read_reservation(workspace, snapshot, binding):
    repo, story = workspace.repo, binding.scope.story
    journal = story_event_path(story)
    raw = _raw(repo, snapshot, journal)
    state = fold(raw.splitlines(keepends=True), core_reducers())
    rows = provisional_implementation_rows(state, binding.attempt)
    if not rows:
        return None
    _require(len(rows) == 1, "Ambiguous first implementation reservation.")
    (observed,) = rows
    row, holder = observed.envelope, observed.payload
    detail = holder.implementation
    pin = detail.provisional
    _holder_matches(workspace, binding, holder)
    parent, before, record, record_read = _origin(repo, snapshot, row)
    prior = fold(before.splitlines(keepends=True), core_reducers())
    _, accepted, _ = _plan(pin.policy, pin.plan_path, before, prior, pin)
    reads = (
        _read(journal, before),
        _plan_read(repo, parent, story, accepted, detail.source),
    )
    owner = OperationOwner(
        actor=row.actor, binding=pin.prior_binding, generation=pin.prior_generation
    )
    operation = _operation(row, "core.binding.implementation", owner, holder, reads)
    _require(
        operation.request_digest == record.request_digest,
        "The original implementation reservation request changed.",
    )
    return Reservation(row, holder, operation, record_read)


def adoption_identity(reservation: Reservation) -> str:
    return "attempt-reconcile-" + sha256(reservation.envelope.id.encode()).hexdigest()


def read_adoption(workspace, snapshot, binding, reservation: Reservation):
    repo, story = workspace.repo, binding.scope.story
    journal = story_event_path(story)
    raw = _raw(repo, snapshot, journal)
    rows = tuple(
        row
        for row in _events(raw)
        if row.type == "core.attempt.reconciled"
        and isinstance(row.data.get("adoption"), dict)
        and row.data["adoption"].get("reservation_event") == reservation.envelope.id
    )
    if not rows:
        return None
    _require(len(rows) == 1, "Ambiguous first implementation adoption.")
    (row,) = rows
    fact = AttemptReconciled.model_validate_json(dumps(row.data))
    pin = reservation.pin
    _require(
        row.operation_id == adoption_identity(reservation),
        "Unexpected adoption operation identity.",
    )
    parent, before, record, _ = _origin(repo, snapshot, row)
    earlier = read_reservation(workspace, parent, binding)
    _require(earlier == reservation, "Adoption does not retain the exact C16 custody.")
    prior = fold(before.splitlines(keepends=True), core_reducers())
    _, accepted, _ = _plan(pin.policy, pin.plan_path, before, prior, pin)
    reads = (
        _read(journal, before),
        _plan_read(repo, parent, story, accepted, fact.source),
        reservation.record_read,
    )
    owner = OperationOwner(
        actor=row.actor, binding=binding.identity, generation=binding.generation
    )
    operation = _operation(row, "attempt.reconcile", owner, fact, reads)
    _require(
        operation.request_digest == record.request_digest,
        "The original implementation adoption request changed.",
    )
    return record.result(snapshot)


def require_pending(workspace, checked, snapshot, binding, reservation):
    _require(
        workspace.require(
            binding.scope, binding.identity, binding.generation, binding.session
        )
        == binding,
        "The provisional implementation lease is stale.",
    )
    current = read_reservation(workspace, snapshot, binding)
    _require(
        current == reservation, "The exact pending implementation reservation changed."
    )
    return _basis(
        workspace,
        checked,
        snapshot,
        binding,
        reservation.pin,
        reservation.envelope.actor,
        reserved=True,
    )[-1]


@dataclass(frozen=True, slots=True)
class ProvisionalImplementationIntake:
    workspace: Workspace
    checked: PolicyPreflight
    snapshot: Snapshot
    binding: Binding
    operation: Operation
    candidate_request: BindRequest | None = None
    prior: Binding | None = None
    reservation: Reservation | None = None

    def permits(self, context: OperationContext, graph: StoryGraph) -> bool:
        if context.snapshot != self.snapshot or context.operation != self.operation:
            return False
        try:
            return self.authorized()
        except (OSError, ValueError, GitCommandError):
            return False

    def authorized(self) -> bool:
        operation = self.operation
        (append,) = operation.change.events
        (raw,) = append.records
        row = validate_envelope(raw)
        _require(
            row.story == self.binding.scope.story
            and row.actor == operation.owner.actor
            and (row.operation_id, row.policy_digest)
            == (operation.operation_id, operation.policy_digest),
            "The provisional write is outside the exact holder operation.",
        )
        if self.reservation is None:
            _require(
                self.candidate_request is not None and self.prior is not None,
                "Provisional reservation lacks its Planning predecessor.",
            )
            binding, pin, reads = candidate_from_request(
                self.workspace,
                self.candidate_request,
                self.prior,
                self.checked,
                self.snapshot,
            )
            payload = SessionStarted.model_validate_json(dumps(row.data))
            _holder_matches(self.workspace, binding, payload)
            _require(
                row.type == "core.session.started"
                and binding == self.binding
                and payload.implementation.provisional == pin
                and payload.implementation.participant
                == self.candidate_request.participant
                and (operation.owner.binding, operation.owner.generation)
                == (pin.prior_binding, pin.prior_generation),
                "The C16 reservation differs from the authorized first holder.",
            )
            kind = "core.binding.implementation"
        else:
            reservation = self.reservation
            pin = reservation.pin
            reads = (
                *require_pending(
                    self.workspace,
                    self.checked,
                    self.snapshot,
                    self.binding,
                    reservation,
                ),
                reservation.record_read,
            )
            payload = AttemptReconciled.model_validate_json(dumps(row.data))
            adoption = payload.adoption
            _require(
                row.type == "core.attempt.reconciled"
                and adoption is not None
                and (row.operation_id, row.actor)
                == (adoption_identity(reservation), reservation.envelope.actor)
                and (operation.owner.binding, operation.owner.generation)
                == (self.binding.identity, self.binding.generation)
                and (
                    payload.binding,
                    payload.attempt,
                    payload.generation,
                    payload.plan_generation,
                    payload.source,
                )
                == (
                    self.binding.identity,
                    self.binding.attempt,
                    pin.attempt_generation,
                    pin.plan_generation,
                    self.binding.source,
                )
                and (
                    adoption.reservation_event,
                    adoption.reservation_operation,
                    adoption.generation,
                    adoption.observed_at,
                )
                == (
                    reservation.envelope.id,
                    reservation.envelope.operation_id,
                    self.binding.generation,
                    datetime.fromisoformat(row.ts),
                ),
                "The C27 operation differs from the pending first holder.",
            )
            kind = "attempt.reconcile"
        return operation.owner.extension is None and operation == _operation(
            row, kind, operation.owner, payload, reads
        )
