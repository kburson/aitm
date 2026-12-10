"""Review the exact published recovery holder without changing delivery authority."""

from dataclasses import dataclass
from hashlib import sha256
from json import dumps
from types import SimpleNamespace
from typing import Literal

from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import ClockChanged
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.evidence import (
    RecoveryReviewAdmission,
    ReviewActivated,
    ReviewReconstructed,
    ReviewRecorded,
)
from aitm_core.models.operations import (
    BlobWrite,
    OperationCategory,
    OperationOwner,
    ReadExpectation,
    story_event_path,
)
from aitm_core.models.source_review import (
    CodeReviewSource,
    ReviewBindingHistory,
    SourceReviewRecord,
)
from aitm_core.recovery import (
    RecoveryHold,
    _authenticate_operation,
    _events,
    _id,
    _mutate,
    _origin,
    _reads,
)
from aitm_core.recovery_binding import read_evidence_holder
from aitm_core.recovery_proof import classify_recovery_proof
from aitm_core.recovery_terminal import _CheckpointUnavailable
from aitm_core.reducers.evidence import implementation_participants
from aitm_core.relationships import EventContext
from aitm_core.reviews.source import (
    ReviewCapsule,
    capsule_path,
    outstanding,
    read_capsule,
    validate_outstanding,
)
from aitm_core.reviews.source_record import validate_source_review
from aitm_core.reviews.topology import IdentityBinding, resolve_participant
from aitm_core.rules.trips import _append, current_attempt, expansion_child
from aitm_core.services import preflight_policy
from aitm_core.store.backend import OperationResult
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.objects import GitCommandError
from aitm_core.store.publication import PublicationStatus, Publisher
from aitm_core.verification.recovery import (
    RecoveryEffectHold,
    RecoveryVerificationSubject,
    _original_custody,
    _original_policy,
    _retained_operation,
    qualify_current_recovery_effectiveness,
    read_recovery_effectiveness,
)

HoldCode = Literal[
    "publication-pending",
    "proof-unavailable",
    "proof-conflict",
    "live-authority-refused",
    "review-superseded",
]
RecoveryReviewSubject = RecoveryVerificationSubject
RECONSTRUCTED = "core.review.reconstructed"
ACTIVATED = "core.review.activated"
RECORDED = "core.review.recorded"
CLOCK = "core.attempt.clock.changed"


@dataclass(frozen=True, slots=True)
class RecoveryReviewHold(ValueError):
    code: HoldCode

    @property
    def outcome(self):
        return (
            LocalOutcome.UNAVAILABLE
            if self.code in ("publication-pending", "proof-unavailable")
            else LocalOutcome.REFUSED
        )

    def __str__(self):
        return self.code


@dataclass(frozen=True, slots=True)
class RecoveryReviewBasis:
    mode: Literal["activated", "restored"]
    subject: RecoveryReviewSubject
    policy_digest: str
    workflow_digest: str
    source: CodeReviewSource
    record: SourceReviewRecord
    capsule: ReviewCapsule
    record_event: object
    verification_event: object
    activation: object
    clock: object
    disposition: object
    operation: object
    reads: tuple[ReadExpectation, ...]


@dataclass(frozen=True, slots=True)
class CurrentRecoveryReviewBasis:
    basis: RecoveryReviewBasis
    holder: object
    reads: tuple[ReadExpectation, ...]


@dataclass(frozen=True, slots=True)
class _View:
    installation: object
    checked: object
    snapshot: object
    state: object
    raw: bytes
    holder: object

    @property
    def subject(self):
        return RecoveryReviewSubject.from_holder(self.holder)

    @property
    def policy(self):
        return self.checked.policy


def _fail(code: HoldCode):
    raise RecoveryReviewHold(code)


def _effect(effect):
    if isinstance(effect, RecoveryEffectHold):
        _fail(
            "review-superseded"
            if effect.code == "newer-execution-holds"
            else effect.code
        )
    return effect


def _fold(raw):
    return fold(raw.splitlines(keepends=True), core_reducers())


def _journal(installation, snapshot, story):
    path = story_event_path(story)
    raw = installation.repository.read_blobs(snapshot.tree, (path,))[path]
    if raw is None:
        _fail("proof-unavailable")
    if not installation.repository.has_regular_blob(snapshot.tree, path):
        _fail("proof-conflict")
    return raw


def _shared_ready(installation, checked, snapshot):
    shared = checked.views.shared
    return not installation.store.planning_remote or (
        shared is not None
        and shared.status == ContinuityStatus.VERIFIED
        and shared.valid_tip == snapshot.revision
    )


def _current(installation, checked, snapshot, state, binding):
    if not _shared_ready(installation, checked, snapshot):
        _fail("publication-pending")
    raw = _journal(installation, snapshot, binding.scope.story)
    if _fold(raw) != state:
        _fail("live-authority-refused")
    holder = read_evidence_holder(
        installation,
        checked=checked,
        snapshot=snapshot,
        state=state,
        binding=binding,
        capability="proof-reconciliation",
    )
    if isinstance(holder, RecoveryHold):
        _fail("live-authority-refused")
    life = state.domains["lifecycle"]
    attempt = current_attempt(state)
    pin = holder.work_pin
    if (
        life.kind not in ("story", "defect")
        or attempt is None
        or attempt.closed
        or expansion_child(state, attempt.started.attempt) is not None
        or installation.repository.require_direct_ref(pin.target.ref)
        != pin.baseline.commit
    ):
        _fail("live-authority-refused")
    return _View(installation, checked, snapshot, state, raw, holder)


def _same_view(view):
    return _current(
        view.installation, view.checked, view.snapshot, view.state, view.holder.binding
    )


def _current_effect(view):
    return _effect(
        qualify_current_recovery_effectiveness(
            view.installation,
            checked=view.checked,
            snapshot=view.snapshot,
            state=view.state,
            binding=view.holder.binding,
        )
    ).effect


def _source(subject, capture):
    pin = subject.work_pin
    return CodeReviewSource(
        kind="code",
        repository=pin.repository,
        scope=pin.target.ref,
        base=pin.baseline.commit,
        head=pin.work.commit,
        tree=pin.work.tree,
        input_manifest=capture,
    )


def _scope(subject, marker, record, capsule):
    return RecoveryReviewAdmission(
        authority_id=subject.authority_id,
        close_event=subject.close_event,
        reopen_event=subject.reopen_event,
        holder_event=subject.holder_event,
        binding=subject.binding,
        verification_event=marker.id,
        recorded_event=record.id,
        capsule_digest=capsule.digest,
    )


def _row(rows, identity):
    found = [row for row in rows if row.id == identity]
    if not found:
        _fail("proof-unavailable")
    if len(found) != 1:
        _fail("proof-conflict")
    return found[0]


def _capsule(installation, snapshot, row):
    fact = ReviewRecorded.model_validate_json(dumps(row.data))
    path = capsule_path(row.story, fact.review_id)
    repo = installation.repository
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    if raw is None:
        _fail("proof-unavailable")
    if not repo.has_regular_blob(snapshot.tree, path):
        _fail("proof-conflict")
    result = read_capsule(raw, fact, story=row.story)
    if result.content != raw:
        _fail("proof-conflict")
    return fact, result, ReadExpectation(path=path, digest=sha256(raw).hexdigest())


def _validate_prior_findings(installation, snapshot, events, record):
    """Qualify required findings and the exact earlier capsules that contain them."""
    reviews = []
    reads = []
    for event in events:
        if event.type != RECORDED or event.data.get("capsule_digest") is None:
            continue
        _, capsule, read = _capsule(installation, snapshot, event)
        reviews.append(SourceReviewRecord.model_validate_json(capsule.record))
        reads.append(read)
    validate_outstanding(outstanding(reviews), record.findings)
    return tuple(reads)


def _review_record(
    state,
    subject,
    authority,
    source,
    record,
    files,
    mapping,
    capture,
    policy,
    observation,
):
    participants = implementation_participants(
        state,
        current_attempt(state),
        authority.ended_generation,
        authority_store=subject.work_pin.authority_store,
    )
    if participants is None:
        _fail("proof-unavailable")
    parsed = SourceReviewRecord.model_validate_json(record)
    reviewer = parsed.reviewer.participant
    resolved = resolve_participant(reviewer, mapping)
    session = authority.origin.session
    if (
        parsed.verdict != "pass"
        or parsed.generation != subject.generation
        or reviewer.session == session
        or isinstance(resolved, IdentityBinding)
        and (
            resolved.session_id == session
            or any(
                entry.session_id == resolved.session_id
                and entry.participant.session == session
                for entry in mapping.bindings
            )
        )
    ):
        _fail("proof-conflict")
    return validate_source_review(
        record,
        files,
        ReviewBindingHistory(
            subject.story,
            authority.attempt,
            subject.generation,
            source,
            participants,
            mapping,
            capture,
            observation=observation,
        ),
        policy.config.review.source,
    )


@dataclass(frozen=True, slots=True)
class _ReviewInput:
    fact: object
    capsule: ReviewCapsule
    record: SourceReviewRecord
    row: object
    read: ReadExpectation
    source: CodeReviewSource


def _fresh_retained(
    installation, snapshot, state, subject, authority, effect, row, policy
):
    fact, capsule, read = _capsule(installation, snapshot, row)
    source = _source(subject, effect.receipt.capture_manifest)
    if (
        row.type != RECORDED
        or row.sequence <= effect.marker.sequence
        or (fact.attempt, fact.generation, fact.source)
        != (authority.attempt, subject.generation, subject.work_pin.work)
        or (
            capsule.execution_id,
            capsule.execution_proof,
            capsule.source_bytes,
            capsule.policy_digest,
        )
        != (
            effect.execution.execution_id,
            effect.receipt.proof,
            effect.raw_manifest,
            policy.source.digest,
        )
    ):
        _fail("proof-conflict")
    valid = _review_record(
        state,
        subject,
        authority,
        source,
        capsule.record,
        capsule.files,
        capsule.identities,
        capsule.source_bytes,
        policy,
        capsule.observation,
    )
    return _ReviewInput(fact, capsule, valid.record, row, read, source)


def _intake_origin(installation, snapshot, raw, subject, effect, review, policy):
    row = review.row
    record, before, after, record_read = _origin(
        installation, snapshot, subject.story, row.operation_id
    )
    repo = installation.repository
    base = repo.read_tree(record.base)
    checkpoint, _, _, _, authority, open_read, holder_read = _original_custody(
        installation, base, before, _events(before), subject, policy
    )
    path = review.read.path
    if (
        row.actor.session != authority.origin.session
        or row.policy_digest != policy.source.digest
        or repo.read_blobs(base.tree, (path,))[path] is not None
        or repo.read_blobs(
            repo.record_origin(snapshot, record_read.path).tree, (path,)
        )[path]
        != review.capsule.content
    ):
        _fail("proof-conflict")
    reads = _reads(
        subject.story,
        before,
        checkpoint.reads,
        (open_read, holder_read),
        effect.reads,
        (ReadExpectation(path=path, digest=None),),
    )
    prior_reads = _validate_prior_findings(
        installation, base, _events(before), review.record
    )

    def operation_with(read_set):
        return _retained_operation(
            row,
            OperationOwner(
                actor=row.actor, binding=subject.binding, generation=subject.generation
            ),
            "review.source-intake",
            row.raw_record.removesuffix(b"\n"),
            tuple(sorted(read_set, key=lambda read: read.path)),
            (row,),
            category=OperationCategory.REVIEW_INTAKE,
            writes=(BlobWrite(path=path, content=review.capsule.content),),
        )

    operation = operation_with(_reads(subject.story, before, reads, prior_reads))
    if prior_reads and operation.request_digest != record.request_digest:
        # Older intakes did not pin the prior capsules. The original Git tree
        # still authenticates them, and the same findings check applies.
        operation = operation_with(reads)
    _authenticate_operation(operation, record, before, after, raw)
    return record_read


@dataclass(frozen=True, slots=True)
class _OldReview:
    fact: ReviewReconstructed
    review: _ReviewInput
    marker: object
    activation: object
    clock: object
    reads: tuple[ReadExpectation, ...]


def _old(installation, snapshot, raw, policy, subject, checkpoint, started):
    view = SimpleNamespace(
        raw=raw, snapshot=snapshot, checked=SimpleNamespace(policy=policy)
    )
    original = classify_recovery_proof(installation, view, checkpoint)
    consumed = started.consumption
    if original.mode != "restore-stopped":
        _fail("proof-unavailable")
    if original.proof_refs != consumed.proof_refs or tuple(
        (item.path, item.digest) for item in original.reads
    ) != tuple((item.path, item.digest) for item in consumed.proof_reads):
        _fail("proof-conflict")
    rows = _events(raw)
    entry, marker, activation, stop = (
        _row(rows, item) for item in original.proof_refs[:4]
    )
    review_id = original.proof_refs[4]
    recorded = [
        row
        for row in rows
        if row.type == RECORDED and row.data["review_id"] == review_id
    ]
    if len(recorded) != 1:
        _fail("proof-unavailable" if not recorded else "proof-conflict")
    row = recorded[0]
    fact, capsule, read = _capsule(installation, snapshot, row)
    record = SourceReviewRecord.model_validate_json(capsule.record)
    reviewed_at = record.reviewed_at
    result = ReviewReconstructed(
        attempt=started.attempt,
        generation=subject.generation,
        source=subject.work_pin.work,
        review_id=review_id,
        original_generation=fact.generation,
        original_entry=entry.id,
        original_activation=activation.id,
        original_stop=stop.id,
        original_activation_at=activation.ts,
        original_stop_at=stop.ts,
        original_reviewed_at=reviewed_at.isoformat()
        if reviewed_at is not None
        else None,
        execution_id=capsule.execution_id,
        execution_proof=capsule.execution_proof,
        capture_manifest=record.source.input_manifest,
        custody=_scope(subject, marker, row, capsule),
    )
    return _OldReview(
        result,
        _ReviewInput(fact, capsule, record, row, read, record.source),
        marker,
        activation,
        stop,
        original.reads,
    )


def _clock(attempt, fact, activation):
    from datetime import datetime

    return ClockChanged(
        attempt=fact.attempt,
        generation=fact.generation,
        cause_event_id=activation.id,
        **{"from": "active", "to": "review-stopped"},
        observed_at=datetime.fromisoformat(activation.ts),
        used_millis=attempt.used_millis,
    )


def _activated(subject, review, effect, policy):
    return ReviewActivated(
        attempt=review.fact.attempt,
        generation=subject.generation,
        source=subject.work_pin.work,
        review_id=review.fact.review_id,
        activation_capture=effect.receipt.capture_manifest,
        policy_digest=policy.source.digest,
        proof_refs=review.fact.proof_refs,
        reason="Independent recovery review became effective.",
        recovery_admission=_scope(subject, effect.marker, review.row, review.capsule),
    )


def _completion_kind(restored):
    return "core.review.reconstruct" if restored else "core.review.recover"


def _completion_id(subject, fact, restored):
    return _id(
        _completion_kind(restored),
        [
            subject.authority_id,
            subject.holder_event,
            subject.binding,
            fact.model_dump(mode="json"),
        ],
    )


def _write_reads(subject, raw, checkpoint, open_read, holder_read, source_reads):
    return _reads(
        subject.story, raw, checkpoint.reads, (open_read, holder_read), source_reads
    )


def _before_effect_superseded(rows, subject, attempt, after):
    return any(
        row.sequence > after
        and row.data.get("attempt") == attempt
        and row.data.get("generation") == subject.generation
        and (
            row.type == "core.review.invalidated"
            or row.type == RECORDED
            and row.data.get("verdict") == "changes"
        )
        for row in rows
    )


def _activation_clock_row(appended, *, before_sequence):
    if len(appended) != 2 or appended[1].type != CLOCK:
        _fail("proof-conflict")
    clock = appended[1]
    if clock.sequence >= before_sequence:
        _fail("proof-unavailable")
    return clock


def _check_stopped_supersession(events, old, subject, checkpoint):
    pin = subject.work_pin
    source = pin.work.model_dump(mode="json")
    original = (old.fact.attempt, old.fact.original_generation)
    for event in events:
        data = event.data
        if (
            event.sequence <= checkpoint.session_end.sequence
            or (data.get("attempt"), data.get("generation")) != original
            or event.policy_digest != old.activation.policy_digest
        ):
            continue
        if data.get("source") == source and (
            event.type == "core.review.invalidated"
            and data.get("review_id") == old.fact.review_id
            or event.type == RECORDED
            and data.get("verdict") == "changes"
        ):
            _fail("review-superseded")
        if (
            event.type == "core.execution.recorded"
            and data.get("action_key") == "core.verify.local-pre-push"
            and (data.get("authority_store"), data.get("authority_ref"))
            == (pin.authority_store, pin.authority_ref)
            and (data.get("candidate") or {}).get("source") == source
            and data.get("execution_id") != old.review.capsule.execution_id
            and data.get("phase")
            in {"admitted", "started", "cancel-requested", "uncertain", "finished"}
        ):
            _fail("review-superseded")


def _historic(installation, snapshot, state, subject, cutoff):
    if type(cutoff) is not int or not 1 <= cutoff <= state.next_sequence:
        _fail("proof-conflict")
    raw = _journal(installation, snapshot, subject.story)
    if (
        _fold(raw) != state
        or installation.repository.read_tree(snapshot.revision) != snapshot
    ):
        _fail("proof-conflict")
    events = tuple(row for row in _events(raw) if row.sequence < cutoff)
    holder_row = _row(events, subject.holder_event)
    mode = holder_row.data.get("consumption", {}).get("mode")
    if mode not in ("restore-stopped", "rerun"):
        _fail("proof-conflict")
    restored = mode == "restore-stopped"
    candidates = [
        row
        for row in events
        if row.type in (RECONSTRUCTED, ACTIVATED)
        and row.data.get("attempt") == holder_row.data.get("attempt")
        and row.data.get("generation") == subject.generation
    ]
    if len(candidates) != 1:
        _fail("proof-unavailable" if not candidates else "proof-conflict")
    disposition = candidates[0]
    if disposition.type != (RECONSTRUCTED if restored else ACTIVATED):
        _fail("proof-conflict")
    recorded_attempt = holder_row.data["attempt"]
    if _before_effect_superseded(
        events, subject, recorded_attempt, disposition.sequence
    ):
        _fail("review-superseded")
    policy = _original_policy(installation, subject.work_pin)
    record, before, after, operation_read = _origin(
        installation,
        snapshot,
        subject.story,
        disposition.operation_id,
    )
    base = installation.repository.read_tree(record.base)
    prior = _fold(before)
    checkpoint, opened, held, started, authority, open_read, holder_read = (
        _original_custody(
            installation,
            base,
            before,
            events,
            subject,
            policy,
            expected_mode=mode,
        )
    )
    appended = _events(after[len(before.removesuffix(b"\n") + b"\n") :])
    scope = disposition.data.get("custody" if restored else "recovery_admission")
    if scope is None or disposition.policy_digest != policy.source.digest:
        _fail("proof-conflict")
    if restored:
        old = _old(installation, base, before, policy, subject, checkpoint, started)
        _check_stopped_supersession(events, old, subject, checkpoint)
        expected = old.fact
        review, marker, activated, clock, reads = (
            old.review,
            old.marker,
            old.activation,
            old.clock,
            old.reads,
        )
        if (
            len(appended) != 1
            or _fold(before).domains["attempts"].attempts[recorded_attempt].clock_mode
            != "terminal-closed"
        ):
            _fail("proof-conflict")
    else:
        clock = _activation_clock_row(appended, before_sequence=cutoff)
        effect = _effect(
            read_recovery_effectiveness(
                installation,
                snapshot=snapshot,
                state=state,
                subject=subject,
                before_sequence=cutoff,
            )
        )
        record_event = _row(events, scope["recorded_event"])
        if record_event.sequence >= disposition.sequence:
            _fail("proof-conflict")
        review = _fresh_retained(
            installation, base, prior, subject, authority, effect, record_event, policy
        )
        expected = _activated(subject, review, effect, policy)
        marker, activated = effect.marker, disposition
        attempt = current_attempt(prior)
        if attempt.clock_mode != "active" or ClockChanged.model_validate_json(
            dumps(clock.data)
        ) != _clock(attempt, expected, disposition):
            _fail("proof-conflict")
        intake_read = _intake_origin(
            installation, base, before, subject, effect, review, policy
        )
        reads = (*effect.reads, review.read, intake_read)
    fact = type(expected).model_validate_json(dumps(disposition.data))
    if (
        fact != expected
        or disposition.operation_id != _completion_id(subject, fact, restored)
        or disposition.actor.session != authority.origin.session
        or appended[0] != disposition
    ):
        _fail("proof-conflict")
    operation = _retained_operation(
        disposition,
        OperationOwner(
            actor=disposition.actor,
            binding=subject.binding,
            generation=subject.generation,
        ),
        _completion_kind(restored),
        appended[0].raw_record.removesuffix(b"\n"),
        _write_reads(subject, before, checkpoint, open_read, holder_read, reads),
        appended,
    )
    _authenticate_operation(operation, record, before, after, raw)
    return RecoveryReviewBasis(
        "restored" if restored else "activated",
        subject,
        policy.source.digest,
        policy.workflow.digest,
        review.source,
        review.record,
        review.capsule,
        review.row,
        marker,
        activated,
        clock,
        disposition,
        operation,
        (*operation.change.read_set, operation_read),
    )


def _held(error):
    if isinstance(error, RecoveryReviewHold):
        return error
    if isinstance(error, RecoveryHold):
        return RecoveryReviewHold(
            "proof-unavailable"
            if error.outcome == LocalOutcome.UNAVAILABLE
            else "proof-conflict"
        )
    if isinstance(error, (OSError, GitCommandError, _CheckpointUnavailable)):
        return RecoveryReviewHold("proof-unavailable")
    return RecoveryReviewHold("proof-conflict")


def read_recovery_review_basis(
    installation, *, snapshot, state, subject, before_sequence
):
    """Authenticate one immutable recovery Review disposition by exclusive cutoff."""
    try:
        return _historic(installation, snapshot, state, subject, before_sequence)
    except (
        OSError,
        GitCommandError,
        ValueError,
        KeyError,
        _CheckpointUnavailable,
    ) as error:
        return _held(error)


def qualify_current_recovery_review_basis(
    installation, *, checked, snapshot, state, binding
):
    """Requalify live holder, policy, Plan and target before exposing current proof."""
    try:
        view = _current(installation, checked, snapshot, state, binding)
        basis = _historic(
            installation, snapshot, state, view.subject, state.next_sequence
        )
        return _current_basis(view, basis)
    except (
        OSError,
        GitCommandError,
        ValueError,
        KeyError,
        _CheckpointUnavailable,
    ) as error:
        return _held(error)


def _current_basis(view, basis):
    if (
        basis.mode == "activated"
        and _current_effect(view).marker != basis.verification_event
    ):
        _fail("review-superseded")
    reads = _reads(view.subject.story, view.raw, view.holder.reads, basis.reads)
    repo, tree = view.installation.repository, view.snapshot.tree
    observed = repo.read_blobs(tree, tuple(read.path for read in reads[1:]))
    for read in reads[1:]:
        raw = observed[read.path]
        if raw is None:
            if read.digest is not None:
                _fail("proof-unavailable")
        elif sha256(raw).hexdigest() != read.digest or not repo.has_regular_blob(
            tree, read.path
        ):
            _fail("proof-conflict")
    return CurrentRecoveryReviewBasis(basis, view.holder, reads)


def _open(authority, binding):
    installation = authority.workspace.installation
    checked = preflight_policy(installation, ports=authority.ports)
    snapshot = installation.repository.tip()
    raw = _journal(installation, snapshot, authority.story)
    return installation, checked, snapshot, raw, _fold(raw)


def _command(installation, snapshot, operation, detail, *, pending=False):
    publication = PublicationOutcome.NOT_APPLICABLE
    if installation.store.planning_remote:
        publication = (
            PublicationOutcome.PENDING if pending else PublicationOutcome.VERIFIED
        )
    return OperationResult(
        CommandResult(
            operation_id=operation.operation_id,
            local=LocalOutcome.COMPLETED,
            publication=publication,
            evidence=(detail,),
        ),
        snapshot,
    )


def _failure(snapshot, binding, error):
    held = _held(error)
    return OperationResult(
        CommandResult(
            operation_id=binding.identity,
            local=held.outcome,
            evidence=(held.code,),
            pending=(held.code,),
        ),
        snapshot,
    )


def _review_rows(raw, subject, attempt):
    return [
        row
        for row in _events(raw)
        if row.type == RECORDED
        and (row.data.get("attempt"), row.data.get("generation"))
        == (attempt, subject.generation)
    ]


def record_recovery_review(authority, binding, submitted):
    """Retain a fresh and independent pass for an actual current managed rerun."""
    from aitm_core.reviews.activation import _apply
    from aitm_core.reviews.activation import _View as ActivationView

    installation, checked, snapshot, _, state = _open(authority, binding)
    try:
        view = _current(installation, checked, snapshot, state, binding)
        if submitted.verdict != "pass" or view.holder.mode != "rerun":
            _fail("live-authority-refused")
        effect = _current_effect(view)
        source = _source(view.subject, effect.receipt.capture_manifest)
        valid = _review_record(
            state,
            view.subject,
            view.holder.authority,
            source,
            submitted.record,
            submitted.responses,
            submitted.identities,
            effect.raw_manifest,
            view.policy,
            submitted.observation,
        )
        capsule = ReviewCapsule(
            record=valid.record_bytes,
            files=dict(valid.retained_files),
            source_bytes=effect.raw_manifest,
            identities=submitted.identities,
            execution_id=effect.execution.execution_id,
            execution_proof=effect.receipt.proof,
            policy_digest=view.policy.source.digest,
            observation=submitted.observation,
        )
        record = valid.record
        path = capsule_path(binding.scope.story, record.record_id)
        prior = _review_rows(view.raw, view.subject, binding.attempt)
        if prior:
            row = prior[0]
            if len(prior) != 1 or row.data["review_id"] != record.record_id:
                _fail("review-superseded")
            _, existing, _ = _capsule(installation, snapshot, row)
            if existing != capsule:
                _fail("proof-conflict")
            return _retained_intake(view, record.record_id, effect)
        if current_attempt(state).clock_mode != "active":
            _fail("live-authority-refused")
        fact = ReviewRecorded(
            attempt=record.attempt,
            generation=record.generation,
            source=view.subject.work_pin.work,
            review_id=record.record_id,
            verdict=record.verdict,
            reviewer_ref=record.reviewer.provenance,
            proof_refs=(path, effect.receipt.proof),
            capsule_digest=capsule.digest,
        )
        prior_reads = _validate_prior_findings(
            installation, snapshot, _events(view.raw), record
        )
        native = ActivationView(
            authority,
            view.policy,
            snapshot,
            binding,
            state,
            state.domains["lifecycle"],
            current_attempt(state),
            state.domains["evidence"],
            view.raw,
            {},
            PublicationOutcome.VERIFIED
            if installation.store.planning_remote
            else PublicationOutcome.NOT_APPLICABLE,
            checked,
        )

        def confirm():
            try:
                fresh = _same_view(view)
                return fresh.holder == view.holder and _current_effect(fresh) == effect
            except (OSError, GitCommandError, ValueError):
                return False

        return _apply(
            native,
            lambda _: [(RECORDED, fact, "verdict")],
            write=BlobWrite(path=path, content=capsule.content),
            still_current=confirm,
            extra_reads=_reads(
                binding.scope.story,
                view.raw,
                view.holder.reads,
                effect.reads,
                prior_reads,
            )[1:],
        )
    except (
        OSError,
        GitCommandError,
        ValueError,
        KeyError,
        _CheckpointUnavailable,
    ) as error:
        return _failure(snapshot, binding, error)


def _retained_intake(view, source, effect):
    rows = _review_rows(view.raw, view.subject, view.holder.authority.attempt)
    if len(rows) != 1 or rows[0].data.get("review_id") != source:
        _fail("proof-unavailable" if not rows else "review-superseded")
    review = _fresh_retained(
        view.installation,
        view.snapshot,
        view.state,
        view.subject,
        view.holder.authority,
        effect,
        rows[0],
        view.policy,
    )
    _intake_origin(
        view.installation,
        view.snapshot,
        view.raw,
        view.subject,
        effect,
        review,
        view.policy,
    )
    return _command(view.installation, view.snapshot, review.row, review.row.id)


def observe_recovery_intake(authority, binding, source):
    """Return the retained C73 operation. Evidence reconcile owns activation."""
    installation, checked, snapshot, _, state = _open(authority, binding)
    try:
        view = _current(installation, checked, snapshot, state, binding)
        if source is None or view.holder.mode != "rerun":
            _fail("live-authority-refused")
        return _retained_intake(view, source, _current_effect(view))
    except (
        OSError,
        GitCommandError,
        ValueError,
        KeyError,
        _CheckpointUnavailable,
    ) as error:
        return _failure(snapshot, binding, error)


def _candidate(view):
    subject, holder = view.subject, view.holder
    if holder.mode == "restore-stopped":
        old = _old(
            view.installation,
            view.snapshot,
            view.raw,
            view.policy,
            subject,
            holder.opened.checkpoint,
            holder.started,
        )
        _check_stopped_supersession(
            _events(view.raw), old, subject, holder.opened.checkpoint
        )
        return old.fact, old.reads
    attempt = current_attempt(view.state)
    if attempt.clock_mode != "active":
        _fail("live-authority-refused")
    effect = _current_effect(view)
    rows = _review_rows(view.raw, subject, holder.authority.attempt)
    if len(rows) != 1 or rows[0].data.get("verdict") != "pass":
        _fail("proof-unavailable" if not rows else "review-superseded")
    review = _fresh_retained(
        view.installation,
        view.snapshot,
        view.state,
        subject,
        holder.authority,
        effect,
        rows[0],
        view.policy,
    )
    intake_read = _intake_origin(
        view.installation, view.snapshot, view.raw, subject, effect, review, view.policy
    )
    return _activated(subject, review, effect, view.policy), (
        *effect.reads,
        review.read,
        intake_read,
    )


def _submit(authority, view):
    from datetime import UTC, datetime

    fact, source_reads = _candidate(view)
    subject, holder = view.subject, view.holder
    restored = holder.mode == "restore-stopped"
    context = EventContext(
        _completion_id(subject, fact, restored),
        authority.owner,
        datetime.now(UTC).isoformat(),
        view.policy.source.digest,
    )
    label = "reconstructed" if restored else "activated"
    rows = [(RECONSTRUCTED if restored else ACTIVATED, fact, label)]
    if not restored:
        event = SimpleNamespace(
            id=f"{context.operation}:{label}:{subject.story}", ts=context.stamp
        )
        rows.append((CLOCK, _clock(current_attempt(view.state), fact, event), "clock"))
    batch = tuple(
        _events(item)[0]
        for item in _append(context, view.state, view.raw, rows).records
    )
    reads = _reads(subject.story, view.raw, holder.reads, source_reads)
    operation = _retained_operation(
        batch[0],
        context.owner,
        _completion_kind(restored),
        batch[0].raw_record.removesuffix(b"\n"),
        reads,
        batch,
    )

    def confirm():
        try:
            fresh = _same_view(view)
            if fresh.holder != holder or _candidate(fresh) != (fact, source_reads):
                _fail("proof-conflict")
        except RecoveryReviewHold as error:
            raise RecoveryHold(error.code, error.outcome) from error

    command = _mutate(
        view.installation, operation, view.snapshot, confirm, authority.ports
    )
    if (
        command.local != LocalOutcome.COMPLETED
        or command.publication == PublicationOutcome.PENDING
    ):
        return OperationResult(command, view.installation.repository.tip())
    checked = preflight_policy(view.installation, ports=authority.ports)
    tip = view.installation.repository.tip()
    state = _fold(_journal(view.installation, tip, subject.story))
    accepted = qualify_current_recovery_review_basis(
        view.installation,
        checked=checked,
        snapshot=tip,
        state=state,
        binding=holder.binding,
    )
    if isinstance(accepted, RecoveryReviewHold):
        raise accepted
    if accepted.basis.operation != operation:
        _fail("proof-conflict")
    return _command(view.installation, tip, operation, accepted.basis.disposition.id)


def _resume(installation, snapshot, state, binding, authority):
    from aitm_core.models.attempts import AttemptReopened

    raw = _journal(installation, snapshot, binding.scope.story)
    rows = _events(raw)
    holders = [
        row
        for row in rows
        if row.type == "core.session.started"
        and row.data.get("binding") == binding.identity
    ]
    if len(holders) != 1:
        _fail("publication-pending")
    held = holders[0]
    reopened = _row(rows, held.data["consumption"]["reopen_event"])
    original = AttemptReopened.model_validate_json(dumps(reopened.data)).authority
    close = original.origin
    subject = RecoveryReviewSubject(
        binding.scope.story,
        original.authority_id,
        close.closure_event,
        reopened.id,
        held.id,
        binding.generation,
        binding.identity,
        _checkpoint_pin(
            installation, snapshot, binding.scope.story, close.close_operation
        ),
    )
    recovered = _historic(installation, snapshot, state, subject, state.next_sequence)
    if (
        Publisher(installation, authority.ports)
        .publish(recovered.operation.operation_id)
        .status
        != PublicationStatus.PUBLISHED
    ):
        return _command(
            installation,
            snapshot,
            recovered.operation,
            "publication-pending",
            pending=True,
        )
    _, checked, snapshot, _, state = _open(authority, binding)
    result = qualify_current_recovery_review_basis(
        installation,
        checked=checked,
        snapshot=snapshot,
        state=state,
        binding=binding,
    )
    if isinstance(result, RecoveryReviewHold):
        raise result
    return _command(
        installation, snapshot, result.basis.operation, result.basis.disposition.id
    )


def _checkpoint_pin(installation, snapshot, story, identity):
    from aitm_core.signoff import CloseReceipt, _close_path

    path = _close_path(story, identity)
    raw = installation.repository.read_blobs(snapshot.tree, (path,))[path]
    if raw is None:
        _fail("proof-unavailable")
    pin = CloseReceipt.model_validate_json(raw).recovery_work
    if pin is None:
        _fail("proof-conflict")
    return pin


def reconcile_recovery_review(authority, binding):
    """Activate or reconstruct the exact recovery review once under fresh custody."""
    with authority.workspace.lock():
        installation, checked, snapshot, _, state = _open(authority, binding)
        try:
            if not _shared_ready(installation, checked, snapshot):
                try:
                    return _resume(installation, snapshot, state, binding, authority)
                except RecoveryReviewHold as error:
                    if error.code == "proof-unavailable":
                        _fail("publication-pending")
                    raise
            view = _current(installation, checked, snapshot, state, binding)
            result = read_recovery_review_basis(
                installation,
                snapshot=snapshot,
                state=state,
                subject=view.subject,
                before_sequence=state.next_sequence,
            )
            if isinstance(result, RecoveryReviewHold):
                if result.code != "proof-unavailable":
                    raise result
                # An existing disposition with missing evidence must never be replaced.
                if any(
                    row.type in (RECONSTRUCTED, ACTIVATED)
                    and row.data.get("generation") == binding.generation
                    for row in _events(view.raw)
                ):
                    raise result
                return _submit(authority, view)
            _current_basis(view, result)
            return _command(
                installation, snapshot, result.operation, result.disposition.id
            )
        except (
            OSError,
            GitCommandError,
            ValueError,
            KeyError,
            _CheckpointUnavailable,
        ) as error:
            return _failure(snapshot, binding, error)
