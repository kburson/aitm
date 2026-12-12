"""Recover a managed delivery from its durable claim and positive Git history."""

from dataclasses import dataclass
from typing import Literal

from aitm_core.delivery.intent import DeliveryClaim, DeliveryIntent
from aitm_core.delivery.observe import (
    DeliveryInputs,
    DeliveryObservation,
    verify_integration,
)
from aitm_core.delivery.proofs import VerifiedDeliveryProof
from aitm_core.delivery.record import _effective, _retain_with_proof
from aitm_core.delivery.trees import commit_and_parents
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.models.evidence import DeliveryAdmitted
from aitm_core.reducers.evidence import ObservedFact
from aitm_core.reviews.activation import ReviewAuthority, ReviewUnavailable, _load
from aitm_core.store.backend import OperationResult
from aitm_core.store.gate import RefIdentity, _receipt_path
from aitm_core.store.objects import GitCommandError, Repository


@dataclass(frozen=True, slots=True)
class ManagedDeliveryResult:
    status: Literal["verified", "pending", "refused", "conflict", "historical"]
    reason: str | None = None
    proof: VerifiedDeliveryProof | None = None
    planning: OperationResult | None = None


def claim_fact(claim: DeliveryClaim) -> DeliveryAdmitted:
    intent = claim.intent
    return DeliveryAdmitted(
        attempt=intent.review.attempt,
        generation=intent.review.generation,
        intent=intent.digest,
        claim=claim.digest,
        path=intent.manifest_path,
        binding=claim.binding,
        target=intent.target.ref,
        previous=intent.previous_target,
        result=intent.result.commit,
    )


def read_claim(view, intent: DeliveryIntent) -> DeliveryClaim | None:
    matching = [
        row
        for row in view.evidence.facts.get("core.delivery.admitted", ())
        if row.payload.intent == intent.digest
    ]
    if not matching:
        raw = view.repo.read_blobs(view.snapshot.tree, (intent.manifest_path,))[
            intent.manifest_path
        ]
        if raw is None:
            return None
    if len(matching) != 1:
        raise ValueError("The exact delivery admission is missing or inconsistent.")
    claim = read_admitted_claim(view, matching[0])
    if claim.intent != intent:
        raise ValueError(
            "The exact delivery admission differs from the requested intent."
        )
    return claim


def read_admitted_claim(view, row: ObservedFact) -> DeliveryClaim:
    """Read the canonical claim bound to the admitted journal fact."""

    path = row.payload.path
    raw = view.repo.read_blobs(view.snapshot.tree, (path,))[path]
    if raw is None:
        raise ValueError("The exact delivery admission is missing or inconsistent.")
    claim = DeliveryClaim.model_validate_json(raw)
    intent = claim.intent
    if (
        claim.content != raw
        or row.payload != claim_fact(claim)
        or row.envelope.operation_id != claim.operation
        or row.envelope.policy_digest != intent.review.policy_digest
    ):
        raise ValueError(
            "The exact delivery admission and immutable manifest disagree."
        )
    return claim


def target_tip(repo: Repository, ref: str) -> str | None:
    repo.validate_ref_name(ref)
    if repo._run("symbolic-ref", "-q", ref).returncode != 1:
        raise ValueError("Managed delivery requires a direct literal target ref.")
    tip = repo._run("show-ref", "--verify", "--hash", ref)
    return (
        repo._oid(tip.stdout.decode("ascii").strip()) if tip.returncode == 0 else None
    )


def observed_proof(
    repo: Repository, claim: DeliveryClaim
) -> VerifiedDeliveryProof | None:
    if claim.hosted is not None:
        return None
    intent = claim.intent
    ref = intent.target.ref
    tip = target_tip(repo, ref)
    if tip is None:
        return None
    rows = repo.reflog_rows(ref)
    if not rows or rows[0].split(b"\0", 1)[0].decode() != tip:
        return None
    marker = f"aitm-managed-delivery:{intent.digest}".encode("ascii")
    matches = [
        index for index, row in enumerate(rows) if row.partition(b"\0")[2] == marker
    ]
    if len(matches) != 1:
        return None
    index = matches[0]
    if index + 1 >= len(rows):
        return None
    history = repo.first_parent_history(tip)
    positions = {commit: order for order, commit in enumerate(history)}
    if (
        rows[index].partition(b"\0")[0].decode() != intent.result.commit
        or rows[index + 1].partition(b"\0")[0].decode() != intent.previous_target
        or intent.result.commit.encode("ascii") not in positions
    ):
        return None
    prior_position = -1
    for row in rows[: index + 1]:
        commit, _, action = row.partition(b"\0")
        position = positions.get(commit, -1)
        if position <= prior_position:
            return None
        prior_position = position
        if action == marker:
            continue
        if not action.startswith(
            (
                b"commit:",
                b"commit (merge):",
                b"merge ",
                b"pull ",
                b"aitm-managed-delivery:",
            )
        ):
            return None
    proof_refs = (
        f"delivery-claim:{claim.digest}",
        f"git-ref-effect:{intent.operation}:{intent.previous_target}:{intent.result.commit}",
        *claim.grant.proof_refs,
    )
    approved = intent.transformation
    if approved is None:
        inputs = DeliveryInputs(
            review=intent.review,
            target=intent.target,
            previous_target=intent.previous_target,
            merge_base=intent.merge_base,
            method=intent.method,
        )
        result = verify_integration(
            repo,
            inputs,
            DeliveryObservation(
                target=intent.target,
                previous=intent.previous_target,
                result=intent.result.commit,
                method=intent.method,
                authority="managed-git",
                proof_refs=proof_refs,
            ),
        )
        if result.proof is None or result.proof.result != intent.result:
            return None
        return result.proof.model_copy(update={"authority": "managed-git"})
    return _verified_transformation(repo, claim, proof_refs)


def _verified_transformation(
    repo: Repository, claim: DeliveryClaim, proof_refs: tuple[str, ...]
) -> VerifiedDeliveryProof | None:
    intent = claim.intent
    approved = intent.transformation
    assert approved is not None
    plan = approved.plan
    mapping = plan.mapping
    commits = (
        (plan.result,)
        if intent.method == "squash"
        else tuple(row.result for row in mapping)
    )
    if any(
        repo.read_commit_object(result.commit) != material.raw
        for result, material in zip(commits, plan.construction, strict=True)
    ):
        return None
    result, parents = commit_and_parents(repo, intent.result.commit)
    if result != intent.result:
        return None
    return VerifiedDeliveryProof(
        review=intent.review,
        target=intent.target,
        authority="managed-git",
        method=intent.method,
        previous_target=intent.previous_target,
        merge_base=intent.merge_base,
        result=result,
        ordered_parents=parents,
        mapping=mapping,
        application=intent.application,
        proof_refs=(
            *proof_refs,
            f"approved-transformation:{approved.digest}",
            *approved.approval.proof_refs,
        ),
    )


def _fenced(repo: Repository, ref: str) -> bool:
    common = repo.common_directory(strip_whitespace=True)
    return _receipt_path(common / "aitm", RefIdentity(ref)).exists()


def _reconcile(
    authority: ReviewAuthority, intent: DeliveryIntent
) -> ManagedDeliveryResult:
    view = _load(authority, allow_closed=True)
    claim = read_claim(view, intent)
    if claim is None:
        return ManagedDeliveryResult(
            "pending", "The exact durable delivery claim is unavailable."
        )
    try:
        proof = observed_proof(view.repo, claim)
    except (ValueError, OSError, GitCommandError) as error:
        return ManagedDeliveryResult("pending", str(error))
    if proof is None:
        return ManagedDeliveryResult(
            "pending", "No positive target history proves the single-use effect."
        )
    if _fenced(view.repo, intent.target.ref):
        return ManagedDeliveryResult(
            "historical",
            "An external checkout fenced result publication pending explicit reconciliation.",
            proof,
        )
    try:
        current = _effective(view, intent.review.review_id)
    except ReviewUnavailable:
        return ManagedDeliveryResult(
            "historical",
            "The exact result survives its superseded delivery authority.",
            proof,
        )
    if (
        current != intent.review
        or claim.binding != view.binding.identity
        or view.attempt.closed
    ):
        return ManagedDeliveryResult(
            "historical",
            "The exact result survives its superseded delivery authority.",
            proof,
        )

    def read():
        return (
            None
            if _fenced(view.repo, intent.target.ref)
            else observed_proof(view.repo, claim)
        )

    retained, proof = _retain_with_proof(view, proof, read)
    if retained.command.local == LocalOutcome.COMPLETED and (
        view.publication != PublicationOutcome.VERIFIED
        or retained.command.publication == PublicationOutcome.VERIFIED
    ):
        return ManagedDeliveryResult("verified", proof=proof, planning=retained)
    return ManagedDeliveryResult(
        "pending",
        retained.reason or "Exact positive result publication is pending.",
        proof,
        retained,
    )


def reconcile_delivery(
    authority: ReviewAuthority, intent: DeliveryIntent
) -> ManagedDeliveryResult:
    """Observe retained authority and positive ref history without dispatching again."""
    if authority.story != intent.review.story:
        return ManagedDeliveryResult(
            "refused", "Delivery intent belongs to another story."
        )
    with authority.workspace.lock():
        return _reconcile(authority, intent)
