"""Publish a hosted C41 claim and retain its attributed result through Core."""

from collections.abc import Callable
from dataclasses import dataclass
from hashlib import sha256
from pathlib import PurePosixPath
from typing import Literal
from uuid import uuid4

from aitm_core.delivery.intent import (
    DeliveryClaim,
    DeliveryIntent,
    TargetMutationGrant,
)
from aitm_core.delivery.intent import (
    HostedMergeReservation as HostedMergeReservation,
)
from aitm_core.delivery.mutate import _admit, _validate_expected
from aitm_core.delivery.observe import (
    DeliveryInputs,
    DeliveryObservation,
    verify_integration,
)
from aitm_core.delivery.proofs import VerifiedDeliveryProof
from aitm_core.delivery.reconcile import (
    ManagedDeliveryResult,
    _verified_transformation,
    read_admitted_claim,
    read_claim,
)
from aitm_core.delivery.record import _effective, _retain_with_proof
from aitm_core.models.attempts import (
    AttemptFact,
    ObjectId,
    Positive,
    SourceSnapshot,
    Text,
)
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.models.events import DIGEST
from aitm_core.models.operations import ReadExpectation, story_event_path
from aitm_core.reviews.activation import ReviewAuthority, ReviewUnavailable, _load
from aitm_core.reviews.source import capsule_path
from aitm_core.store.objects import GitCommandError


class HostedMergeObservation(AttemptFact):
    """Registered host readback for one exact issued C41 claim and C83 send."""

    repository: Text
    pull_request: Positive
    incarnation: Text
    dispatch: Text
    claim: DIGEST
    previous: ObjectId
    result: SourceSnapshot
    method: Literal["fast-forward", "merge", "squash", "rebase"]
    proof_ref: Text


type HostedMergeObserver = Callable[[DeliveryClaim], HostedMergeObservation | None]


@dataclass(frozen=True, slots=True)
class HostedClaimResult:
    status: Literal["admitted", "pending", "refused", "conflict"]
    claim: DeliveryClaim | None = None
    reason: str | None = None
    preconditions: tuple[ReadExpectation, ...] = ()


def _reservation_reads(view, intent, reservation, *, current):
    from aitm_core.managed.governed_effects import verify_merge_reservation

    read = reservation.read
    path = PurePosixPath(read.path)
    revision = int(path.stem.removeprefix("revision-"))
    successor = str(path.with_name(f"revision-{revision + 1}.json"))
    blobs = view.repo.read_blobs(view.snapshot.tree, (read.path, successor))
    content = blobs[read.path]
    if (
        content is None
        or sha256(content).hexdigest() != read.digest
        or not verify_merge_reservation(
            content,
            path=read.path,
            repository=reservation.repository,
            pull_request=str(reservation.pull_request),
            incarnation=reservation.incarnation,
            dispatch=reservation.dispatch,
            delivery_intent=intent.digest,
        )
        or current
        and blobs[successor] is not None
    ):
        raise ReviewUnavailable("The exact ordered hosted reservation is unavailable.")
    return (read, ReadExpectation(path=successor, digest=None)) if current else (read,)


def _review_current(view, intent, *, before_send=True):
    review = intent.review
    if _effective(view, review.review_id) != review:
        return False
    facts = view.evidence.facts
    if before_send:
        activation = next(
            row.envelope.sequence
            for row in facts.get("core.review.activated", ())
            if row.envelope.id == review.activation_event
        )
        if any(
            row.payload.attempt == review.attempt
            and row.payload.verdict == "changes"
            and row.envelope.sequence > activation
            for row in facts.get("core.review.recorded", ())
        ):
            return False
    if intent.application is None:
        return True
    active = view.evidence.effective_reviews.get(review.review_id)
    return (
        active is not None
        and active.candidate_admission
        == intent.application.equivalence.invalidated_admission
    )


def publish_hosted_claim(
    authority: ReviewAuthority,
    intent: DeliveryIntent,
    *,
    reservation: HostedMergeReservation,
    related_reads: tuple[ReadExpectation, ...] = (),
) -> HostedClaimResult:
    """Publish a single claim after ordered reservation and before host dispatch."""
    if authority.story != intent.review.story:
        return HostedClaimResult(
            "refused", reason="Delivery intent belongs to another story."
        )
    try:
        with authority.workspace.lock():
            view = _load(authority, allow_closed=True)
            if any(
                row.payload.attempt == intent.review.attempt
                for row in view.evidence.facts.get("core.delivery.admitted", ())
            ):
                return HostedClaimResult(
                    "pending",
                    reason="The existing delivery claim is unresolved for a new send.",
                )
            if view.publication != PublicationOutcome.VERIFIED:
                return HostedClaimResult(
                    "pending", reason="Shared hosted admission is unavailable."
                )
            if not _review_current(view, intent):
                return HostedClaimResult(
                    "refused", reason="The original effective review changed."
                )
            reads = _reservation_reads(view, intent, reservation, current=True)
            provider = authority.ports.delivery_mutation_authority
            _validate_expected(view, intent)
            grant = provider(intent) if provider is not None else None
            if (
                not isinstance(grant, TargetMutationGrant)
                or grant.intent != intent.digest
            ):
                return HostedClaimResult(
                    "pending", reason="Exact hosted mutation authority is unavailable."
                )
            claim = DeliveryClaim(
                intent=intent,
                grant=grant,
                binding=view.binding.identity,
                code_revision=view.policy.revision,
                hosted=reservation,
                publication_attempt=uuid4().hex,
            )

            def authorized():
                return provider(intent) == grant and _review_current(view, intent)

            result = _admit(
                view,
                claim,
                related_reads=(*reads, *related_reads),
                qualified=authorized,
            )
            if (result.command.local, result.command.publication) != (
                LocalOutcome.COMPLETED,
                PublicationOutcome.VERIFIED,
            ):
                return HostedClaimResult("pending", reason=result.reason)
            current = _load(authority, allow_closed=True)
            if (
                current.snapshot != result.snapshot
                or read_claim(current, intent) != claim
                or not _review_current(current, intent)
                or provider(intent) != grant
            ):
                return HostedClaimResult(
                    "conflict", reason="Published hosted authority changed."
                )
            pins = (
                *_reservation_reads(current, intent, reservation, current=True),
                *related_reads,
                ReadExpectation(path=intent.manifest_path, digest=claim.digest),
                ReadExpectation(
                    path=story_event_path(current.story),
                    digest=sha256(current.raw).hexdigest(),
                ),
                ReadExpectation(
                    path=capsule_path(current.story, intent.review.review_id),
                    digest=intent.review.capsule_digest,
                ),
            )
            return HostedClaimResult("admitted", claim, preconditions=pins)
    except (ReviewUnavailable, OSError, GitCommandError) as error:
        return HostedClaimResult("pending", reason=str(error))
    except ValueError as error:
        return HostedClaimResult("refused", reason=str(error))


def read_hosted_claim(
    authority: ReviewAuthority,
    intent: DeliveryIntent,
    *,
    reservation: HostedMergeReservation,
) -> DeliveryClaim | None:
    """Recover only an exact, published claim for the original reservation."""
    if authority.story != intent.review.story:
        return None
    with authority.workspace.lock():
        view = _load(authority, allow_closed=True)
        if view.publication != PublicationOutcome.VERIFIED:
            return None
        claim = read_claim(view, intent)
        if claim is None or claim.hosted != reservation:
            return None
        _reservation_reads(view, intent, reservation, current=False)
        return claim


def hosted_dispatch_reference(claim: DeliveryClaim) -> str:
    if claim.hosted is None:
        raise ValueError("The admitted claim has no hosted dispatch.")
    return f"host-effect:{claim.hosted.dispatch}:{claim.digest}"


def _observed(repo, claim, observation):
    intent, hosted = claim.intent, claim.hosted
    if not isinstance(observation, HostedMergeObservation) or hosted is None:
        return None
    if (
        observation.repository,
        observation.pull_request,
        observation.incarnation,
        observation.dispatch,
        observation.claim,
        observation.previous,
        observation.result,
        observation.method,
    ) != (
        hosted.repository,
        hosted.pull_request,
        hosted.incarnation,
        hosted.dispatch,
        claim.digest,
        intent.previous_target,
        intent.result,
        intent.method,
    ) or not observation.proof_ref.strip():
        return None

    proofs = (
        f"delivery-claim:{claim.digest}",
        hosted_dispatch_reference(claim),
        observation.proof_ref,
        *claim.grant.proof_refs,
    )
    if intent.transformation is not None:
        return _verified_transformation(repo, claim, proofs)
    checked = verify_integration(
        repo,
        DeliveryInputs(
            review=intent.review,
            target=intent.target,
            previous_target=intent.previous_target,
            merge_base=intent.merge_base,
            method=intent.method,
            application=intent.application,
        ),
        DeliveryObservation(
            target=intent.target,
            previous=observation.previous,
            result=observation.result.commit,
            method=observation.method,
            authority=hosted.repository,
            proof_refs=proofs,
        ),
        authority="managed-git",
    )
    return (
        checked.proof
        if checked.proof is not None and checked.proof.result == intent.result
        else None
    )


def reconcile_hosted_claim(
    authority: ReviewAuthority,
    intent: DeliveryIntent,
    *,
    reservation: HostedMergeReservation,
    observe: HostedMergeObserver,
) -> ManagedDeliveryResult:
    """Recover the exact original send through registered attributable readback."""
    if authority.story != intent.review.story:
        return ManagedDeliveryResult(
            "refused", "Delivery intent belongs to another story."
        )
    try:
        with authority.workspace.lock():
            view = _load(authority, allow_closed=True)
            claim = read_claim(view, intent)
            if (
                view.publication != PublicationOutcome.VERIFIED
                or claim is None
                or claim.hosted != reservation
            ):
                return ManagedDeliveryResult(
                    "pending", "The exact hosted claim is unavailable."
                )
            reads = _reservation_reads(view, intent, reservation, current=False)

            def read() -> VerifiedDeliveryProof | None:
                return _observed(view.repo, claim, observe(claim))

            proof = read()
            if proof is None:
                return ManagedDeliveryResult(
                    "pending", "No positive host observation proves the exact send."
                )
            if view.attempt.closed or claim.binding != view.binding.identity:
                return ManagedDeliveryResult(
                    "historical", "The exact hosted result is historical.", proof
                )
            try:
                current = _review_current(view, intent, before_send=False)
            except ReviewUnavailable:
                return ManagedDeliveryResult(
                    "historical",
                    "The original hosted review is no longer effective.",
                    proof,
                )
            if not current:
                return ManagedDeliveryResult(
                    "historical", "The original hosted review changed.", proof
                )
            retained, proof = _retain_with_proof(
                view,
                proof,
                read,
                related_reads=(
                    *reads,
                    ReadExpectation(path=intent.manifest_path, digest=claim.digest),
                ),
            )
            if (retained.command.local, retained.command.publication) != (
                LocalOutcome.COMPLETED,
                PublicationOutcome.VERIFIED,
            ):
                return ManagedDeliveryResult(
                    "pending", retained.reason, proof, retained
                )
            return ManagedDeliveryResult("verified", proof=proof, planning=retained)
    except (ReviewUnavailable, OSError, GitCommandError) as error:
        return ManagedDeliveryResult("pending", str(error))
    except ValueError as error:
        return ManagedDeliveryResult("refused", str(error))


def hosted_closeout_claim(
    view, proof: VerifiedDeliveryProof, *, before_sequence: int
) -> ReadExpectation | None:
    """Pin the exact earlier claim for a hosted receipt before closeout."""
    rows = [
        row
        for row in view.evidence.facts.get("core.delivery.admitted", ())
        if row.payload.attempt == proof.review.attempt
    ]
    if len(rows) != 1 or rows[0].envelope.sequence >= before_sequence:
        return None
    try:
        claim = read_admitted_claim(view, rows[0])
    except (ValueError, OSError, GitCommandError):
        return None
    intent = claim.intent
    if (
        claim.hosted is None
        or (
            proof.review,
            proof.target,
            proof.previous_target,
            proof.merge_base,
            proof.method,
            proof.result,
            proof.application,
        )
        != (
            intent.review,
            intent.target,
            intent.previous_target,
            intent.merge_base,
            intent.method,
            intent.result,
            intent.application,
        )
        or f"delivery-claim:{claim.digest}" not in proof.proof_refs
        or hosted_dispatch_reference(claim) not in proof.proof_refs
    ):
        return None
    return ReadExpectation(path=intent.manifest_path, digest=claim.digest)
