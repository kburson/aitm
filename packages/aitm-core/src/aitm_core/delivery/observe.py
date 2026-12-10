"""Observe an independently authorized ordinary Git or archival result."""

from collections.abc import Callable
from dataclasses import dataclass
from hashlib import sha256
from typing import Literal, Self

from pydantic import Field, model_validator

from aitm_core.delivery.proofs import (
    DeliveryReview,
    ProofRefs,
    RevisionMapping,
    VerifiedDeliveryProof,
)
from aitm_core.delivery.refresh import RefreshedDeliveryApplication, effective_source
from aitm_core.delivery.trees import (
    DeliveryTreeError,
    clean_integration_tree,
    commit_and_parents,
    exact_merge_base,
)
from aitm_core.models.attempts import AttemptFact, ObjectId, SourceSnapshot, Text
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.events import DIGEST
from aitm_core.models.source_review import CodeReviewSource, DeliverableReviewSource
from aitm_core.store.objects import GitCommandError, Repository

Method = Literal["fast-forward", "merge"]


class DeliveryInputs(AttemptFact):
    target: DeliveryTarget
    previous_target: ObjectId
    merge_base: ObjectId
    method: Method
    review: DeliveryReview
    application: RefreshedDeliveryApplication | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    @model_validator(mode="after")
    def pinned_review(self) -> Self:
        source = effective_source(self.review, self.application)
        if (
            not isinstance(source, CodeReviewSource)
            or self.review.activation_capture is None
            or (source.repository, source.scope, source.base)
            != (self.target.repository, self.target.ref, self.previous_target)
        ):
            raise ValueError(
                "Delivery coordinates disagree with the exact effective review."
            )
        return self


class DeliveryObservation(AttemptFact):
    """Register an affirmative ref-history edge, independent of the review request."""

    target: DeliveryTarget
    previous: ObjectId
    result: ObjectId
    method: Method
    authority: Text
    proof_refs: ProofRefs


class ArchiveObservation(AttemptFact):
    target: DeliveryTarget
    digest: DIGEST
    content: bytes
    authority: Text
    proof_refs: ProofRefs


@dataclass(frozen=True, slots=True)
class DeliveryResult:
    status: Literal["verified", "unavailable", "refused"]
    reason: str | None = None
    proof: VerifiedDeliveryProof | None = None


RemoteObserver = Callable[[DeliveryTarget, str], DeliveryObservation | None]
ArchiveObserver = Callable[
    [DeliveryTarget, DeliverableReviewSource], ArchiveObservation | None
]


def _local_observation(
    repo: Repository, inputs: DeliveryInputs
) -> DeliveryObservation | DeliveryResult:
    ref = inputs.target.ref
    if repo._run("symbolic-ref", "-q", ref).returncode != 1:
        return DeliveryResult("refused", "Target must be a literal ref.")
    observed = repo._run("show-ref", "--verify", "--hash", ref)
    if observed.returncode:
        return DeliveryResult("unavailable", "The literal target ref is unavailable.")
    result = repo._oid(observed.stdout.decode().strip())
    rows = repo.reflog_rows(ref, limit=2)
    if len(rows) != 2:
        return DeliveryResult(
            "unavailable", "The target ref has no observed ordinary edge."
        )
    current, action = rows[0].split(b"\0", 1)
    prior = repo._oid(rows[1].split(b"\0", 1)[0].decode())
    if current.decode() != result:
        return DeliveryResult("refused", "Observed local target and reflog moved.")
    if not action.startswith(b"merge ") or (
        action.endswith(b": Fast-forward") != (inputs.method == "fast-forward")
    ):
        return DeliveryResult(
            "refused", "The target was not advanced by the named ordinary merge method."
        )
    authority = "git-reflog"
    return DeliveryObservation(
        target=inputs.target,
        previous=prior,
        result=result,
        method=inputs.method,
        authority=authority,
        proof_refs=(f"{authority}:{ref}:{prior}:{result}",),
    )


def verify_integration(
    repo: Repository,
    inputs: DeliveryInputs,
    observed: DeliveryObservation,
    *,
    authority: Literal["ordinary-git", "managed-git"] = "ordinary-git",
) -> DeliveryResult:
    """Verify ordered history and independently computed content of an observed edge."""
    if inputs.application is not None and authority != "managed-git":
        return DeliveryResult(
            "refused", "Refreshed delivery requires managed hosted authority."
        )
    reviewed = effective_source(inputs.review, inputs.application)
    assert isinstance(reviewed, CodeReviewSource)
    expected = SourceSnapshot(commit=reviewed.head, tree=reviewed.tree)
    if (
        inputs.target != observed.target
        or inputs.previous_target != observed.previous
        or inputs.method != observed.method
        or observed.previous == observed.result
    ):
        return DeliveryResult(
            "refused",
            "Observed target movement disagrees with the pinned literal inputs.",
        )
    try:
        source, _ = commit_and_parents(repo, expected.commit)
        result, parents = commit_and_parents(repo, observed.result)
        base = exact_merge_base(repo, inputs.previous_target, source.commit)
        if source != expected or base != inputs.merge_base:
            raise DeliveryTreeError("Reviewed source or pinned merge base changed.")
        if inputs.method == "fast-forward":
            if base != inputs.previous_target or source != result:
                raise DeliveryTreeError(
                    "Fast-forward must deliver the exact reviewed source."
                )
        elif parents != (
            inputs.previous_target,
            source.commit,
        ) or result.tree != clean_integration_tree(
            repo, inputs.previous_target, source.commit, base
        ):
            raise DeliveryTreeError(
                "Merge result differs from the independent clean tree or ordered parents."
            )
    except DeliveryTreeError as error:
        return DeliveryResult("refused", str(error))
    except (OSError, GitCommandError, ValueError) as error:
        return DeliveryResult("unavailable", str(error))
    proof = VerifiedDeliveryProof(
        review=inputs.review,
        target=inputs.target,
        authority=authority,
        application=inputs.application,
        method=inputs.method,
        previous_target=inputs.previous_target,
        merge_base=base,
        result=result,
        ordered_parents=parents,
        mapping=(RevisionMapping(source=source, result=result),),
        proof_refs=observed.proof_refs,
    )
    return DeliveryResult("verified", proof=proof)


def observe_delivery(
    repo: Repository,
    inputs: DeliveryInputs,
    *,
    remote: str | None = None,
    observer: RemoteObserver | None = None,
) -> DeliveryResult:
    """Observe with local Git or an explicit authenticated remote authority."""
    if inputs.application is not None:
        return DeliveryResult(
            "refused", "Refreshed delivery requires a qualified host readback."
        )
    try:
        if remote is None:
            observed = _local_observation(repo, inputs)
        else:
            observed = observer(inputs.target, remote) if observer is not None else None
            if (
                not isinstance(observed, DeliveryObservation)
                or observed.authority != remote
            ):
                return DeliveryResult(
                    "unavailable",
                    "Authenticated remote history observation is unavailable.",
                )
        if isinstance(observed, DeliveryResult):
            return observed
        return verify_integration(repo, inputs, observed)
    except (OSError, GitCommandError, ValueError) as error:
        return DeliveryResult("unavailable", str(error))


def observe_archive(
    review: DeliveryReview, target: DeliveryTarget, observer: ArchiveObserver | None
) -> DeliveryResult:
    """Accept only positive registered evidence for the exact reviewed archive bytes."""
    source = review.reviewed
    if not isinstance(source, DeliverableReviewSource):
        return DeliveryResult(
            "refused", "Archive delivery requires a reviewed deliverable."
        )
    observed = observer(target, source) if observer is not None else None
    if not isinstance(observed, ArchiveObservation):
        return DeliveryResult(
            "unavailable", "Registered archive observation is unavailable."
        )
    if (
        observed.target != target
        or observed.digest != source.digest
        or sha256(observed.content).hexdigest() != source.digest
    ):
        return DeliveryResult(
            "refused", "Archive result differs from the reviewed bytes or target."
        )
    return DeliveryResult(
        "verified",
        proof=VerifiedDeliveryProof(
            review=review,
            target=target,
            authority="registered-archive",
            method="archive",
            previous_target=None,
            merge_base=None,
            result=None,
            archive_digest=observed.digest,
            proof_refs=observed.proof_refs,
        ),
    )
