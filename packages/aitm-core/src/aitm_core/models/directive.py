from dataclasses import dataclass
from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from aitm_core.models.lifecycle import StoryKind

Name = Annotated[str, Field(pattern=r"^[a-z][a-z0-9-]*$")]


class Registration(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class CapabilityScope(Registration):
    state_ids: tuple[Name, ...] = ()
    story_kinds: tuple[StoryKind, ...] = ()


class DirectiveStatus(StrEnum):
    AVAILABLE = "available"
    MISSING = "missing"
    DISABLED = "disabled"
    INCOMPATIBLE = "incompatible"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True, slots=True)
class DirectiveContent:
    path: str
    revision: str
    tree: str
    digest: str
    markdown: str


@dataclass(frozen=True, slots=True)
class DirectiveView:
    capability_id: str
    status: DirectiveStatus
    version: int | None = None
    scope: CapabilityScope | None = None
    requested_evidence: tuple[str, ...] = ()
    content: DirectiveContent | None = None
    reason: str | None = None
