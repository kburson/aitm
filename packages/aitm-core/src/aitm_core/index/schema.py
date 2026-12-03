"""Versioned local SQLite projection for immutable planning trees."""

from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict

from aitm_core.models.lifecycle import Relationships

INDEX_VERSION = 1
DOCUMENT_TABLES = ("stories", "ideas", "drafts")
TABLES = (*DOCUMENT_TABLES, "events", "files", "search", "metadata")


class IndexRow(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    key: str
    kind: Literal["story", "idea", "draft"]
    title: str
    text: str
    path: str
    story_id: int | None = None
    state: str | None = None
    relationships: Relationships | None = None
    lessons: tuple[str, ...] = ()


@dataclass(frozen=True, slots=True)
class Query:
    text: str | None = None
    story: int | None = None
    stories_only: bool = False
