"""Versioned delivery evidence shared by observation, mutation and closeout."""

from hashlib import sha256
from typing import Annotated, Literal, Self

import rfc8785
from pydantic import Field, model_validator

from aitm_core.delivery.hosted_receipt import (
    HostedValidationBinding,
    HostedValidationReceipt,
)
from aitm_core.delivery.refresh import RefreshedDeliveryApplication, effective_source
from aitm_core.models.attempts import (
    AttemptFact,
    ObjectId,
    Positive,
    SourceSnapshot,
    Text,
)
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.events import DIGEST
from aitm_core.models.source_review import (
    CodeReviewSource,
    DeliverableReviewSource,
    ReviewSource,
)

DeliveryMethod = Literal["fast-forward", "merge", "squash", "rebase", "archive"]
ProofRefs = Annotated[tuple[Text, ...], Field(min_length=1)]


class RecoveryDeliveryReference(AttemptFact):
    authority_id: Text
    close_event: Text
    reopen_event: Text
    holder_event: Text
    binding: Text
    disposition_event: Text
    mode: Literal["activated", "restored"]


class DeliveryReview(AttemptFact):
    story: Positive
    attempt: Text
    generation: Positive
    review_id: Text
    activation_event: Text
    capsule_digest: DIGEST
    policy_digest: DIGEST
    activation_capture: DIGEST | None
    reviewed: ReviewSource
    proof_refs: ProofRefs
    recovery: RecoveryDeliveryReference | None = Field(
        default=None, exclude_if=lambda value: value is None
    )


class RevisionMapping(AttemptFact):
    source: SourceSnapshot
    result: SourceSnapshot


class VerifiedDeliveryProof(AttemptFact):
    schema_version: Literal["aitm.verified-delivery/v1"] = Field(
        default="aitm.verified-delivery/v1", alias="schema"
    )
    review: DeliveryReview
    target: DeliveryTarget
    authority: Literal["ordinary-git", "managed-git", "registered-archive"]
    method: DeliveryMethod
    previous_target: ObjectId | None
    merge_base: ObjectId | None
    result: SourceSnapshot | None
    ordered_parents: tuple[ObjectId, ...] = ()
    mapping: tuple[RevisionMapping, ...] = ()
    archive_digest: DIGEST | None = None
    application: RefreshedDeliveryApplication | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    hosted_validation: HostedValidationBinding | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    proof_refs: ProofRefs

    @model_validator(mode="after")
    def exact_result(self) -> Self:
        reviewed = effective_source(self.review, self.application)
        if self.application is not None and self.authority != "managed-git":
            raise ValueError("Refreshed delivery requires managed hosted authority.")
        if self.review.recovery is not None and (
            self.authority != "ordinary-git"
            or self.method not in {"merge", "fast-forward"}
        ):
            raise ValueError("Recovery delivery requires ordinary Git observation.")
        if self.hosted_validation is not None:
            scope = self.hosted_validation.receipt.sent.claim.scope
            if (
                self.review.recovery is not None
                or not isinstance(reviewed, CodeReviewSource)
                or (
                    scope.story,
                    scope.attempt,
                    scope.generation,
                    scope.policy,
                    scope.commit,
                    scope.tree,
                )
                != (
                    self.review.story,
                    self.review.attempt,
                    self.review.generation,
                    self.review.policy_digest,
                    reviewed.head,
                    reviewed.tree,
                )
            ):
                raise ValueError("Delivery disagrees with its hosted validation.")
        if self.method == "archive":
            if (
                self.authority != "registered-archive"
                or not isinstance(reviewed, DeliverableReviewSource)
                or self.archive_digest != reviewed.digest
                or self.previous_target is not None
                or self.merge_base is not None
                or self.result is not None
                or self.ordered_parents
                or self.mapping
            ):
                raise ValueError("Archive result disagrees with reviewed deliverable.")
            return self
        if (
            self.authority == "registered-archive"
            or not isinstance(reviewed, CodeReviewSource)
            or self.review.activation_capture is None
            or (reviewed.repository, reviewed.scope, reviewed.base)
            != (self.target.repository, self.target.ref, self.previous_target)
            or self.merge_base is None
            or self.archive_digest is not None
            or self.result is None
            or not self.mapping
            or self.mapping[-1].result != self.result
            or self.mapping[-1].source
            != SourceSnapshot(commit=reviewed.head, tree=reviewed.tree)
        ):
            raise ValueError("Git result does not bind the exact review and target.")
        if self.method == "fast-forward" and (
            self.result != self.mapping[-1].source or len(self.mapping) != 1
        ):
            raise ValueError("Fast-forward requires the exact source outcome.")
        if self.method == "merge" and (
            self.ordered_parents != (self.previous_target, reviewed.head)
            or len(self.mapping) != 1
        ):
            raise ValueError(
                "Merge requires the exact ordered target and source parents."
            )
        return self

    def with_hosted_validation(self, receipt: HostedValidationReceipt) -> Self:
        binding = HostedValidationBinding(digest=receipt.digest, receipt=receipt)
        return type(self).model_validate(
            self.model_dump(by_alias=True) | {"hosted_validation": binding}
        )

    @property
    def content(self) -> bytes:
        return rfc8785.dumps(self.model_dump(mode="json", by_alias=True))

    @property
    def digest(self) -> str:
        return sha256(self.content).hexdigest()
