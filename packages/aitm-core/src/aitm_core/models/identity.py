"""Typed source and delivery coordinates prepared before graduation authority."""

from base64 import b64decode, b64encode
from hashlib import sha256
from typing import Annotated, Literal, Self

import rfc8785
from pydantic import Field, model_validator

from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import EntityRef
from aitm_core.models.config import DeliveryTarget as DeliveryTarget
from aitm_core.models.config import Name, Oid
from aitm_core.models.events import DIGEST
from aitm_core.models.operations import FinalizationIntent, Positive, ReadExpectation
from aitm_core.models.plan_entry import IdentityFact, PlanEntrySource
from aitm_core.models.plan_entry import SourceDescription as SourceDescription


class DraftSource(IdentityFact):
    kind: Literal["draft"] = "draft"
    entity: EntityRef
    snapshot: SourceSnapshot
    draft_tree: Oid
    document_digest: DIGEST

    @model_validator(mode="after")
    def check_draft(self) -> Self:
        if not self.entity.document.startswith(".aitm/drafts/"):
            raise ValueError("a draft source requires a draft document")
        return self

    @property
    def identity(self) -> str:
        return self.entity.identity

    @property
    def digest(self) -> str:
        return self.document_digest

    @property
    def semantic_key(self) -> str:
        return sha256(rfc8785.dumps([self.kind, self.entity.identity])).hexdigest()


FrozenSource = Annotated[DraftSource | PlanEntrySource, Field(discriminator="kind")]


class FrozenFinalization(IdentityFact):
    """Portable, typed semantic finalizer input before a child number is chosen."""

    kind: Name
    version: Positive
    related_preconditions: tuple[ReadExpectation, ...]
    payload_base64: str

    @classmethod
    def from_intent(cls, intent: FinalizationIntent) -> Self:
        return cls(
            kind=intent.kind,
            version=intent.version,
            related_preconditions=intent.related_preconditions,
            payload_base64=b64encode(intent.payload).decode("ascii"),
        )

    def to_intent(self) -> FinalizationIntent:
        return FinalizationIntent(
            kind=self.kind,
            version=self.version,
            related_preconditions=self.related_preconditions,
            payload=b64decode(self.payload_base64, validate=True),
        )

    @model_validator(mode="after")
    def check_payload(self) -> Self:
        if b64encode(self.to_intent().payload).decode("ascii") != self.payload_base64:
            raise ValueError("finalizer payload must have a canonical base64 encoding")
        return self
