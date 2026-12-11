"""Generate a read-only Project 24 cutover manifest from a pinned snapshot."""

import argparse
import hashlib
import json
import re
from decimal import Decimal, ROUND_HALF_EVEN
from pathlib import Path

from .delivery import VERSION
from .snapshot import REPOSITORY, _canonical, external_output_path
from .filesystem import DashboardFilesystem


def build_plan(snapshot, board):
    """Bind proposed writes to specific board items and their original values."""
    commit = snapshot["planning"]["commit"]
    if snapshot["repository"] != REPOSITORY or not re.fullmatch(
        r"[0-9a-f]{40}", commit
    ):
        raise ValueError("Expected a pinned AITM planning snapshot")
    if board["totalCount"] != len(board["items"]):
        raise ValueError("Board export is truncated")
    stories = {row["id"]: row for row in snapshot["stories"]}
    if len(stories) != len(snapshot["stories"]):
        raise ValueError("Duplicate planning story")
    items, seen = [], set()
    for entry in board["items"]:
        issue = entry.get("content") or {}
        if issue.get("type") != "Issue" or issue.get("repository") != REPOSITORY:
            continue
        number, item_id = issue["number"], entry["id"]
        if (
            type(number) is not int
            or number <= 0
            or not re.fullmatch(r"PVTI_[a-zA-Z0-9_-]+", item_id)
            or number in seen
        ):
            raise ValueError("Invalid or duplicate Project item")
        seen.add(number)
        row = stories.get(number)
        delivery = (row or {}).get("delivery") or {}
        before = {
            "actual": entry.get("actual"),
            "coverage": entry.get("actual coverage"),
        }
        estimate = (row or {}).get("estimate") or {}
        result = {
            "issue": number,
            "item_id": item_id,
            "status": entry.get("status"),
            "before": before,
            "estimate_before": entry.get("estimate"),
            "estimate_basis_before": entry.get("estimate basis"),
            "estimate_basis": estimate.get("measure_basis") or "Unknown",
        }
        if row is None or delivery.get("version") != VERSION:
            result.update(action="hold", reason="missing-versioned-planning-record")
        elif entry.get("status") != "Done" or row["state"] != "done":
            result.update(action="hold", reason="completion-not-confirmed")
        else:
            actual = delivery["actual"]
            coverage, milliseconds = actual["coverage"], actual["milliseconds"]
            if (
                coverage not in ("complete", "partial", "unknown")
                or (coverage == "unknown" and milliseconds is not None)
                or (
                    coverage != "unknown"
                    and (type(milliseconds) is not int or not 0 <= milliseconds < 2**53)
                )
            ):
                raise ValueError(f"Invalid delivery measure for #{number}")
            hours = (
                None
                if milliseconds is None
                else float(
                    (Decimal(milliseconds) / 3_600_000).quantize(
                        Decimal("0.0001"), rounding=ROUND_HALF_EVEN
                    )
                )
            )
            label = f"Delivery v1 · {coverage.title()}"
            if hours is not None and actual["evidence_through_utc"]:
                label += " through " + actual["evidence_through_utc"]
            after = {"actual": hours, "coverage": label}
            result.update(action="verify" if before == after else "update", after=after)
        items.append(result)
    return {
        "schema": "aitm.delivery-board-plan/v1",
        "repository": REPOSITORY,
        "project": 24,
        "planning": snapshot["planning"],
        "snapshot_sha256": hashlib.sha256(_canonical(snapshot)).hexdigest(),
        "board_export_sha256": hashlib.sha256(_canonical(board)).hexdigest(),
        "items": sorted(items, key=lambda item: item["issue"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, required=True)
    parser.add_argument("--board", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        filesystem = DashboardFilesystem()
        snapshot = json.loads(filesystem.load_utf8(args.snapshot))
        board = json.loads(filesystem.load_utf8(args.board))
        plan = build_plan(snapshot, board)
        filesystem.publish(
            args.output.parent,
            {args.output.name: _canonical(plan)},
            external_output_path,
            create_directory=False,
        )
    except (KeyError, OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
