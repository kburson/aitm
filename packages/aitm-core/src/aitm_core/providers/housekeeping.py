"""Provider capability scoped to a single authorized comparison and write."""

from dataclasses import dataclass, field
from threading import Lock
from typing import Protocol

from aitm_core.housekeeping.model import Delta, Observation, Scope, Target


class Hold(ValueError):
    """The operation cannot safely continue with the current observations."""


@dataclass(slots=True, frozen=True)
class Claim:
    key: str
    scope: Scope
    delta: Delta
    _used: bool = field(init=False, default=False)
    _lock: Lock = field(init=False, default_factory=Lock)

    def consume(self, scope: Scope, delta: Delta) -> None:
        with self._lock:
            if self._used or (self.scope, self.delta) != (scope, delta):
                raise Hold("consumed or mismatched housekeeping claim")
            object.__setattr__(self, "_used", True)


class Projection(Protocol):
    def observe(self, scope: Scope, target: Target) -> Observation: ...
    def apply(self, scope: Scope, delta: Delta, key: Claim) -> None: ...


class Unavailable(Hold):
    """Required evidence or an authorized field binding is unavailable."""


@dataclass(frozen=True, slots=True)
class FieldBinding:
    target: Target
    project: str
    item: str
    field_id: str
    data_type: str
    writable: bool


class Bindings(Protocol):
    def lookup(self, target: Target) -> FieldBinding:
        """Resolve within the bound scope or raise Unavailable."""
        ...
