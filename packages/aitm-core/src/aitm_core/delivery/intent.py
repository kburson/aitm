"""Exact, separately authorized target mutation coordinates."""

from collections.abc import Callable
from hashlib import sha256
from pathlib import PurePosixPath
from typing import Annotated, Literal, Self

import rfc8785
from pydantic import Field, model_validator

from aitm_core.delivery.proofs import DeliveryReview, ProofRefs
from aitm_core.delivery.refresh import RefreshedDeliveryApplication, effective_source
from aitm_core.delivery.transforms import ApprovedTransformation
from aitm_core.models.attempts import (
    AttemptFact,
    ObjectId,
    Positive,
    SourceSnapshot,
    Text,
)
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.events import DIGEST
from aitm_core.models.operations import ReadExpectation, story_event_path
from aitm_core.models.source_review import CodeReviewSource


class DeliveryIntent(AttemptFact):
    schema_version: Literal["aitm.delivery-intent/v1"] = Field(
        default="aitm.delivery-intent/v1", alias="schema"
    )
    review: DeliveryReview
    target: DeliveryTarget
    previous_target: ObjectId
    merge_base: ObjectId
    method: Literal["fast-forward", "merge", "squash", "rebase"]
    result: SourceSnapshot
    transformation: ApprovedTransformation | None = None
    application: RefreshedDeliveryApplication | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    @model_validator(mode="after")
    def exact_result(self) -> Self:
        source = effective_source(self.review, self.application)
        if (
            not isinstance(source, CodeReviewSource)
            or self.review.activation_capture is None
            or (source.repository, source.scope, source.base)
            != (self.target.repository, self.target.ref, self.previous_target)
            or self.result.commit == self.previous_target
        ):
            raise ValueError(
                "Managed delivery must bind the exact reviewed source and literal target."
            )
        if self.method == "fast-forward" and (
            self.result.commit,
            self.result.tree,
            self.merge_base,
        ) != (source.head, source.tree, self.previous_target):
            raise ValueError(
                "Fast-forward must deliver the exact source onto its pinned ancestor."
            )
        if self.method in {"squash", "rebase"}:
            approved = self.transformation
            if approved is None or (
                approved.plan.inputs.review,
                approved.plan.inputs.target,
                approved.plan.inputs.previous_target,
                approved.plan.inputs.merge_base,
                approved.plan.inputs.method,
                approved.plan.inputs.application,
                approved.plan.result,
            ) != (
                self.review,
                self.target,
                self.previous_target,
                self.merge_base,
                self.method,
                self.application,
                self.result,
            ):
                raise ValueError(
                    "The independently approved transformation differs from this intent."
                )
        elif self.transformation is not None:
            raise ValueError(
                "Ordinary merge and fast-forward take no transformation approval."
            )
        return self

    @property
    def content(self) -> bytes:
        return rfc8785.dumps(self.model_dump(mode="json", by_alias=True))

    @property
    def digest(self) -> str:
        return sha256(self.content).hexdigest()

    @property
    def operation(self) -> str:
        return f"delivery-claim-{self.digest}"

    @property
    def manifest_path(self) -> str:
        root = PurePosixPath(story_event_path(self.review.story)).parent
        return f"{root}/evidence/delivery-admission/{self.digest}.json"


class TargetMutationGrant(AttemptFact):
    intent: DIGEST
    authorization: Text
    proof_refs: ProofRefs


type MutationAuthority = Callable[[DeliveryIntent], TargetMutationGrant | None]


class HostedMergeReservation(AttemptFact):
    """A published C83 dispatch reservation for the exact hosted operation."""

    repository: Text
    pull_request: Positive
    incarnation: Text
    dispatch: Text
    read: ReadExpectation

    @model_validator(mode="after")
    def published_reservation(self) -> Self:
        if self.read.digest is None:
            raise ValueError("A hosted dispatch requires a published reservation.")
        return self


class DeliveryClaim(AttemptFact):
    schema_version: Literal["aitm.delivery-claim/v1"] = Field(
        default="aitm.delivery-claim/v1", alias="schema"
    )
    intent: DeliveryIntent
    grant: TargetMutationGrant
    binding: Text
    code_revision: ObjectId
    hosted: HostedMergeReservation | None = Field(
        default=None, exclude_if=lambda value: value is None
    )
    publication_attempt: Annotated[str, Field(pattern=r"^[0-9a-f]{32}$")] | None = (
        Field(default=None, exclude_if=lambda value: value is None)
    )

    @model_validator(mode="after")
    def exact_grant(self) -> Self:
        if self.grant.intent != self.intent.digest:
            raise ValueError(
                "The explicit grant does not authorize this exact delivery intent."
            )
        if (self.hosted is None) != (self.publication_attempt is None):
            raise ValueError(
                "Hosted admission requires its fresh publication identity."
            )
        if (
            self.hosted is not None
            and self.hosted.repository != self.intent.target.repository
        ):
            raise ValueError("The hosted claim belongs to a different repository.")
        if self.intent.application is not None:
            current = self.intent.application.equivalence.candidate
            if self.hosted is None or (
                self.hosted.pull_request,
                self.hosted.incarnation,
            ) != (current.pull_request, current.incarnation):
                raise ValueError(
                    "The refreshed application differs from the hosted reservation."
                )
        return self

    @property
    def operation(self) -> str:
        """Give each host publisher its own operation while keeping one manifest path."""
        if self.publication_attempt is None:
            return self.intent.operation
        return f"{self.intent.operation}-{self.publication_attempt}"

    @property
    def content(self) -> bytes:
        return rfc8785.dumps(self.model_dump(mode="json", by_alias=True))

    @property
    def digest(self) -> str:
        return sha256(self.content).hexdigest()
