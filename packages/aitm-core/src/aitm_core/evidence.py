"""Rebuild the current closeout basis from exact authoritative records."""

from dataclasses import dataclass
from enum import StrEnum
from hashlib import sha256

from aitm_core.delivery.proofs import VerifiedDeliveryProof
from aitm_core.delivery.record import delivery_proof_path, read_delivery_proof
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
from aitm_core.reviews.activation import ReviewAuthority, _load, reconcile_review
from aitm_core.reviews.source import capsule_path
from aitm_core.rules.trips import expansion_child
from aitm_core.store.backend import OperationResult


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
    """Resolve a single eligible ordinary delivery from the same attempt and review."""
    active = view.attempt
    key = active.started.attempt
    policy = view.policy.source.digest
    if expansion_child(view.state, key) is not None:
        return CloseEvidence(requirement=EvidenceRequirement.EXPANSION)
    matched = [
        item
        for item in view.evidence.effective_reviews.values()
        if (item.attempt, item.generation, item.policy_digest)
        == (key, active.generation, policy)
    ]
    if len(matched) != 1 or active.clock_mode != "review-stopped":
        verified = any(
            (last := rows[-1]).phase == "finished"
            and last.outcome == "passed"
            and last.generation == active.generation
            and last.candidate is not None
            and last.candidate.capture_manifest is not None
            and last.action_key == "core.verify.local-pre-push"
            and (last.authority_store, last.authority_ref)
            == (view.binding.anchor.store_uuid, view.repo.ref)
            for rows in active.executions.values()
        )
        requirement = (
            EvidenceRequirement.EFFECTIVE_REVIEW
            if verified
            else EvidenceRequirement.MANAGED_RERUN
        )
        return CloseEvidence(requirement=requirement)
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
    if not any(
        (last := history[-1]).generation == active.generation
        and last.phase == "finished"
        and last.outcome == "passed"
        and last.proof in review.proof_refs
        and last.candidate is not None
        and last.candidate.source == review.source
        and last.candidate.capture_manifest == review.activation_capture
        and last.action_key == "core.verify.local-pre-push"
        for history in active.executions.values()
    ):
        return CloseEvidence(requirement=EvidenceRequirement.MANAGED_RERUN)
    predecessor = prior_review_entry(view, activated.envelope.sequence)
    if predecessor is None:
        return CloseEvidence(requirement=EvidenceRequirement.LIFECYCLE)
    candidate = ExecutionCandidate(
        source=review.source, capture_manifest=review.activation_capture
    )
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
    if admission is not None:
        history = active.executions.get(admission.execution_id, ())
        if not history or (
            (retained := history[-1]).proof,
            retained.candidate,
            retained.generation,
            retained.phase,
            retained.outcome,
            retained.action_key,
            retained.authority_store,
            retained.authority_ref,
        ) != (
            admission.execution_proof,
            admission.candidate,
            admission.generation,
            "finished",
            "passed",
            "core.verify.local-pre-push",
            view.binding.anchor.store_uuid,
            view.repo.ref,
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
        ) or proof.target != view.life.graduation.delivery_target:
            continue
        if admission is not None and (
            proof.result is None or proof.result.tree != admission.hosted_tested.tree
        ):
            continue
        receipts.append((proof, path, row.envelope.id))
    if len(receipts) != 1:
        return CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
    proof, path, event_id = receipts[0]
    references = (
        f"review-entry:{predecessor.envelope.id}",
        f"review-activation:{activated.envelope.id}",
        capsule.execution_proof,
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


@dataclass(frozen=True, slots=True)
class EvidenceResult:
    evidence: CloseEvidence
    activation: OperationResult | None = None


def reconcile_evidence(authority: ReviewAuthority) -> EvidenceResult:
    """Rebuild retained evidence and allow C38 to activate a qualifying early verdict once."""
    view = _load(authority)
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
