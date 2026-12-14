"""Strict portable evidence from an independently pinned producer."""

import json
from hashlib import sha256
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, AfterValidator, model_validator


def _text(value: str) -> str:
    if not value.strip() or not value.isprintable():
        raise ValueError("invalid identifier")
    return value


def _path(value: str) -> str:
    if (
        "\\" in value
        or ":" in value
        or any(p in {"", ".", ".."} for p in value.split("/"))
    ):
        raise ValueError("expected a relative repository path")
    return value


def _unique(values: list[str]) -> list[str]:
    if len(values) != len(set(values)):
        raise ValueError("duplicate identifier")
    return values


Id = Annotated[str, AfterValidator(_text)]
PathId = Annotated[Id, AfterValidator(_path)]
Tree = Annotated[str, Field(pattern=r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")]
Ids = Annotated[list[Id], AfterValidator(_unique)]
Paths = Annotated[list[PathId], AfterValidator(_unique)]


class Evidence(BaseModel):
    model_config = ConfigDict(strict=True, extra="forbid")

    version: Literal["aitm-tia/v1"] = Field(alias="schema")
    base: Tree
    tree: Tree
    request: Annotated[str, Field(pattern="^[0-9a-f]{64}$")] | None = None
    changes: Paths
    inventory: Ids
    mandatory: Ids
    readers: dict[PathId, Paths]
    owners: dict[PathId, Ids]
    uncertainty: Ids

    @model_validator(mode="after")
    def coherent(self) -> Self:
        if len(self.base) != len(self.tree) or bool(self.changes) != (
            self.base != self.tree
        ):
            raise ValueError("inconsistent change set")
        known = set(self.inventory)
        if not known or not known.issuperset(self.mandatory):
            raise ValueError("missing inventory or control")
        if any(not ids or not known.issuperset(ids) for ids in self.owners.values()):
            raise ValueError("unknown owner")
        return self


def _object(pairs):
    obj = dict(pairs)
    if len(pairs) != len(obj):
        raise ValueError("duplicate JSON key")
    return obj


def load(data: bytes, pin: str) -> Evidence:
    if sha256(data).hexdigest() != pin:
        raise ValueError("stale evidence")
    return Evidence.model_validate(
        json.loads(data.decode("utf-8"), object_pairs_hook=_object)
    )
