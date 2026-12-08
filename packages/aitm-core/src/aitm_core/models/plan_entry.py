"""Immutable descriptions and provenance for reviewed plan entries."""

from hashlib import sha256
from typing import Annotated, Literal

import rfc8785
from pydantic import BaseModel, ConfigDict, Field

from aitm_core.models.events import DIGEST

Name = Annotated[str, Field(min_length=1, pattern=r"\S")]
Positive = Annotated[int, Field(gt=0)]


class IdentityFact(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class SourceDescription(IdentityFact):
    title: Name
    scope: Name
    actor: Name | None = None
    want: Name | None = None
    so_that: Name | None = None


class PlanEntrySource(IdentityFact):
    kind: Literal["plan-entry"] = "plan-entry"
    parent: Positive
    entry_key: Name
    design_digest: DIGEST
    plan_digest: DIGEST
    entry_digest: DIGEST
    descriptor: SourceDescription

    @property
    def identity(self) -> str:
        return f"{self.parent}:{self.entry_key}"

    @property
    def digest(self) -> str:
        return self.entry_digest

    @property
    def semantic_key(self) -> str:
        return sha256(
            rfc8785.dumps([self.kind, self.parent, self.entry_key])
        ).hexdigest()
