"""Immutable metrics v2 records. Admission of evidence belongs to the trusted host."""

from decimal import ROUND_HALF_EVEN, Context, Decimal
from enum import StrEnum
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

VERSION = "aitm.metrics/v2"
type Nat = Annotated[int, Field(ge=0, lt=2**53)]
type Story = Annotated[int, Field(gt=0, lt=2**53)]
type Ref = Annotated[str, Field(pattern=r"^[A-Za-z0-9][A-Za-z0-9_-]{0,95}$")]
type Digest = Annotated[str, Field(pattern=r"^[a-f0-9]{64}$")]
type DecimalText = Annotated[
    str, Field(pattern=r"^(0|[1-9][0-9]{0,37})(\.[0-9]{1,18})?$")
]
type Currency = Annotated[str, Field(pattern=r"^[A-Z]{3}$")]


class Record(BaseModel):
    model_config = ConfigDict(
        frozen=True, extra="forbid", strict=True, revalidate_instances="always"
    )


class Scope(Record):
    project: Ref
    root: Story
    story: Story
    tree: Digest
    parents: tuple[tuple[Story, Story], ...] = ()

    @model_validator(mode="after")
    def rooted(self) -> Self:
        parents = dict(self.parents)
        if len(parents) != len(self.parents) or self.root in parents:
            raise ValueError("multiple parents or parent of root")
        reached = {self.root}
        for node in (self.story, *parents):
            path = set()
            while node not in reached:
                if node in path or node not in parents:
                    raise ValueError("cycle or detached story")
                path.add(node)
                node = parents[node]
            reached.update(path)
        return self


class Assignment(Record):
    assignment: Ref
    story: Story
    actor: Ref
    role: Ref
    attempt: Ref
    workspace: Ref | None = None
    parent: Ref | None = None
    phase: Ref | None = None
    predecessors: tuple[Ref, ...] = ()
    parallel_group: Ref | None = None
    exclusive: bool = True


class PlanRevision(Record):
    scope: Scope
    cycle: Ref
    revision: Digest
    predecessor: Digest | None = None
    effective_ms: Nat
    acknowledgment: Digest
    clock: Ref
    producers: Annotated[tuple[Ref, ...], Field(min_length=1)]
    routes: Annotated[tuple[Ref, ...], Field(min_length=1)]
    assignments: tuple[Assignment, ...]
    integration_owner: Ref
    gates: tuple[Ref, ...] = ()

    @model_validator(mode="after")
    def enrolled(self) -> Self:
        stories = {self.scope.root, *dict(self.scope.parents)}
        if any(a.story not in stories for a in self.assignments):
            raise ValueError("assignment outside membership")
        if len({a.assignment for a in self.assignments}) != len(self.assignments):
            raise ValueError("duplicate assignment")
        return self


class Fact(Record):
    scope: Scope
    plan: Digest
    cycle: Ref
    attempt: Ref
    producer: Ref
    sequence: Nat
    previous: Digest | None
    event: Ref
    occurrence: Ref
    source: Digest
    payload: Digest
    kind: Ref
    at_ms: Nat
    clock: Ref
    precision: Ref
    actor: Ref | None = None
    assignment: Ref | None = None
    route: Ref | None = None
    operation: Ref | None = None
    causes: tuple[Ref, ...] = ()


class Checkpoint(Record):
    scope: Scope
    plan: Digest
    cycle: Ref
    producer: Ref
    sequence: Nat
    head: Digest
    cutoff_ms: Nat


class Unit(StrEnum):
    MS = "ms"
    AGENT_MS = "agent_ms"
    TOKENS = "tokens"
    MONEY = "money"
    RATIO = "ratio"


class Basis(StrEnum):
    GROSS = "gross"
    CLOSED_GAP = "closed_gap"
    PARKED = "parked"
    USER_ONLY = "user_only"
    ACTUAL = "actual"
    APPROVAL = "approval"
    BOARD = "board"
    POST_MERGE = "post_merge"
    CI = "ci"
    TOOL = "tool"
    REVIEW = "review"
    OCCUPANCY = "occupancy"
    IDLE = "idle"
    UNCLASSIFIED = "unclassified"
    ENGAGED_WALL = "engaged_wall"
    EFFORT = "effort"
    OVERLAP = "overlap"
    CONCURRENCY = "concurrency"
    CACHED = "cached"
    NEW = "new"
    OUTPUT = "output"
    CACHE_WRITE = "cache_write"
    REASONING = "reasoning"
    TOTAL = "total"
    BILLED = "billed"
    ESTIMATED = "estimated"
    REPORTED = "reported"

    @property
    def unit(self) -> Unit:
        match self:
            case Basis.BILLED | Basis.ESTIMATED | Basis.REPORTED:
                return Unit.MONEY
            case (
                Basis.OUTPUT
                | Basis.NEW
                | Basis.CACHED
                | Basis.CACHE_WRITE
                | Basis.REASONING
                | Basis.TOTAL
            ):
                return Unit.TOKENS
            case (
                Basis.EFFORT
                | Basis.OVERLAP
                | Basis.OCCUPANCY
                | Basis.IDLE
                | Basis.UNCLASSIFIED
            ):
                return Unit.AGENT_MS
            case Basis.CONCURRENCY:
                return Unit.RATIO
            case _:
                return Unit.MS


class Dimension(Record):
    basis: Basis
    unit: Unit
    currency: Currency | None = None
    price: Digest | None = None

    @model_validator(mode="after")
    def compatible(self) -> Self:
        if self.unit != self.basis.unit or (self.currency is not None) != (
            self.unit == Unit.MONEY
        ):
            raise ValueError("incompatible metric units")
        if self.basis != Basis.ESTIMATED and self.price is not None:
            raise ValueError("only estimates carry rate pins")
        return self


class Quantity(Dimension):
    value: DecimalText

    @model_validator(mode="after")
    def exact(self) -> Self:
        if self.basis == Basis.ESTIMATED and self.price is None:
            raise ValueError("estimated amount requires a price pin")
        if self.unit != Unit.MONEY and (self.unit != Unit.TOKENS or "." in self.value):
            raise ValueError("expected money or integral tokens")
        return self


class Contribution(Record):
    occurrence: Ref
    source: Digest
    scope: Scope
    cycle: Ref
    attempt: Ref
    plan: Digest
    kind: Ref
    actor: Ref | None = None
    assignment: Ref | None = None
    start_ms: Nat
    end_ms: Nat
    consumers: tuple[Story, ...] = ()
    quantities: tuple[Quantity, ...] = ()

    @model_validator(mode="after")
    def ordered(self) -> Self:
        if self.end_ms < self.start_ms:
            raise ValueError("reversed contribution")
        return self


class Coverage(StrEnum):
    COMPLETE = "complete"
    PARTIAL = "partial"
    UNKNOWN = "unknown"


class Measure(Dimension):
    coverage: Coverage
    cutoff_ms: Nat
    reasons: tuple[Ref, ...] = ()
    verified: Nat | DecimalText | None = None
    observed: Nat | DecimalText | None = None
    view: Literal["direct", "shared", "descendant", "inclusive"] = "inclusive"
    subject: Ref | None = None

    @model_validator(mode="after")
    def supported(self) -> Self:
        complete = self.coverage == Coverage.COMPLETE
        if complete != (self.verified is not None) or complete == bool(self.reasons):
            raise ValueError("coverage contradicts verified value or reasons")
        if self.observed is not None and self.coverage != Coverage.PARTIAL:
            raise ValueError("only partial coverage can have a subtotal")
        value = self.verified if complete else self.observed
        if self.unit == Unit.RATIO and self.observed is not None:
            raise ValueError("ratios cannot have subtotals")
        if value is not None:
            if self.unit in (Unit.MONEY, Unit.TOKENS):
                Quantity(
                    basis=self.basis,
                    unit=self.unit,
                    currency=self.currency,
                    price=self.price,
                    value=value,
                )
            elif isinstance(value, str) != (self.unit == Unit.RATIO):
                raise ValueError("expected integer durations and decimal ratios")
        return self


class Cycle(Record):
    cycle: Ref
    pickup_ms: Nat | None = None
    ack_ms: Nat | None = None

    @model_validator(mode="after")
    def ordered(self) -> Self:
        if (
            self.ack_ms is not None
            and self.pickup_ms is not None
            and self.ack_ms < self.pickup_ms
        ):
            raise ValueError("reversed cycle")
        return self


def _lower_bound(measure: Measure | None) -> int:
    """A missing duration imposes no lower bound on the partition."""
    if measure is None:
        return 0
    return measure.verified if measure.verified is not None else measure.observed or 0


def _check_work(population: dict[Basis, Measure], limit: int) -> None:
    wall = population.get(Basis.ENGAGED_WALL)
    effort = population.get(Basis.EFFORT)
    overlap = population.get(Basis.OVERLAP)
    # Effort = wall + overlap. Missing and partial values give lower
    # bounds only. Positive work must occupy at least one millisecond.
    minimum_wall = _lower_bound(wall)
    if _lower_bound(effort) or _lower_bound(overlap):
        minimum_wall = max(1, minimum_wall)
    maximum_wall = limit
    if wall and wall.verified is not None:
        maximum_wall = min(limit, wall.verified)
    if minimum_wall > maximum_wall:
        raise ValueError("engagement exceeds possible wall time")
    if effort and effort.verified is not None:
        if minimum_wall + _lower_bound(overlap) > effort.verified:
            raise ValueError("engagement and overlap exceed effort")
    if overlap and overlap.verified is not None:
        if maximum_wall + overlap.verified < _lower_bound(effort):
            raise ValueError("effort requires more wall time than available")


class Report(Record):
    version: Literal["aitm.metrics/v2"]
    scope: Scope
    plan: Digest
    manifest: Digest
    calculation: Ref
    cutoff_ms: Nat
    predecessor: Digest | None = None
    pricing: Digest | None = None
    cycles: Annotated[tuple[Cycle, ...], Field(min_length=1)]
    measures: Annotated[tuple[Measure, ...], Field(min_length=1)]

    def _windows(self, cutoff: int) -> tuple[int | None, int | None]:
        """Return evidenced cycle and intervening gap budgets, preserving absence."""
        window = gap = previous_end = None
        for index, cycle in enumerate(self.cycles):
            start, end = cycle.pickup_ms, cycle.ack_ms
            if end is None and index == len(self.cycles) - 1:
                end = cutoff
            if start is not None and start <= cutoff and end is not None:
                window = (window or 0) + min(end, cutoff) - start
                if previous_end is not None:
                    gap = (gap or 0) + start - previous_end
                previous_end = end
            else:
                # Never bridge a missing boundary with the next cycle.
                previous_end = None
        return window, gap

    @model_validator(mode="after")
    def consistent(self) -> Self:
        if len({c.cycle for c in self.cycles}) != len(self.cycles):
            raise ValueError("repeated cycle")
        last = 0
        bounded = True
        for cycle in self.cycles:
            for endpoint in (cycle.pickup_ms, cycle.ack_ms):
                if endpoint is None:
                    bounded = False
                elif not last <= endpoint <= self.cutoff_ms:
                    raise ValueError("unordered or future cycle")
                else:
                    last = endpoint
        available, gap = self._windows(self.cutoff_ms)
        window_ms = available or 0
        calendar = {
            Basis.GROSS: None if available is None else available + (gap or 0),
            Basis.CLOSED_GAP: 0 if bounded and len(self.cycles) == 1 else gap,
        }
        keys = {}
        clock = {}
        work = {}
        parts = {Basis.ACTUAL, Basis.PARKED, Basis.USER_ONLY}
        clock_bases = parts | {Basis.GROSS, Basis.CLOSED_GAP}
        for m in self.measures:
            key = (m.basis, m.view, m.subject, m.currency, m.price)
            if key in keys or m.cutoff_ms > self.cutoff_ms:
                raise ValueError("duplicate or future measure")
            keys[key] = m
            if m.price is not None and m.price != self.pricing:
                raise ValueError("inconsistent price pin")
            if m.basis in clock_bases:
                if (
                    m.view != "inclusive"
                    or m.subject is not None
                    or m.cutoff_ms != self.cutoff_ms
                ):
                    raise ValueError(
                        "delivery clock must cover the report scope at its cutoff"
                    )
                if m.verified is not None and not bounded:
                    raise ValueError("missing acknowledged cycle at cutoff")
                if m.basis in parts:
                    if m.observed is not None and available is None:
                        raise ValueError("missing observed cycle window")
                    clock[m.basis] = m
                elif m.verified is not None or m.observed is not None:
                    expected = calendar[m.basis]
                    if (
                        expected is None
                        or (m.verified is not None and m.verified != expected)
                        or _lower_bound(m) > expected
                    ):
                        raise ValueError(
                            "calendar duration differs from cycle boundaries"
                        )
            if m.basis in (Basis.EFFORT, Basis.ENGAGED_WALL, Basis.OVERLAP):
                work.setdefault((m.view, m.subject, m.cutoff_ms), {})[m.basis] = m

        actual = clock.get(Basis.ACTUAL)
        if actual is not None and actual.verified is not None:
            if (
                clock.keys() != parts
                or any(m.verified is None for m in clock.values())
                or sum(m.verified for m in clock.values()) != window_ms
            ):
                raise ValueError(
                    "verified delivery requires both exclusions and exact reconciliation"
                )
        excluded = sum(
            _lower_bound(m) for basis, m in clock.items() if basis != Basis.ACTUAL
        )
        if excluded + _lower_bound(actual) > window_ms:
            raise ValueError("observed time exceeds possible cycle windows")
        for (_, _, cutoff), population in work.items():
            limit = min(window_ms - excluded, self._windows(cutoff)[0] or 0)
            _check_work(population, limit)
            inclusive = work.get(("inclusive", None, cutoff), {})
            for basis, amount in population.items():
                whole = inclusive.get(basis)
                if (
                    whole
                    and whole.verified is not None
                    and _lower_bound(amount) > whole.verified
                ):
                    raise ValueError("attribution exceeds inclusive total")
        for ratio in self.measures:
            if ratio.basis != Basis.CONCURRENCY or ratio.verified is None:
                continue
            actual = keys.get((Basis.ACTUAL, ratio.view, ratio.subject, None, None))
            effort = keys.get((Basis.EFFORT, ratio.view, ratio.subject, None, None))
            if (
                not actual
                or not actual.verified
                or not effort
                or effort.verified is None
                or not actual.cutoff_ms == effort.cutoff_ms == ratio.cutoff_ms
            ):
                raise ValueError("incomparable ratio inputs")
            ctx = Context(prec=40, rounding=ROUND_HALF_EVEN)
            expected = ctx.quantize(
                ctx.divide(Decimal(effort.verified), Decimal(actual.verified)),
                Decimal("1e-18"),
            )
            if Decimal(ratio.verified) != expected:
                raise ValueError("inconsistent concurrency")
        return self


class Decision(Record):
    admitted: bool
    reasons: tuple[Ref, ...] = ()
