"""Pinned metrics migration and recovery for exclusive controlled boards only."""

from dataclasses import dataclass, replace
from decimal import ROUND_HALF_EVEN, Context, Decimal, localcontext
from re import fullmatch
from typing import Protocol

from aitm_core.metrics.codec import TrustedPin, decode

from .host import METRICS_FIELDS

type Values = tuple[tuple[str, str | Decimal], ...]


class Held(ValueError):
    """Do not publish or consume this revision."""


@dataclass(frozen=True)
class Target:
    project: str
    story: int
    board_id: str
    item_id: str
    currency: str
    fields: tuple[tuple[str, str, str], ...]


def _ordered(values: Values) -> Values:
    # Canonicalize by field name without losing duplicate keys.
    return tuple(sorted(values, key=lambda pair: pair[0]))


@dataclass(frozen=True)
class Preview:
    raw: bytes
    pin: TrustedPin
    target: Target
    provenance: str
    sequence: int
    before: Values
    after: Values
    exact: tuple[tuple[str, str | int | None], ...]
    hold: str | None

    def stages(self) -> list[Values]:
        """Index zero records the intent before any mutation."""
        values = dict(self.before)
        stages = [self.before]
        values["Metrics state"] = "pending"
        stages.append(_ordered(tuple(values.items())))
        target = dict(self.after)
        for key in METRICS_FIELDS:
            if key == "Metrics state" or values.get(key) == target.get(key):
                continue
            if key in target:
                values[key] = target[key]
            else:
                del values[key]
            stages.append(_ordered(tuple(values.items())))
        return [*stages, self.after]


@dataclass(frozen=True)
class Receipt:
    plan: Preview
    step: int
    rollback: bool


@dataclass(frozen=True)
class Board:
    """Fresh fenced observation. Host supplies independently approved pins."""

    target: Target
    latest: TrustedPin
    provenance: str
    values: Values
    exclusive: bool = False
    history: tuple[Receipt, ...] = ()

    def __post_init__(self):
        object.__setattr__(self, "values", _ordered(self.values))


class ControlledBoard(Protocol):
    """Host must fence the entire target, including latest and ownership."""

    def read(self) -> Board: ...

    def commit(self, expected: Board, updated: Board) -> None:
        """Atomically compare all state and persist receipt plus one edit or raise."""
        ...


def _mapping(target: Target) -> bool:
    return (
        bool(target.board_id and target.item_id)
        and fullmatch("[A-Z]{3}", target.currency) is not None
        and len(target.fields) == len(METRICS_FIELDS)
        and len({i for _, i, _ in target.fields if i}) == len(METRICS_FIELDS)
        and {k: t for k, _, t in target.fields} == METRICS_FIELDS
    )


def _well_typed(values: Values) -> bool:
    return all(
        type(v) is Decimal and v.is_finite()
        if METRICS_FIELDS.get(k) == "NUMBER"
        else type(v) is str
        for k, v in values
    )


def _hold(board, pin, report):
    target = board.target
    if pin != board.latest or (target.project, target.story) != (
        pin.project,
        pin.story,
    ):
        return "scope or revision"
    if report.calculation != "metrics_v2" or report.cycles[-1].ack_ms is None:
        return "unsupported or unacknowledged"
    if not _mapping(target):
        return "field mapping"
    values = dict(board.values)
    if (
        len(values) != len(board.values)
        or not isinstance(values.get("Estimate basis"), str)
        or not values["Estimate basis"].strip()
    ):
        return "estimate basis or duplicate fields"
    if "Estimate" not in values or not _well_typed(board.values):
        return "estimate"
    if board.provenance != "new":
        return "protected provenance"
    # A fully reversed intent remains in the audit log but no longer owns
    # the restored row. Follow the saved sequence back to the last owner.
    # A sealed successor can name an interrupted, subsequently reversed
    # correction. Its receipt proves the intermediate link even though
    # the restored row still carries an earlier revision.
    reversed_plans = {}
    history = board.history
    while history and history[-1].rollback and history[-1].step == 0:
        released = history[-1].plan
        reversed_plans[released.pin.digest] = released
        history = history[: released.sequence]
    if not history:
        if values.keys() - {"Estimate", "Estimate basis"}:
            return "unowned preimage"
    else:
        prior = history[-1]
        predecessor = reversed_plans.get(report.predecessor, prior.plan)
        if (
            prior.rollback
            or prior.step != len(prior.plan.stages()) - 1
            or prior.plan.after != board.values
            or prior.plan.target != target
            or report.predecessor != predecessor.pin.digest
            or report.cutoff_ms < decode(predecessor.raw, predecessor.pin).cutoff_ms
        ):
            return "unverified predecessor"
    return None


def preview(raw: bytes, pin: TrustedPin, board: Board) -> Preview:
    report = decode(raw, pin)
    currency = board.target.currency
    values = dict(board.values)
    exact = []
    for name, basis, label in (
        ("Actual", "actual", "delivery hours"),
        ("Agent Effort", "effort", "agent-hours"),
        ("Cost", "billed", f"verified billed {currency}"),
    ):
        rows = [
            m
            for m in report.measures
            if m.view == "inclusive" and m.subject is None and m.basis == basis
        ]
        row = rows[0] if len(rows) == 1 else None
        if row and (
            row.cutoff_ms != report.cutoff_ms
            or (basis == "billed" and row.currency != currency)
        ):
            row = None
        values[name + " basis"] = label
        values[name + " coverage"] = row.coverage.value if row else "unknown"
        value = row.verified if row else None
        exact.append((name, value))
        if value is None:
            values.pop(name, None)
        elif basis == "billed":
            values[name] = Decimal(value)
        else:
            with localcontext(Context(prec=40, rounding=ROUND_HALF_EVEN)):
                values[name] = (Decimal(value) / 3600000).quantize(Decimal("0.0001"))
    values["Report revision"] = pin.digest
    values["Metrics state"] = "current"
    return Preview(
        raw,
        pin,
        board.target,
        board.provenance,
        len(board.history),
        board.values,
        _ordered(tuple(values.items())),
        tuple(exact),
        _hold(board, pin, report),
    )


def _position(plan, board, stages, *, rollback=False):
    if (
        plan.hold
        or not _well_typed(board.values)
        or not _well_typed(plan.before + plan.after)
        or board.target != plan.target
        or (
            board.latest != plan.pin
            and not (
                rollback
                and board.latest
                == plan.pin.model_copy(update={"digest": board.latest.digest})
            )
        )
        or board.provenance != plan.provenance
    ):
        raise Held(plan.hold or "authority changed")
    if len(board.history) == plan.sequence:
        if preview(plan.raw, plan.pin, board) != plan:
            raise Held("preview changed")
        return -1, False
    if not board.history:
        raise Held("missing intent")
    last = board.history[-1]
    if last.plan != plan or board.values != stages[last.step]:
        raise Held("conflicting revision or manual edit")
    if board.latest != plan.pin and last.step == len(stages) - 1:
        raise Held("superseded publication already complete")
    return last.step, last.rollback


def current(plan: Preview, host: ControlledBoard) -> Values:
    stages = plan.stages()
    board = host.read()
    if _position(plan, board, stages) != (len(stages) - 1, False):
        raise Held("not current")
    return board.values


def publish(plan: Preview, host: ControlledBoard, *, rollback=False) -> Values:
    """Resume only from a proved receipt. Reverse the exact owned prefix."""
    stages = plan.stages()
    board = host.read()
    step, reversing = _position(plan, board, stages, rollback=rollback)
    if board.exclusive is not True or (reversing and not rollback):
        raise Held("exclusive authority or direction")
    if rollback and step < 0:
        raise Held("no owned intent")
    # Even an intent-only rollback must durably release the preimage.
    if rollback:
        steps = range(max(0, step - 1), -1, -1) if step or not reversing else ()
    else:
        steps = range(step + 1, len(stages))
    for step in steps:
        receipt = Receipt(plan, step, rollback)
        expected = replace(
            board, history=(*board.history, receipt), values=stages[step]
        )
        host.commit(board, expected)
        board = host.read()
        if not _well_typed(board.values) or board != expected:
            raise Held("readback mismatch")
    return board.values
