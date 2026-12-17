"""Observe an ordinary Git result under scoped recovery and authenticate both closes."""

from dataclasses import dataclass, replace
from datetime import UTC, datetime
from hashlib import sha256
from json import dumps
from typing import TYPE_CHECKING, Literal

from aitm_core.delivery.observe import (
    DeliveryInputs,
    DeliveryObservation,
    observe_delivery,
    verify_integration,
)
from aitm_core.delivery.proofs import (
    DeliveryReview,
    RecoveryDeliveryReference,
    VerifiedDeliveryProof,
)
from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import AttemptClosed
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.evidence import DeliveryVerified
from aitm_core.models.operations import (
    BlobWrite,
    OperationOwner,
    ReadExpectation,
    story_event_path,
)
from aitm_core.recovery import (
    RecoveryHold,
    _authenticate_operation,
    _id,
    _origin,
    _reads,
)
from aitm_core.recovery_binding import read_evidence_holder
from aitm_core.recovery_terminal import _CheckpointUnavailable, _plan_pin, _regular
from aitm_core.relationships import EventContext
from aitm_core.reviews.activation import _View
from aitm_core.reviews.recovery import (
    RecoveryReviewHold,
    RecoveryReviewSubject,
    read_recovery_review_basis,
)
from aitm_core.reviews.source import capsule_path
from aitm_core.rules.trips import _append, current_attempt, expansion_child
from aitm_core.services import mutate, preflight_policy
from aitm_core.store.backend import OperationResult
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.objects import GitCommandError, UnknownTree
from aitm_core.store.publication import PublicationStatus, Publisher
from aitm_core.verification.recovery import (
    _events,
    _original_checkpoint,
    _original_custody,
    _original_policy,
    _retained_operation,
)

if TYPE_CHECKING:
    from aitm_core.models.events import EventEnvelope
    from aitm_core.models.operations import Operation
    from aitm_core.recovery_binding import EvidenceHolderBasis
    from aitm_core.recovery_terminal import TerminalCheckpoint
    from aitm_core.reviews.recovery import RecoveryReviewBasis
    from aitm_core.signoff import CloseReceipt
    from aitm_core.store.backend import Snapshot


@dataclass(frozen=True, slots=True)
class RecoveryCloseoutHold(ValueError):
    code: Literal[
        "proof-unavailable",
        "proof-conflict",
        "publication-pending",
        "live-authority-refused",
        "local-delivery-result-advanced",
    ]

    @property
    def outcome(self):
        return (
            LocalOutcome.UNAVAILABLE
            if self.code
            in (
                "proof-unavailable",
                "publication-pending",
                "local-delivery-result-advanced",
            )
            else LocalOutcome.REFUSED
        )

    def __str__(self):
        return self.code


@dataclass(frozen=True, slots=True)
class RecoveryDeliveryView(_View):
    holder: "EvidenceHolderBasis"
    recovery: "RecoveryReviewBasis"
    reads: tuple[ReadExpectation, ...]

    @property
    def installation(self):
        return self.authority.workspace.installation


@dataclass(frozen=True, slots=True)
class _Delivery:
    proof: VerifiedDeliveryProof
    event: "EventEnvelope"
    operation: "Operation"
    reads: tuple[ReadExpectation, ...]


@dataclass(frozen=True, slots=True)
class RecoveryDeliveredClose:
    receipt: "CloseReceipt"
    closure: "EventEnvelope"
    operation: "Operation"
    terminal: "EventEnvelope"
    session_end: "EventEnvelope"
    clock: "EventEnvelope | None"
    delivery: VerifiedDeliveryProof
    origin: "Snapshot"


@dataclass(frozen=True, slots=True)
class RecoveryCloseoutHistory:
    original: "TerminalCheckpoint"
    delivered: RecoveryDeliveredClose | None


def _hold(code):
    raise RecoveryCloseoutHold(code)


def recovery_clock_eligible(mode, clock):
    return (mode, clock) in {
        ("activated", "review-stopped"),
        ("restored", "terminal-closed"),
    }


def _fold(raw):
    return fold(raw.splitlines(keepends=True), core_reducers())


def _one(rows, *, absent="proof-unavailable"):
    if len(rows) != 1:
        _hold("proof-conflict" if rows else absent)
    return rows[0]


def _failure(error):
    if isinstance(error, RecoveryCloseoutHold):
        return error
    if isinstance(error, RecoveryReviewHold):
        return RecoveryCloseoutHold(
            error.code
            if error.code
            in {"proof-unavailable", "publication-pending", "live-authority-refused"}
            else "proof-conflict"
        )
    if isinstance(error, RecoveryHold):
        return RecoveryCloseoutHold(
            "proof-unavailable"
            if error.outcome == LocalOutcome.UNAVAILABLE
            else "proof-conflict"
        )
    if isinstance(
        error, (OSError, GitCommandError, UnknownTree, _CheckpointUnavailable)
    ):
        return RecoveryCloseoutHold("proof-unavailable")
    return RecoveryCloseoutHold("proof-conflict")


def _publication(installation, checked, snapshot):
    if installation.store.planning_remote is None:
        return PublicationOutcome.NOT_APPLICABLE
    shared = checked.views.shared
    if (
        shared is None
        or shared.status != ContinuityStatus.VERIFIED
        or shared.valid_tip != snapshot.revision
    ):
        _hold("publication-pending")
    return PublicationOutcome.VERIFIED


def _regular_reads(repo, tree, reads):
    raw = repo.read_blobs(tree, tuple(item.path for item in reads))
    for read in reads:
        value = raw[read.path]
        digest = sha256(value).hexdigest() if value is not None else None
        if value is None and read.digest is not None:
            _hold("proof-unavailable")
        if (
            digest != read.digest
            or value is not None
            and not repo.has_regular_blob(tree, read.path)
        ):
            _hold("proof-conflict")


def _policy_current(installation, policy, pin):
    repo = installation.repository
    original = _original_policy(installation, pin)
    ref = installation.store.code_default_ref
    commit = repo.require_direct_ref(ref)
    tree = repo.read_tree(commit).tree
    if (
        (policy.revision, policy.tree, policy.source, policy.workflow)
        != (commit, tree, original.source, original.workflow)
        or any(
            _regular(repo, tree, value.path) != value.content
            for value in (original.source, original.workflow)
        )
        or repo.require_direct_ref(ref) != commit
    ):
        _hold("live-authority-refused")


def _review(installation, snapshot, state, subject, cutoff):
    result = read_recovery_review_basis(
        installation,
        snapshot=snapshot,
        state=state,
        subject=subject,
        before_sequence=cutoff,
    )
    if isinstance(result, RecoveryReviewHold):
        raise _failure(result)
    return result


def load_recovery_view(authority, binding, capability, *, checked=None, snapshot=None):
    from aitm_core.reducers.evidence import EvidenceState

    installation = authority.workspace.installation
    repo, number = installation.repository, authority.story
    checked = checked or preflight_policy(installation, ports=authority.ports)
    snapshot = snapshot or repo.tip()
    publication = _publication(installation, checked, snapshot)
    policy = checked.policy
    if (
        policy is None
        or checked.outcome != LocalOutcome.COMPLETED
        or repo.tip() != snapshot
    ):
        _hold("live-authority-refused")
    raw = _regular(repo, snapshot.tree, story_event_path(number))
    state = _fold(raw)
    life = state.domains["lifecycle"]
    active = current_attempt(state)
    holder = read_evidence_holder(
        installation,
        checked=checked,
        snapshot=snapshot,
        state=state,
        binding=binding,
        capability=capability,
    )
    if (
        isinstance(holder, RecoveryHold)
        or active is None
        or active.closed
        or life.kind not in {"story", "defect"}
        or installation.code_remote is not None
        or expansion_child(state, active.started.attempt) is not None
    ):
        _hold("live-authority-refused")
    pin = holder.work_pin
    _policy_current(installation, policy, pin)
    if _plan_pin(repo, snapshot.tree, life, active, raw) != pin.plan:
        _hold("live-authority-refused")
    subject = RecoveryReviewSubject.from_holder(holder)
    review = _review(installation, snapshot, state, subject, state.next_sequence)
    if (
        (holder.mode, review.mode)
        not in {("rerun", "activated"), ("restore-stopped", "restored")}
        or not recovery_clock_eligible(review.mode, active.clock_mode)
        or life.delivery_target != pin.target
        or (
            review.source.repository,
            review.source.scope,
            review.source.base,
            review.source.head,
            review.source.tree,
        )
        != (
            pin.repository,
            pin.target.ref,
            pin.baseline.commit,
            pin.work.commit,
            pin.work.tree,
        )
    ):
        _hold("live-authority-refused")
    reads = _reads(number, raw, holder.reads, review.reads)
    _regular_reads(repo, snapshot.tree, reads)
    cid = review.record.record_id
    return RecoveryDeliveryView(
        authority,
        policy,
        snapshot,
        binding,
        state,
        life,
        active,
        state.domains.get("evidence", EvidenceState(number)),
        raw,
        {cid: (review.capsule.content, review.capsule)},
        publication,
        checked,
        holder,
        review,
        reads,
    )


def reference(basis):
    subject = basis.subject
    return RecoveryDeliveryReference(
        authority_id=subject.authority_id,
        close_event=subject.close_event,
        reopen_event=subject.reopen_event,
        holder_event=subject.holder_event,
        binding=subject.binding,
        disposition_event=basis.disposition.id,
        mode=basis.mode,
    )


def _delivery_review(basis):
    source = basis.source
    refs = tuple(basis.activation.data.get("proof_refs") or ())
    return DeliveryReview(
        story=basis.subject.story,
        attempt=basis.record.attempt,
        generation=basis.subject.generation,
        review_id=basis.record.record_id,
        activation_event=basis.activation.id,
        capsule_digest=sha256(basis.capsule.content).hexdigest(),
        policy_digest=basis.policy_digest,
        activation_capture=basis.activation.data["activation_capture"],
        reviewed=source,
        proof_refs=(*refs, f"recovery-review:{basis.disposition.id}"),
        recovery=reference(basis),
    )


def _inputs(proof):
    return DeliveryInputs(
        target=proof.target,
        previous_target=proof.previous_target,
        merge_base=proof.merge_base,
        method=proof.method,
        review=proof.review,
    )


def _observation(view, review, merge_base, method):
    if review.review_id != view.recovery.record.record_id:
        _hold("live-authority-refused")
    pin = view.holder.work_pin
    inputs = DeliveryInputs(
        target=pin.target,
        previous_target=review.reviewed.base,
        merge_base=merge_base,
        method=method,
        review=review,
    )
    result = observe_delivery(view.repo, inputs)
    if result.proof is None:
        _hold(
            "live-authority-refused"
            if result.status == "refused"
            else "proof-unavailable"
        )
    return result.proof


def _operation_id(proof):
    return _id("recovery-delivery", [proof.review.recovery.binding, proof.digest])


def _delivery_read_set(number, raw, proof, basis):
    from aitm_core.delivery.record import delivery_proof_path

    capsule = ReadExpectation(
        path=capsule_path(number, proof.review.review_id),
        digest=proof.review.capsule_digest,
    )
    receipt = ReadExpectation(
        path=delivery_proof_path(number, proof.digest), digest=None
    )
    return _reads(number, raw, (capsule, receipt), basis.reads)


def _facts(state, attempt):
    evidence = state.domains["evidence"]
    if any(
        row.payload.attempt == attempt
        for row in evidence.facts.get("core.delivery.admitted", ())
    ):
        _hold("proof-conflict")
    return tuple(
        row.envelope
        for row in evidence.facts.get("core.delivery.verified", ())
        if row.payload.attempt == attempt
    )


def _write_delivery(view, proof):
    from aitm_core.delivery.record import _verified_fact, delivery_proof_path

    path = delivery_proof_path(view.story, proof.digest)
    reads = _delivery_read_set(view.story, view.raw, proof, view.recovery)
    operation_id = _operation_id(proof)
    ctx = EventContext(
        operation_id,
        view.authority.owner,
        datetime.now(UTC).isoformat(),
        view.policy.source.digest,
    )
    append = _append(
        ctx,
        view.state,
        view.raw,
        [("core.delivery.verified", _verified_fact(proof), "delivery")],
        include_null_data=True,
    )
    event = _events(append.records[0])[0]
    operation = _retained_operation(
        event,
        view.authority.owner,
        "delivery.observe",
        proof.content,
        reads,
        (event,),
        writes=(BlobWrite(path=path, content=proof.content),),
    )

    def authorize(owner, change):
        from aitm_core.models.operations import AuthorityOrigin, WriteAuthorization

        allowed = (owner, change) == (operation.owner, operation.change)
        if allowed:
            try:
                current = load_recovery_view(
                    view.authority,
                    view.binding,
                    "delivery-observation",
                    checked=view.checked,
                    snapshot=view.snapshot,
                )
                allowed = (
                    current.recovery == view.recovery
                    and current.reads == view.reads
                    and _observation(
                        current,
                        _delivery_review(current.recovery),
                        proof.merge_base,
                        proof.method,
                    )
                    == proof
                )
            except (OSError, GitCommandError, ValueError) as error:
                return WriteAuthorization(
                    allowed=False,
                    origin=AuthorityOrigin.REGISTERED,
                    reason=str(_failure(error)),
                )
        return WriteAuthorization(allowed=allowed, origin=AuthorityOrigin.REGISTERED)

    return mutate(
        view.installation,
        operation,
        view.snapshot,
        ports=replace(view.authority.ports, write_authorization=authorize),
    )


def _result(
    installation,
    snapshot,
    identity,
    evidence,
    *,
    local=LocalOutcome.COMPLETED,
    publication=None,
    recovery=None,
):
    if publication is None:
        publication = (
            PublicationOutcome.VERIFIED
            if installation.store.planning_remote
            else PublicationOutcome.NOT_APPLICABLE
        )
    return OperationResult(
        CommandResult(
            operation_id=identity,
            local=local,
            publication=publication,
            evidence=(evidence,),
            recovery=recovery,
        ),
        snapshot,
        evidence,
    )


def _coordinates(repo, snapshot, number, recovery):
    from aitm_core.signoff import CloseReceipt, _close_path

    raw = _regular(repo, snapshot.tree, story_event_path(number))
    facts = _events(raw)
    original = _one([event for event in facts if event.id == recovery.close_event])
    holder = _one([event for event in facts if event.id == recovery.holder_event])
    proof = CloseReceipt.model_validate_json(
        _regular(repo, snapshot.tree, _close_path(number, original.operation_id))
    )
    if (
        proof.recovery_work is None
        or original.type != "core.attempt.closed"
        or holder.type != "core.session.started"
    ):
        _hold("proof-conflict")
    return RecoveryReviewSubject(
        number,
        recovery.authority_id,
        original.id,
        recovery.reopen_event,
        holder.id,
        holder.data["generation"],
        recovery.binding,
        proof.recovery_work,
    )


def _historical_delivery(installation, snapshot, state, event, subject=None):
    from aitm_core.delivery.record import delivery_proof_path, read_delivery_proof

    repo, number = installation.repository, event.story
    journal = story_event_path(number)
    raw = _regular(repo, snapshot.tree, journal)
    fact = DeliveryVerified.model_validate_json(dumps(event.data))
    if not fact.receipt_digest:
        _hold("proof-conflict")
    path = delivery_proof_path(number, fact.receipt_digest)
    proof = read_delivery_proof(_regular(repo, snapshot.tree, path), fact)
    if proof is None or proof.review.recovery is None or proof.result is None:
        _hold("proof-conflict")
    recovery = proof.review.recovery
    if subject is None:
        subject = _coordinates(repo, snapshot, number, recovery)
    basis = _review(installation, snapshot, state, subject, event.sequence)
    previous, current = proof.previous_target, proof.result.commit
    expected_ref = f"git-reflog:{proof.target.ref}:{previous}:{current}"
    if (
        proof.review != _delivery_review(basis)
        or proof.target != subject.work_pin.target
        or proof.proof_refs != (expected_ref,)
        or event.operation_id != _operation_id(proof)
    ):
        _hold("proof-conflict")
    observed = verify_integration(
        repo,
        _inputs(proof),
        DeliveryObservation(
            target=proof.target,
            previous=previous,
            result=current,
            method=proof.method,
            authority="git-reflog",
            proof_refs=proof.proof_refs,
        ),
    )
    if observed.proof != proof:
        _hold(
            "proof-unavailable"
            if observed.status == "unavailable"
            else "proof-conflict"
        )
    record, before, after, record_read = _origin(
        installation, snapshot, number, event.operation_id
    )
    parent = repo.read_tree(record.base)
    reads = _delivery_read_set(number, before, proof, basis)
    _regular_reads(repo, parent.tree, reads)
    origin = repo.record_origin(snapshot, record_read.path)
    session = _one(
        [row for row in _events(before) if row.id == subject.holder_event]
    ).data["session"]
    if _regular(repo, origin.tree, path) != proof.content or (
        event.actor.kind,
        event.actor.harness,
        event.actor.session,
    ) != ("tool", "aitm-cli", session):
        _hold("proof-conflict")
    operation = _retained_operation(
        event,
        OperationOwner(
            actor=event.actor, binding=subject.binding, generation=subject.generation
        ),
        "delivery.observe",
        proof.content,
        reads,
        (event,),
        writes=(BlobWrite(path=path, content=proof.content),),
    )
    _authenticate_operation(operation, record, before, after, raw)
    return _Delivery(
        proof,
        event,
        operation,
        (
            *(read for read in reads[1:] if read.path != path),
            record_read,
            ReadExpectation(path=path, digest=proof.digest),
        ),
    )


def _republish(authority, operation, verify):
    """Resume the exact already-authorized operation under anchored publication."""
    installation = authority.workspace.installation
    repo = installation.repository
    snapshot = repo.tip()
    if installation.store.planning_remote is not None:
        checked = preflight_policy(installation, ports=authority.ports)
        try:
            _publication(installation, checked, snapshot)
        except RecoveryCloseoutHold:
            pub = Publisher(installation, authority.ports)
            retained = pub.request(operation.operation_id)
            if retained != operation:
                _hold("proof-conflict")
            published = pub.publish(operation.operation_id)
            if published.status != PublicationStatus.PUBLISHED:
                return _result(
                    installation,
                    repo.tip(),
                    operation.operation_id,
                    "publication-pending",
                    publication=PublicationOutcome.PENDING,
                    recovery=published.recovery_ref,
                )
            checked = preflight_policy(installation, ports=authority.ports)
            snapshot = repo.tip()
            _publication(installation, checked, snapshot)
    if verify(snapshot) != operation:
        _hold("proof-conflict")
    return _result(
        installation,
        snapshot,
        operation.operation_id,
        "Retained exact recovery operation.",
    )


def record_recovery_delivery(authority, binding, review_id, merge_base, method):
    installation = authority.workspace.installation
    repo, number = installation.repository, authority.story
    journal = story_event_path(number)

    def retained(snapshot):
        state = _fold(_regular(repo, snapshot.tree, journal))
        old = _facts(state, binding.attempt)
        if not old:
            return None
        delivered = _historical_delivery(installation, snapshot, state, _one(old))
        proof = delivered.proof
        if (
            proof.review.recovery.binding,
            proof.review.recovery.authority_id,
            proof.review.generation,
        ) != (binding.identity, binding.recovery_authority, binding.generation) or (
            proof.review.review_id,
            proof.merge_base,
            proof.method,
        ) != (review_id, merge_base, method):
            _hold("proof-conflict")
        return delivered.operation

    try:
        if (
            method not in {"fast-forward", "merge"}
            or "delivery-observation" not in binding.capabilities
        ):
            _hold("live-authority-refused")
        operation = retained(repo.tip())
        if operation is not None:
            return _republish(authority, operation, retained)
        view = load_recovery_view(authority, binding, "delivery-observation")
        if view.recovery.record.record_id != review_id:
            _hold("live-authority-refused")
        proof = _observation(view, _delivery_review(view.recovery), merge_base, method)
        result = _write_delivery(view, proof)
        if (
            result.command.local == LocalOutcome.COMPLETED
            and result.command.publication != PublicationOutcome.PENDING
        ):
            operation = retained(repo.tip())
            if (
                operation is None
                or operation.operation_id != result.command.operation_id
            ):
                _hold("proof-conflict")
        if result.command.local == LocalOutcome.REFUSED and result.reason:
            return replace(
                result,
                command=result.command.model_copy(
                    update={"evidence": (*result.command.evidence, result.reason)}
                ),
            )
        return result
    except (OSError, GitCommandError, ValueError, KeyError) as error:
        hold = _failure(error)
        return _result(
            installation,
            repo.tip(),
            _id("recovery-delivery-hold", [binding.identity, review_id]),
            hold.code,
            local=hold.outcome,
            publication=(
                PublicationOutcome.PENDING
                if hold.code == "publication-pending"
                else PublicationOutcome.NOT_APPLICABLE
            ),
        )


def inspect_recovery_close_evidence(view):
    """Resolve the exact verified result and live recovery hold under C42."""
    from aitm_core.evidence import CloseEvidence

    old = _facts(view.state, view.binding.attempt)
    observed = _historical_delivery(
        view.installation,
        view.snapshot,
        view.state,
        _one(old),
        view.recovery.subject,
    )
    proof = observed.proof
    if proof.review != _delivery_review(view.recovery):
        _hold("proof-conflict")
    result = proof.result.commit
    current = view.repo.require_direct_ref(proof.target.ref)
    if current != result:
        _hold(
            "local-delivery-result-advanced"
            if view.repo.is_ancestor(result, current) is True
            else "live-authority-refused"
        )
    if observe_delivery(view.repo, _inputs(proof)).proof != proof:
        _hold("live-authority-refused")
    reads = _reads(view.story, view.raw, view.recovery.reads, observed.reads)[1:]
    return CloseEvidence(
        proof=proof,
        reads=reads,
        proof_refs=(
            f"recovery-review:{view.recovery.disposition.id}",
            f"recovery-delivery:{observed.event.id}",
        ),
    )


def read_recovery_closeouts(installation, *, snapshot, state, subject, before_sequence):
    """Authenticate original and replacement close operations by exclusive cutoff."""
    if (
        type(before_sequence) is not int
        or not 1 <= before_sequence <= state.next_sequence
    ):
        return RecoveryCloseoutHold("proof-conflict")
    try:
        return _history(installation, snapshot, state, subject, before_sequence)
    except (OSError, GitCommandError, ValueError, KeyError) as error:
        return _failure(error)


def authorize_recovery_close(view, retro, basis):
    from aitm_core.models.operations import AuthorityOrigin, WriteAuthorization
    from aitm_core.store.workspace import read_stable_workspace

    try:
        current = load_recovery_view(
            view.authority,
            view.binding,
            "signoff",
            checked=view.checked,
            snapshot=view.snapshot,
        )
        if (
            read_stable_workspace(view.repo.root, retro.path)[0] != retro.content
            or current.recovery != view.recovery
            or current.reads != view.reads
            or inspect_recovery_close_evidence(current) != basis
        ):
            _hold("live-authority-refused")
    except (OSError, GitCommandError, ValueError, KeyError) as error:
        return WriteAuthorization(
            allowed=False,
            origin=AuthorityOrigin.REGISTERED,
            reason=_failure(error).code,
        )
    return WriteAuthorization(allowed=True, origin=AuthorityOrigin.REGISTERED)


def _historical_close(installation, snapshot, state, subject, closure, rows):
    from types import SimpleNamespace

    from aitm_core.models.attempts import ClockChanged
    from aitm_core.models.evidence import ActionScope, OutcomeRecorded, SessionEnded
    from aitm_core.models.lifecycle import Signoff, StateChange
    from aitm_core.signoff import (
        CloseReceipt,
        RetroInput,
        _close_path,
        _close_references,
        _identity,
    )

    repo, number, identity = (
        installation.repository,
        subject.story,
        closure.operation_id,
    )
    journal, path = story_event_path(number), _close_path(number, identity)
    raw = _regular(repo, snapshot.tree, journal)
    content = _regular(repo, snapshot.tree, path)
    receipt = CloseReceipt.model_validate_json(content)
    if receipt.housekeeping:
        from aitm_core.housekeeping.routes import retained

        retained(repo, snapshot, receipt)
    if (
        receipt.content != content
        or receipt.recovery_delivery is None
        or (receipt.story, receipt.operation, receipt.disposition, receipt.generation)
        != (number, identity, "delivered", subject.generation)
    ):
        _hold("proof-conflict")
    record, before, after, record_read = _origin(
        installation, snapshot, number, identity
    )
    origin = repo.record_origin(snapshot, record_read.path)
    parent = repo.read_tree(record.base)
    basis = _review(installation, snapshot, state, subject, closure.sequence)
    if (
        receipt.recovery_delivery != reference(basis)
        or receipt.policy != basis.policy_digest
    ):
        _hold("proof-conflict")
    delta = _events(after[len(before.removesuffix(b"\n") + b"\n") :])
    expected = (
        "core.signoff.recorded",
        "core.outcome.recorded",
        "core.state.changed",
        "core.attempt.closed",
    )
    if basis.mode == "activated":
        expected += ("core.attempt.clock.changed",)
    expected += ("core.session.ended",)
    if tuple(row.type for row in delta) != (
        *expected,
        *("core.action.pending" for _ in receipt.pending_actions),
    ):
        _hold("proof-conflict")
    if delta[3] != closure or any(
        row.actor != delta[0].actor or row.policy_digest != receipt.policy
        for row in delta
    ):
        _hold("proof-conflict")

    prior = _fold(before)
    active = current_attempt(prior)
    held = _one([row for row in rows if row.id == subject.holder_event])
    actor = delta[0].actor
    life = prior.domains["lifecycle"]
    if (
        active is None
        or active.closed
        or not recovery_clock_eligible(basis.mode, active.clock_mode)
        or (active.started.attempt, active.generation, active.binding)
        != (receipt.attempt, receipt.generation, subject.binding)
        or (actor.kind, actor.harness, actor.session)
        != ("tool", "aitm-cli", held.data["session"])
        or (receipt.author.kind, receipt.author.harness, receipt.author.session)
        != ("agent", "aitm-cli", actor.session)
    ):
        _hold("proof-conflict")
    observed = _historical_delivery(
        installation,
        snapshot,
        state,
        _one(_facts(prior, receipt.attempt)),
        subject,
    )
    if observed.proof.digest != receipt.delivery_digest:
        _hold("proof-conflict")
    origin_retro = _regular(repo, origin.tree, receipt.retro)
    current_retro = _regular(repo, snapshot.tree, receipt.retro)
    if (
        origin_retro != current_retro
        or sha256(origin_retro).hexdigest() != receipt.retro_digest
        or _regular(repo, origin.tree, path) != content
    ):
        _hold("proof-conflict")
    retro = RetroInput(
        story=number,
        path=receipt.retro,
        content=origin_retro,
        confidence=receipt.confidence,
        by=receipt.author,
    )
    if _identity(SimpleNamespace(attempt=active), retro) != identity:
        _hold("proof-conflict")
    signed, outcome, terminal = delta[:3]
    signed_fact = Signoff.model_validate_json(dumps(signed.data))
    outcome_fact = OutcomeRecorded.model_validate_json(dumps(outcome.data))
    transition = StateChange.model_validate_json(dumps(terminal.data))
    stopped = AttemptClosed.model_validate_json(dumps(closure.data))
    ended = delta[len(expected) - 1]
    end_fact = SessionEnded.model_validate_json(dumps(ended.data))
    references = _close_references(
        SimpleNamespace(life=life),
        (
            f"recovery-review:{basis.disposition.id}",
            f"recovery-delivery:{observed.event.id}",
        ),
        receipt.retro,
        receipt.retro_digest,
        path,
    )
    if (
        receipt.proof_refs != references
        or signed_fact
        != Signoff(
            retro=receipt.retro,
            confidence=receipt.confidence,
            verdict="delivered",
            by=receipt.author,
        )
        or (
            outcome_fact.phase,
            outcome_fact.workflow,
            outcome_fact.disposition,
            outcome_fact.proof_refs,
        )
        != (
            "close",
            receipt.workflow,
            "delivered",
            (*references, f"close-receipt:{sha256(content).hexdigest()}"),
        )
        or (
            transition.from_state,
            transition.to_state,
            transition.attempt,
            transition.disposition,
            transition.edge.kind,
        )
        != (
            life.workflow_state,
            receipt.workflow,
            receipt.attempt,
            "delivered",
            "terminal",
        )
        or (
            stopped.attempt,
            stopped.generation,
            stopped.from_clock,
            stopped.disposition,
            stopped.reason,
        )
        != (
            receipt.attempt,
            receipt.generation,
            active.clock_mode,
            "delivered",
            "signoff",
        )
        or end_fact
        != SessionEnded(
            session=actor.session,
            generation=receipt.generation,
            attempt=receipt.attempt,
            binding=subject.binding,
            reason="signoff",
        )
    ):
        _hold("proof-conflict")
    clock = delta[4] if basis.mode == "activated" else None
    if clock is not None:
        span = ClockChanged.model_validate_json(dumps(clock.data))
        if (span.cause_event_id, span.from_mode, span.to_mode, span.used_millis) != (
            closure.id,
            "review-stopped",
            "terminal-closed",
            active.used_millis,
        ):
            _hold("proof-conflict")
    pending = []
    for row, scope in zip(delta[len(expected) :], receipt.pending_actions, strict=True):
        label = f"{identity}:action:{scope.action_id}:{number}"
        if row.id != label or ActionScope.model_validate_json(dumps(row.data)) != scope:
            _hold("proof-conflict")
        pending.append(label)

    prior_retro = repo.read_blobs(parent.tree, (receipt.retro,))[receipt.retro]
    if prior_retro not in (None, origin_retro):
        _hold("proof-conflict")
    reads = _reads(
        number,
        before,
        (
            ReadExpectation(
                path=receipt.retro,
                digest=sha256(prior_retro).hexdigest()
                if prior_retro is not None
                else None,
            ),
            ReadExpectation(path=path, digest=None),
        ),
        basis.reads,
        observed.reads,
        receipt.recovery_guard_reads,
    )
    _regular_reads(repo, parent.tree, reads)
    writes = (BlobWrite(path=path, content=content),)
    if prior_retro is None:
        writes += (BlobWrite(path=receipt.retro, content=origin_retro),)
    operation = _retained_operation(
        signed,
        OperationOwner(
            actor=actor, binding=subject.binding, generation=subject.generation
        ),
        "closeout.signoff",
        content,
        reads,
        delta,
        writes=writes,
    ).model_copy(update={"pending_actions": tuple(pending)})
    _authenticate_operation(operation, record, before, after, raw)
    return RecoveryDeliveredClose(
        receipt, closure, operation, terminal, ended, clock, observed.proof, origin
    )


def _history(installation, snapshot, state, subject, cutoff):
    repo, pin = installation.repository, subject.work_pin
    if (
        state.story_id != subject.story
        or repo.ref != installation.store.planning_ref
        or (pin.authority_store, pin.authority_ref, pin.repository)
        != (
            installation.store.store_uuid,
            installation.store.planning_ref,
            installation.code_repository,
        )
        or repo.read_tree(snapshot.revision) != snapshot
    ):
        _hold("proof-conflict")
    raw = _regular(repo, snapshot.tree, story_event_path(subject.story))
    if _fold(raw) != state:
        _hold("proof-conflict")
    events = _events(raw)
    prefix = tuple(row for row in events if row.sequence < cutoff)
    close = _one([row for row in prefix if row.id == subject.close_event])
    if close.type != "core.attempt.closed":
        _hold("proof-conflict")
    policy = _original_policy(installation, pin)
    original = _original_checkpoint(installation, snapshot, raw, close, subject, policy)
    later = [
        event
        for event in prefix
        if event.type == "core.attempt.closed"
        and event.sequence > close.sequence
        and event.data.get("attempt") == original.receipt.attempt
    ]
    if not later:
        holder = _one([row for row in events if row.id == subject.holder_event])
        mode = holder.data.get("consumption", {}).get("mode")
        if mode not in {"rerun", "restore-stopped"}:
            _hold("proof-conflict")
        authenticated, *_ = _original_custody(
            installation,
            snapshot,
            raw,
            events,
            subject,
            policy,
            expected_mode=mode,
        )
        return RecoveryCloseoutHistory(authenticated, None)
    closure = _one(later)
    delivered = _historical_close(
        installation, snapshot, state, subject, closure, prefix
    )
    if (
        delivered.receipt.retro == original.receipt.retro
        or delivered.receipt.operation == original.receipt.operation
    ):
        _hold("proof-conflict")
    return RecoveryCloseoutHistory(original, delivered)


def sign_recovery(authority, binding, retro):
    from types import SimpleNamespace

    from aitm_core.signoff import CloseReceipt, _close_path, _identity, _sign

    installation, number = authority.workspace.installation, authority.story
    repo = installation.repository
    journal = story_event_path(number)
    identity = _identity(
        SimpleNamespace(
            attempt=SimpleNamespace(
                started=SimpleNamespace(attempt=binding.attempt),
                generation=binding.generation,
            )
        ),
        retro,
    )
    path = _close_path(number, identity)

    def retained(snapshot):
        raw = repo.read_blobs(snapshot.tree, (path,))[path]
        if raw is None:
            return None
        receipt = CloseReceipt.model_validate_json(raw)
        link = receipt.recovery_delivery
        if (
            link is None
            or (link.binding, link.authority_id, receipt.generation, receipt.author)
            != (
                binding.identity,
                binding.recovery_authority,
                binding.generation,
                retro.by,
            )
            or (receipt.retro, receipt.retro_digest, receipt.confidence)
            != (retro.path, retro.digest, retro.confidence)
        ):
            _hold("proof-conflict")
        state = _fold(_regular(repo, snapshot.tree, journal))
        subject = _coordinates(repo, snapshot, number, link)
        history = read_recovery_closeouts(
            installation,
            snapshot=snapshot,
            state=state,
            subject=subject,
            before_sequence=state.next_sequence,
        )
        if isinstance(history, RecoveryCloseoutHold):
            raise history
        if history.delivered is None or history.delivered.receipt != receipt:
            _hold("proof-conflict")
        return history.delivered.operation

    try:
        if (
            retro.advisory_unverified
            or "signoff" not in binding.capabilities
            or (retro.by.kind, retro.by.harness, retro.by.session)
            != ("agent", "aitm-cli", binding.session)
        ):
            _hold("live-authority-refused")
        operation = retained(repo.tip())
        if operation is not None:
            return _republish(authority, operation, retained)
        view = load_recovery_view(authority, binding, "signoff")
        if retro.path == view.holder.opened.checkpoint.receipt.retro:
            _hold("proof-conflict")
        result, _ = _sign(view, retro, identity)
        if (
            result.command.local == LocalOutcome.COMPLETED
            and result.command.publication != PublicationOutcome.PENDING
        ):
            operation = retained(repo.tip())
            if operation is None or operation.operation_id != identity:
                _hold("proof-conflict")
        return result
    except (OSError, GitCommandError, ValueError, KeyError) as error:
        hold = _failure(error)
        return _result(
            installation,
            repo.tip(),
            identity,
            hold.code,
            local=hold.outcome,
            publication=(
                PublicationOutcome.PENDING
                if hold.code == "publication-pending"
                else PublicationOutcome.NOT_APPLICABLE
            ),
        )
