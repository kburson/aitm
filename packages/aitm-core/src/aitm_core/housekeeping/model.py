"""Immutable evidence boundary. Only the trusted host supplies accepted facts."""

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Literal

from aitm_core.machine.guards import GuardDecision

type Value = str | int | float | bool | None | tuple[Value, ...]


@dataclass(frozen=True, slots=True)
class Scope:
    installation: str
    repo: str
    story: int
    project: str
    item: str
    cycle: str
    generation: int
    revision: str
    graph: str
    policy: str
    workflow: str
    evidence: str
    start: int
    cutoff: int
    outcome: str
    mode: Literal["local", "hosted"]
    kind: str = "story"


@dataclass(frozen=True, slots=True, order=True)
class Target:
    authority: str
    story: int
    field: str


@dataclass(frozen=True, slots=True)
class Observation:
    value: Value
    version: str
    complete: bool = True


@dataclass(frozen=True, slots=True)
class Delta:
    target: Target
    prior: Observation
    desired: Value


@dataclass(frozen=True, slots=True)
class Facts:
    scope: Scope
    accepted: Mapping[str, Value]
    observations: Mapping[Target, Observation]
    updated: tuple[str, ...] = ()

    def __post_init__(self):
        for key in ("accepted", "observations"):
            object.__setattr__(self, key, MappingProxyType(dict(getattr(self, key))))


@dataclass(frozen=True, slots=True)
class Result:
    decision: GuardDecision
    comparisons: tuple[Delta, ...] = ()
    proposals: tuple[Delta, ...] = ()
    evidence: tuple[str, ...] = ()
    exception: str | None = None
    training_excluded: bool = False
