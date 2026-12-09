"""Rebuild the current closeout basis from exact authoritative records."""

from dataclasses import dataclass
from enum import StrEnum
from hashlib import sha256

from aitm_core.delivery.proofs import VerifiedDeliveryProof
from aitm_core.delivery.record import (
    ArchiveFailure,
    archive_basis,
    archive_review,
    delivery_proof_path,
    read_archive_delivery_proof,
    read_delivery_proof,
)
from aitm_core.machine.completion_guards import (
    candidate_admission_matches,
    prior_review_entry,
)
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.models.attempts import ExecutionCandidate
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.models.evidence import DeliveryVerified
from aitm_core.models.operations import ReadExpectation
from aitm_core.models.source_review import CodeReviewSource, SourceReviewRecord
from aitm_core.models.verification import CaptureManifest
from aitm_core.reviews.activation import (
    ReviewAuthority,
    _load,
    _reconcile,
    reconcile_review,
)
from aitm_core.reviews.source import capsule_path
from aitm_core.rules.trips import expansion_child
from aitm_core.store.backend import OperationResult
from aitm_core.store.objects import GitCommandError
from aitm_core.verification.guards import latest_managed_pre_push
from aitm_core.verification.local_candidate import read_local_effectiveness


class EvidenceRequirement(StrEnum):
    MANAGED_RERUN = "managed-verification-rerun-required"
    EFFECTIVE_REVIEW = "effective-independent-review-required"
    LIFECYCLE = "prior-lifecycle-evidence-required"
    CANDIDATE = "review-admission-candidate-mismatch"
    DELIVERY = "verified-delivery-required"
    EXPANSION = "expansion-resolution-required"


@dataclass(frozen=True, slots=True)
class CloseEvidence:
    proof: VerifiedDeliveryProof | None = None
    requirement: EvidenceRequirement | None = None
    reads: tuple[ReadExpectation, ...] = ()
    proof_refs: tuple[str, ...] = ()


def inspect_close_evidence(view) -> CloseEvidence:
    """Resolve the current delivered close basis for the installed story kind."""
    if view.life.kind == "spike":
        return inspect_spike_close_evidence(view)
    active = view.attempt
    key = active.started.attempt
    policy = view.policy.source.digest
    if expansion_child(view.state, key) is not None:
        return CloseEvidence(requirement=EvidenceRequirement.EXPANSION)
    latest = latest_managed_pre_push(active)
    if (
        latest is None
        or (latest.phase, latest.outcome) != ("finished", "passed")
        or latest.candidate is None
        or latest.candidate.capture_manifest is None
        or latest.proof is None
        or (latest.authority_store, latest.authority_ref)
        != (view.binding.anchor.store_uuid, view.repo.ref)
    ):
        return CloseEvidence(requirement=EvidenceRequirement.MANAGED_RERUN)
    matched = [
        item
        for item in view.evidence.effective_reviews.values()
        if (item.attempt, item.generation, item.policy_digest)
        == (key, active.generation, policy)
    ]
    if len(matched) != 1 or active.clock_mode != "review-stopped":
        return CloseEvidence(requirement=EvidenceRequirement.EFFECTIVE_REVIEW)
    review = matched[0]
    held = view.capsules.get(review.review_id)
    recorded = view.evidence.reviews.get(review.review_id)
    activated = next(
        (
            row
            for row in reversed(view.evidence.facts.get("core.review.activated", ()))
            if row.payload == review
        ),
        None,
    )
    if (
        held is None
        or recorded is None
        or activated is None
        or review.activation_capture is None
    ):
        return CloseEvidence(requirement=EvidenceRequirement.EFFECTIVE_REVIEW)
    review_bytes, capsule = held
    if capsule.policy_digest != policy:
        return CloseEvidence(requirement=EvidenceRequirement.EFFECTIVE_REVIEW)
    source = SourceReviewRecord.model_validate_json(capsule.record)
    try:
        manifest = CaptureManifest.model_validate_json(capsule.source_bytes)
    except ValueError:
        return CloseEvidence(requirement=EvidenceRequirement.MANAGED_RERUN)
    verification_history = active.executions.get(capsule.execution_id, ())
    if not verification_history:
        return CloseEvidence(requirement=EvidenceRequirement.MANAGED_RERUN)
    tested = verification_history[-1]
    if (
        (manifest.story, manifest.attempt, manifest.generation, manifest.policy_digest)
        != (view.story, key, recorded.generation, policy)
        or manifest.content != capsule.source_bytes
        or manifest.source != review.source
        or (tested.phase, tested.outcome, tested.proof, tested.generation)
        != ("finished", "passed", capsule.execution_proof, recorded.generation)
        or tested.candidate is None
        or tested.candidate.source != manifest.source
        or tested.candidate.capture_manifest != manifest.digest
        or tested.action_key != "core.verify.local-pre-push"
        or (tested.authority_store, tested.authority_ref)
        != (view.binding.anchor.store_uuid, view.repo.ref)
        or manifest.authority_store != view.binding.anchor.store_uuid
    ):
        return CloseEvidence(requirement=EvidenceRequirement.MANAGED_RERUN)
    if (
        latest.proof not in review.proof_refs
        or latest.candidate.source != review.source
        or latest.candidate.capture_manifest != review.activation_capture
    ):
        return CloseEvidence(requirement=EvidenceRequirement.MANAGED_RERUN)
    predecessor = prior_review_entry(view, activated.envelope.sequence)
    if predecessor is None:
        return CloseEvidence(requirement=EvidenceRequirement.LIFECYCLE)
    candidate = ExecutionCandidate(
        source=review.source, capture_manifest=review.activation_capture
    )
    local = predecessor.payload.local_candidate_admission
    if local is not None or review.local_candidate_admission is not None:
        if (
            local is None
            or local != review.local_candidate_admission
            or predecessor.payload.slot != "onEnter"
            or (local.attempt, local.generation, local.candidate, local.execution_id)
            != (key, active.generation, candidate, latest.execution_id)
            or not isinstance(source.source, CodeReviewSource)
            or (
                source.source.repository,
                source.source.scope,
                source.source.base,
                source.source.input_manifest,
            )
            != (
                local.repository,
                local.target,
                local.target_base.commit,
                candidate.capture_manifest,
            )
            or read_local_effectiveness(
                view.authority.workspace.installation,
                snapshot=view.snapshot,
                state=view.state,
                admitted=local,
                before_sequence=predecessor.envelope.sequence,
            )
            is None
        ):
            return CloseEvidence(requirement=EvidenceRequirement.CANDIDATE)
        return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
    if not isinstance(
        source.source, CodeReviewSource
    ) or not candidate_admission_matches(
        predecessor.payload,
        source.source,
        attempt=key,
        generation=active.generation,
        candidate=candidate,
    ):
        return CloseEvidence(requirement=EvidenceRequirement.CANDIDATE)
    admission = predecessor.payload.candidate_admission
    if review.candidate_admission != admission or (
        admission is not None
        and (latest.execution_id, latest.proof, latest.candidate)
        != (admission.execution_id, admission.execution_proof, admission.candidate)
    ):
        return CloseEvidence(requirement=EvidenceRequirement.CANDIDATE)
    receipts = []
    for row in view.evidence.facts.get("core.delivery.verified", ()):
        fact = row.payload
        if (
            not isinstance(fact, DeliveryVerified)
            or fact.receipt_digest is None
            or row.envelope.sequence <= activated.envelope.sequence
            or row.envelope.policy_digest != policy
            or (fact.attempt, fact.generation, fact.source)
            != (key, active.generation, review.source)
        ):
            continue
        path = delivery_proof_path(view.story, fact.receipt_digest)
        raw = view.repo.read_blobs(view.snapshot.tree, (path,))[path]
        proof = read_delivery_proof(raw, fact)
        if proof is None:
            continue
        pinned = proof.review
        if (
            pinned.story,
            pinned.attempt,
            pinned.generation,
            pinned.review_id,
            pinned.activation_event,
            pinned.capsule_digest,
            pinned.policy_digest,
            pinned.activation_capture,
            pinned.reviewed,
            pinned.proof_refs,
        ) != (
            view.story,
            key,
            active.generation,
            review.review_id,
            activated.envelope.id,
            recorded.capsule_digest,
            policy,
            review.activation_capture,
            source.source,
            review.proof_refs,
        ) or proof.target != view.life.delivery_target:
            continue
        receipts.append((proof, path, row.envelope.id))
    if len(receipts) != 1:
        return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
    proof, path, event_id = receipts[0]
    references = (
        f"review-entry:{predecessor.envelope.id}",
        f"review-activation:{activated.envelope.id}",
        latest.proof,
        f"delivery:{event_id}",
        path,
    )
    reads = (
        ReadExpectation(
            path=capsule_path(view.story, review.review_id),
            digest=sha256(review_bytes).hexdigest(),
        ),
        ReadExpectation(path=path, digest=proof.digest),
    )
    return CloseEvidence(proof=proof, reads=reads, proof_refs=references)


def archive_attempt_deliveries(view):
    return tuple(
        row
        for row in view.evidence.facts.get("core.delivery.verified", ())
        if row.payload.attempt == view.attempt.started.attempt
    )


def archive_close_references(guard, activation, validation, event, path):
    return (
        f"review-entry:{guard}",
        f"review-activation:{activation}",
        f"validation:{validation}",
        f"delivery:{event}",
        path,
    )


def inspect_spike_close_evidence(view) -> CloseEvidence:
    if expansion_child(view.state, view.attempt.started.attempt) is not None:
        return CloseEvidence(requirement=EvidenceRequirement.EXPANSION)
    active = tuple(
        review
        for review in view.evidence.effective_reviews.values()
        if (review.attempt, review.generation, review.policy_digest)
        == (
            view.attempt.started.attempt,
            view.attempt.generation,
            view.policy.source.digest,
        )
    )
    if len(active) != 1:
        return CloseEvidence(requirement=EvidenceRequirement.EFFECTIVE_REVIEW)
    review_id = active[0].review_id
    try:
        qualified = archive_review(view, review_id)
    except ArchiveFailure:
        return CloseEvidence(requirement=EvidenceRequirement.EFFECTIVE_REVIEW)
    reviewed, _, _ = qualified
    deliveries = archive_attempt_deliveries(view)
    activation = next(
        (
            row
            for row in view.evidence.facts.get("core.review.activated", ())
            if row.envelope.id == reviewed.activation_event
        ),
        None,
    )
    if len(deliveries) != 1 or activation is None:
        return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
    row = deliveries[0]
    fact = row.payload
    if (
        fact.receipt_digest is None
        or row.envelope.sequence <= activation.envelope.sequence
        or row.envelope.policy_digest != reviewed.policy_digest
    ):
        return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
    path = delivery_proof_path(view.story, fact.receipt_digest)
    try:
        raw = view.repo.read_blobs(view.snapshot.tree, (path,))[path]
        retained = read_archive_delivery_proof(view.repo, raw, fact)
        if retained is None or retained.review != reviewed:
            return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
        current = archive_basis(view, review_id, qualified=qualified)
    except (ArchiveFailure, OSError, GitCommandError):
        return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
    if retained != current.proof:
        return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
    proof = current.proof
    refs = archive_close_references(
        current.guard_event,
        reviewed.activation_event,
        current.validation_event,
        row.envelope.id,
        path,
    )
    return CloseEvidence(
        proof=proof,
        reads=(*current.reads, ReadExpectation(path=path, digest=proof.digest)),
        proof_refs=refs,
    )


@dataclass(frozen=True, slots=True)
class EvidenceResult:
    evidence: CloseEvidence
    activation: OperationResult | None = None
    spike: bool = False


def reconcile_evidence(authority: ReviewAuthority) -> EvidenceResult:
    """Rebuild retained evidence and allow C38 to activate a qualifying early verdict once."""
    view = _load(authority)
    if view.life.kind == "spike":
        return _reconcile_spike_evidence(authority)
    result = inspect_close_evidence(view)
    if (
        result.requirement != EvidenceRequirement.EFFECTIVE_REVIEW
        or view.life.workflow_state.state_id != HOSTED_DELIVERY.review
    ):
        return EvidenceResult(result)
    activation = reconcile_review(authority)
    if (
        activation.command.local != LocalOutcome.COMPLETED
        or activation.command.publication == PublicationOutcome.PENDING
    ):
        return EvidenceResult(result, activation)
    return EvidenceResult(inspect_close_evidence(_load(authority)), activation)


def _reconcile_spike_evidence(authority: ReviewAuthority) -> EvidenceResult:
    with authority.workspace.lock():
        for _ in range(3):
            view = _load(authority)
            basis = inspect_spike_close_evidence(view)
            if (
                view.life.workflow_state.state_id != HOSTED_DELIVERY.review
                or archive_attempt_deliveries(view)
                or basis.requirement != EvidenceRequirement.EFFECTIVE_REVIEW
            ):
                return EvidenceResult(basis, spike=True)
            mutation = _reconcile(view, None)
            command = mutation.command
            if command.local == LocalOutcome.CONFLICT and command.recovery is None:
                continue
            if (
                command.local != LocalOutcome.COMPLETED
                or command.publication == PublicationOutcome.PENDING
            ):
                return EvidenceResult(basis, mutation, spike=True)
            if mutation.snapshot == view.snapshot:
                return EvidenceResult(basis, spike=True)
            return EvidenceResult(
                inspect_spike_close_evidence(_load(authority)), mutation, spike=True
            )
        return EvidenceResult(basis, mutation, spike=True)
