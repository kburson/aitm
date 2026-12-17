"""Controlled GitHub projection. No fallback to unconditional GraphQL mutations."""

from dataclasses import asdict, dataclass
from math import isfinite
from typing import Protocol

from aitm_core.housekeeping.model import Observation, Target, Value
from aitm_core.providers.housekeeping import Hold

from .host import Host, Unavailable


@dataclass(frozen=True)
class Binding:
    issue: str
    item: str
    field: str
    kind: str
    options: tuple[str, ...] = ()


@dataclass(frozen=True)
class Page:
    issue: str
    item: str
    field: str
    kind: str
    version: str
    values: tuple[Value, ...]
    cursor: str | None = None
    complete: bool = True


class ControlledBoard(Protocol):
    """Trusted transport pins repository, issue node, field and item identifiers."""

    def page(self, target: Target, cursor: str | None) -> Page: ...
    def compare(
        self, target: Target, prior: str, desired: Value, request: str
    ) -> None: ...


def parse_table(body):
    def cells(line):
        return tuple(v.strip() for v in line.strip().strip("|").split("|"))

    def count(value):
        if value.casefold() == "unknown":
            return None
        if not value.isdecimal():
            raise Hold("expected token count or Unknown")
        return int(value)

    rows = []
    lines = iter(body.splitlines())
    for line in lines:
        if line.strip().lstrip("#").strip().casefold() != "agent cost":
            continue
        if rows:
            raise Hold("ambiguous Agent Cost tables")
        header = next((line for line in lines if line.strip()), "")
        if cells(header) != (
            "Actor",
            "Scope",
            "Cached input",
            "New input",
            "Output",
            "Pricing basis",
            "Cutoff",
        ):
            raise Hold("require scoped Agent Cost columns")
        separator = cells(next(lines, ""))
        if len(separator) != 7 or any(cell.strip(":").strip("-") for cell in separator):
            raise Hold("invalid Agent Cost table")
        for line in lines:
            if not line.strip().startswith("|"):
                break
            actor, owner, cached, new, output, rate, cutoff = cells(line)
            rows.append(
                (
                    actor,
                    owner,
                    count(cached),
                    count(new),
                    count(output),
                    rate,
                    int(cutoff),
                )
            )
    if not rows:
        raise Hold("missing Agent Cost table")
    return tuple(sorted(rows))


@dataclass
class Projection:
    host: Host
    board: ControlledBoard
    bindings: dict[Target, Binding]

    def observe(self, scope, target):
        try:
            binding = self.bindings[target]
            if (
                scope.mode != "hosted"
                or scope.repo != self.host.scope.repository
                or target.authority != scope.repo
                or scope.project != self.host.scope.project
                or (target.story == scope.story and scope.item != binding.item)
                or (
                    target.story != scope.story
                    and target.field not in ("blocked", "child-links")
                )
            ):
                raise Hold("foreign projection")
            self.host.check()
            cursor = version = None
            seen = set()
            values = []
            while True:
                page = self.board.page(target, cursor)
                if (
                    not page.complete
                    or not page.version
                    or version
                    and page.version != version
                    or (page.issue, page.item, page.field, page.kind)
                    != (binding.issue, binding.item, binding.field, binding.kind)
                ):
                    raise Hold("partial, changed or foreign target")
                version = page.version
                values.extend(page.values)
                cursor = page.cursor
                if cursor is None:
                    break
                if not cursor or cursor in seen:
                    raise Hold("incomplete pagination")
                seen.add(cursor)
            if binding.kind == "RELATION":
                if len(set(values)) != len(values) or any(
                    type(v) is not int or v <= 0 for v in values
                ):
                    raise Hold("invalid relationship")
                value = tuple(sorted(values))
            else:
                (value,) = values
                if binding.kind == "NUMBER" and value is not None:
                    if type(value) not in (int, float) or not isfinite(value):
                        raise Hold("invalid number")
                    value = float(value)
                elif binding.kind == "SINGLE_SELECT" and value not in binding.options:
                    raise Hold("unmapped option")
                elif binding.kind == "BODY":
                    value = parse_table(value)
            return Observation(value, version)
        except (Unavailable, KeyError, TypeError, AttributeError) as exc:
            raise Hold("GitHub observation unavailable") from exc

    def apply(self, scope, delta, key):
        t = delta.target
        if t.field not in {
            "linked-pr",
            "blocked",
            "actual",
            "actual-coverage",
            "disposition",
            "cost",
        }:
            raise Hold("read-only field")
        if self.observe(scope, t) != delta.prior:
            raise Hold("stale target")
        binding = self.bindings[t]
        if binding.kind == "SINGLE_SELECT" and delta.desired not in binding.options:
            raise Hold("unmapped option")
        compare = getattr(self.board, "compare", None)
        if not callable(compare):
            raise Hold("conditional mutation unavailable, reconcile manually")

        def send(claim, request):
            claim.consume(scope, delta)
            compare(t, delta.prior.version, delta.desired, request)

        try:
            self.host._effect(
                key,
                "COMPARE",
                "housekeeping",
                [self.host.scope.actor_id, key.key, asdict(binding), asdict(delta)],
                conditional=send,
            )
        except Unavailable as exc:
            raise Hold("GitHub mutation unavailable") from exc
