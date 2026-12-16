"""Plan and replay paired Project 24 delivery Actual updates."""

from argparse import ArgumentParser
from dataclasses import asdict, dataclass
from decimal import ROUND_HALF_EVEN, Decimal
from hashlib import sha256
from json import loads
from math import isfinite
from pathlib import Path
from re import fullmatch
from typing import Protocol

from .delivery import VERSION
from .filesystem import DashboardFilesystem
from .snapshot import REPOSITORY, _canonical, external_output_path


@dataclass(frozen=True, slots=True)
class ItemValue:
    actual: float | None
    coverage: str | None


@dataclass(frozen=True, slots=True)
class ItemIdentity:
    issue: int
    item_id: str
    repository: str = REPOSITORY
    project: int = 24


@dataclass(frozen=True, slots=True)
class ItemObservation:
    identity: ItemIdentity
    status: str
    value: ItemValue


class BoardWriter(Protocol):
    def owns_v1(self, identity: ItemIdentity) -> bool: ...
    def read(self, identity: ItemIdentity) -> ItemObservation: ...
    def set_actual(
        self, identity: ItemIdentity, value: float | None, *, expected: ItemValue
    ) -> None: ...
    def set_coverage(
        self, identity: ItemIdentity, value: str | None, *, expected: ItemValue
    ) -> None: ...


def _proposed(delivery: dict) -> ItemValue:
    coverage, elapsed = delivery.get("coverage"), delivery.get("actual_ms")
    if delivery.get("version") != VERSION:
        raise ValueError("Unrecognized delivery timing version")
    if coverage == "complete":
        if type(elapsed) is not int or not 0 <= elapsed < 2**53:
            raise ValueError("Complete delivery requires elapsed milliseconds")
        hours = float(
            (Decimal(elapsed) / 3_600_000).quantize(
                Decimal("0.0001"), rounding=ROUND_HALF_EVEN
            )
        )
    elif coverage in {"partial", "unknown"} and elapsed is None:
        hours = None
    else:
        raise ValueError("Incomplete delivery must leave Actual blank")
    label = f"Delivery v1 · {coverage.title()}"
    if delivery.get("cutoff_ms") is not None:
        label += f" · cutoff {delivery['cutoff_ms']} ms UTC"
    return ItemValue(hours, label)


def build_plan(snapshot, board):
    if snapshot["repository"] != REPOSITORY or not fullmatch(
        r"[0-9a-f]{40}", snapshot["planning"]["commit"]
    ):
        raise ValueError("Expected a pinned AITM planning snapshot")
    if board["totalCount"] != len(board["items"]):
        raise ValueError("Incomplete board export")
    stories = {row["id"]: row for row in snapshot["stories"]}
    if len(stories) != len(snapshot["stories"]):
        raise ValueError("Duplicate planning story")
    items, numbers, ids = [], set(), set()
    for entry in board["items"]:
        issue = entry.get("content") or {}
        if issue.get("type") != "Issue" or issue.get("repository") != REPOSITORY:
            continue
        number, item = issue["number"], entry["id"]
        if (
            type(number) is not int
            or number < 1
            or number in numbers
            or item in ids
            or not fullmatch(r"PVTI_[a-zA-Z0-9_-]+", item)
        ):
            raise ValueError("Invalid Project identity")
        numbers.add(number)
        ids.add(item)
        row = stories.get(number)
        before = ItemValue(entry.get("actual"), entry.get("actual coverage"))
        result = {
            "identity": asdict(ItemIdentity(number, item)),
            "before": asdict(before),
            "status": entry.get("status"),
            "estimate": entry.get("estimate"),
            "legacy_basis": (row or {}).get("estimate", {}) or {},
        }
        if row is None or entry.get("status") != "Done" or row["state"] != "done":
            result.update(
                action="hold", reason="completion-or-item-ownership-unverified"
            )
        elif "delivery" not in row:
            result.update(action="hold", reason="missing-current-delivery-projection")
        elif (
            before.actual is not None
            and (type(before.actual) not in (int, float) or not isfinite(before.actual))
        ) or (before.coverage is not None and type(before.coverage) is not str):
            result.update(action="hold", reason="invalid-archival-preimage")
        else:
            after = _proposed(row["delivery"])
            result.update(
                action="verify" if before == after else "update", after=asdict(after)
            )
        items.append(result)
    return {
        "schema": "aitm.delivery-board-plan/v1",
        "planning": snapshot["planning"],
        "snapshot_sha256": sha256(_canonical(snapshot)).hexdigest(),
        "board_export_sha256": sha256(_canonical(board)).hexdigest(),
        "items": sorted(items, key=lambda row: row["identity"]["issue"]),
    }


def apply_item(
    row: dict,
    *,
    manifest_digest: str,
    writer: BoardWriter,
    rollback: bool = False,
) -> None:
    """Apply a verified archived preimage and converge after any lost acknowledgment."""
    if not fullmatch(r"[0-9a-f]{64}", manifest_digest):
        raise ValueError("Expected the retained rollback manifest digest")
    if row["action"] not in {"update", "verify"} or row["status"] != "Done":
        raise ValueError("Project item is held")
    identity = ItemIdentity(**row["identity"])
    if (identity.repository, identity.project) != (REPOSITORY, 24):
        raise ValueError("Project authority differs")
    before, after = ItemValue(**row["before"]), ItemValue(**row["after"])
    operation = "Pending rollback" if rollback else "Pending verification"
    if rollback:
        before, after = after, before
    pending = f"Delivery v1 · {operation} · {manifest_digest}"
    possible = {
        before,
        after,
        ItemValue(before.actual, pending),
        ItemValue(after.actual, pending),
    }

    def current_value():
        check = getattr(writer, "owns_v1", None)
        if check is None or check(identity) is not True:
            raise ValueError("Legacy delivery ownership unverified")
        live = writer.read(identity)
        if check(identity) is not True:
            raise ValueError("Legacy delivery ownership unverified")
        if live.identity != identity or live.status != "Done":
            raise ValueError("Project item identity or completion drifted")
        return live.value

    def read():
        value = current_value()
        if value not in possible:
            raise ValueError("Project item drifted from the archived preimage")
        return value

    current = read()
    if current == after:
        return
    if current == before:
        writer.set_coverage(identity, pending, expected=current)
    current = read()
    if current != after and current.coverage != pending:
        raise ValueError("Pending coverage was not verified")
    if current.actual != after.actual:
        writer.set_actual(identity, after.actual, expected=current)
    current = read()
    if current.actual != after.actual:
        raise ValueError("Projected Actual was not verified")
    if current.coverage != after.coverage:
        writer.set_coverage(identity, after.coverage, expected=current)
    final = current_value()
    if final != after:
        if final.coverage == after.coverage:
            writer.set_coverage(identity, pending, expected=final)
            if current_value().coverage != pending:
                raise ValueError("Project drift could not be marked pending")
        raise ValueError("Final Actual and coverage were not verified")


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--board", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    options = parser.parse_args()
    filesystem = DashboardFilesystem()
    snapshot, board = (
        loads(filesystem.load_utf8(path)) for path in (options.snapshot, options.board)
    )
    report = build_plan(snapshot, board)
    filesystem.publish(
        options.output.parent,
        {options.output.name: _canonical(report)},
        external_output_path,
        create_directory=False,
    )


if __name__ == "__main__":
    main()
