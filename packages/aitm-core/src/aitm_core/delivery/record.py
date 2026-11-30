"""Retain exact observed delivery evidence without authorizing target mutation."""

from dataclasses import replace
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import PurePosixPath
from uuid import uuid4

from aitm_core.delivery.observe import DeliveryInputs, DeliveryResult, observe_delivery
from aitm_core.delivery.proofs import DeliveryReview, VerifiedDeliveryProof
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.models.evidence import DeliveryVerified, ReviewActivated
from aitm_core.models.operations import (
    AuthorityOrigin,
    BlobWrite,
    FinalizationIntent,
    Operation,
    OperationCategory,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.models.source_review import CodeReviewSource, SourceReviewRecord
from aitm_core.relationships import EventContext
from aitm_core.reviews.activation import ReviewAuthority, ReviewUnavailable, _load
from aitm_core.reviews.source import capsule_path
from aitm_core.rules.trips import _append
from aitm_core.services import mutate
from aitm_core.store.backend import OperationResult


def delivery_proof_path(story: int, proof_digest: str) -> str:
    root = PurePosixPath(story_event_path(story)).parent
    return f"{root}/evidence/verified-delivery/{proof_digest}.json"


def read_delivery_proof(
    raw: bytes | None, fact: DeliveryVerified
) -> VerifiedDeliveryProof | None:
    """Read a typed immutable receipt and confirm every legacy event coordinate."""
    if (
        raw is None
        or fact.receipt_digest is None
        or sha256(raw).hexdigest() != fact.receipt_digest
    ):
        return None
    try:
        proof = VerifiedDeliveryProof.model_validate_json(raw)
    except ValueError:
        return None
    return proof if proof.content == raw and _verified_fact(proof) == fact else None


def _verified_fact(proof: VerifiedDeliveryProof) -> DeliveryVerified:
    review = proof.review
    code = review.reviewed
    return DeliveryVerified(
        attempt=review.attempt,
        generation=review.generation,
        source=SourceSnapshot(commit=code.head, tree=code.tree)
        if isinstance(code, CodeReviewSource)
        else None,
        deliverable_digest=proof.archive_digest,
        target=proof.target.ref,
        result_ref=proof.result.commit
        if proof.result is not None
        else proof.archive_digest,
        result_digest=proof.digest,
        method=proof.method,
        proof_refs=(delivery_proof_path(review.story, proof.digest), *proof.proof_refs),
        receipt_digest=proof.digest,
    )


def _effective(view, review_id: str) -> DeliveryReview:
    target = view.life.graduation.delivery_target
    current = view.evidence.effective_reviews.get(review_id)
    recorded = view.evidence.reviews.get(review_id)
    retained = view.capsules.get(review_id)
    if (
        target is None
        or target.ref == view.repo.ref
        or target.repository != view.authority.workspace.installation.code_repository
        or view.life.workflow_state.state_id != HOSTED_DELIVERY.review
        or view.life.workflow_state.revision != view.policy.workflow.digest
        or view.attempt.clock_mode != "review-stopped"
        or not isinstance(current, ReviewActivated)
        or recorded is None
        or retained is None
        or recorded.capsule_digest is None
        or current.activation_capture is None
        or (current.attempt, current.generation, current.policy_digest)
        != (
            view.attempt.started.attempt,
            view.attempt.generation,
            view.policy.source.digest,
        )
    ):
        raise ReviewUnavailable(
            "A current effective review and literal delivery target are required."
        )
    _, capsule = retained
    envelope = SourceReviewRecord.model_validate_json(capsule.record)
    source = envelope.source
    if not isinstance(source, CodeReviewSource) or (
        source.repository,
        source.scope,
    ) != (target.repository, target.ref):
        raise ReviewUnavailable(
            "The retained source review does not cover the literal target."
        )
    if recorded.generation != (current.reviewed_generation or current.generation):
        raise ReviewUnavailable(
            "The effective review has no exact retained verdict generation."
        )
    if view.binding.branch is None:
        raise ReviewUnavailable("The reviewed work branch is unavailable.")
    live = view.repo._run("show-ref", "--verify", "--hash", view.binding.branch)
    if live.returncode or live.stdout.strip().decode() != source.head:
        raise ReviewUnavailable("The reviewed work ref has moved.")
    row = next(
        (
            row
            for row in reversed(view.evidence.facts.get("core.review.activated", ()))
            if row.payload == current
        ),
        None,
    )
    if row is None:
        raise ReviewUnavailable("The exact activation envelope is unavailable.")
    return DeliveryReview(
        story=view.story,
        attempt=current.attempt,
        generation=current.generation,
        review_id=current.review_id,
        activation_event=row.envelope.id,
        capsule_digest=recorded.capsule_digest,
        policy_digest=current.policy_digest,
        activation_capture=current.activation_capture,
        reviewed=source,
        proof_refs=current.proof_refs,
    )


def _result(view, local: LocalOutcome, reason: str) -> OperationResult:
    return OperationResult(
        CommandResult(
            operation_id=uuid4().hex,
            local=local,
            publication=view.publication,
            evidence=(reason,),
        ),
        view.snapshot,
        reason,
    )


def _retain(view, proof: VerifiedDeliveryProof, current) -> OperationResult:
    fact = _verified_fact(proof)
    authority = view.authority
    path = delivery_proof_path(view.story, proof.digest)
    reference = capsule_path(view.story, proof.review.review_id)
    event_path = story_event_path(view.story)
    before = view.repo.read_blobs(view.snapshot.tree, (path,))[path]
    old = [
        row.payload
        for row in view.evidence.facts.get("core.delivery.verified", ())
        if row.payload.receipt_digest == proof.digest
    ]
    if before is not None or old:
        if len(old) == 1 and read_delivery_proof(before, old[0]) == proof:
            return _result(
                view,
                LocalOutcome.COMPLETED,
                f"Verified delivery {proof.digest} is already retained.",
            )
        return _result(
            view, LocalOutcome.CONFLICT, "Retained delivery receipt and event disagree."
        )
    blob = view.capsules[proof.review.review_id][0]
    reads = (
        ReadExpectation(path=event_path, digest=sha256(view.raw).hexdigest()),
        ReadExpectation(path=reference, digest=sha256(blob).hexdigest()),
        ReadExpectation(path=path, digest=None),
    )
    context = EventContext(
        uuid4().hex,
        authority.owner,
        datetime.now(UTC).isoformat(),
        view.policy.source.digest,
    )
    events = _append(
        context,
        view.state,
        view.raw,
        [("core.delivery.verified", fact, "delivery")],
        include_null_data=True,
    )
    operation = Operation(
        operation_id=context.operation,
        owner=authority.owner,
        policy_digest=context.policy_digest,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind="delivery.observe",
            version=1,
            related_preconditions=reads,
            payload=proof.content,
        ),
        change=RelatedWriteSet(
            read_set=reads,
            writes=(BlobWrite(path=path, content=proof.content),),
            events=(events,),
        ),
    )

    def authorize(owner, change):
        return WriteAuthorization(
            allowed=(owner, change) == (operation.owner, operation.change)
            and authority.require() == view.binding
            and current() == proof,
            origin=AuthorityOrigin.REGISTERED,
        )

    result = mutate(
        authority.workspace.installation,
        operation,
        view.snapshot,
        ports=replace(authority.ports, write_authorization=authorize),
    )
    if result.command.local == LocalOutcome.COMPLETED:
        result = replace(
            result,
            command=result.command.model_copy(
                update={
                    "evidence": (
                        *result.command.evidence,
                        f"Verified delivery {proof.digest}.",
                    )
                }
            ),
        )
    return result


def record_delivery(
    authority: ReviewAuthority, review_id: str, merge_base: str, method
) -> OperationResult:
    """Retain a current positive observation in one planning operation."""
    with authority.workspace.lock():
        view = _load(authority)
        review = _effective(view, review_id)
        source = review.reviewed
        assert isinstance(source, CodeReviewSource)
        target = view.life.graduation.delivery_target
        assert target is not None
        inputs = DeliveryInputs(
            target=target,
            previous_target=source.base,
            merge_base=merge_base,
            method=method,
            review=review,
        )
        remote = authority.workspace.installation.code_remote
        observer = authority.ports.ordinary_delivery_observation

        def read() -> DeliveryResult:
            return observe_delivery(view.repo, inputs, remote=remote, observer=observer)

        result = read()
        if result.proof is None:
            status = (
                LocalOutcome.REFUSED
                if result.status == "refused"
                else LocalOutcome.UNAVAILABLE
            )
            return _result(
                view,
                status,
                result.reason or "Ordinary delivery evidence is not qualified.",
            )
        return _retain(view, result.proof, lambda: read().proof)
