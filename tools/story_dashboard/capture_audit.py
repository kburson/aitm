"""Verify a delivery producer's retained events against its checkpoint cursors."""

import re

_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}")
_KINDS = {"start", "end", "handoff", "user-block", "user-unblock", "checkpoint"}


def check_capture(value):
    """Return paired user blocks, or reject a missing or conflicting event."""
    if not isinstance(value, dict) or set(value) != {
        "first_cursor",
        "last_cursor",
        "records",
    }:
        raise ValueError("missing capture checkpoints")
    first, last, records = value["first_cursor"], value["last_cursor"], value["records"]
    if (
        type(first) is not int
        or type(last) is not int
        or not 0 <= first < last
        or not isinstance(records, list)
    ):
        raise ValueError("invalid capture checkpoints")

    retained, identities = {}, {}
    for row in records:
        if not isinstance(row, dict) or set(row) - {
            "cursor",
            "id",
            "kind",
            "request",
            "at_utc",
        }:
            raise ValueError("invalid capture event")
        cursor, identity, kind = row.get("cursor"), row.get("id"), row.get("kind")
        if (
            type(cursor) is not int
            or not first <= cursor <= last
            or not isinstance(identity, str)
            or not _ID.fullmatch(identity)
            or not isinstance(kind, str)
            or kind not in _KINDS
        ):
            raise ValueError("invalid capture event")
        if (
            retained.setdefault(cursor, row) != row
            or identities.setdefault(identity, row) != row
        ):
            raise ValueError("conflicting capture event replay")

    if len(retained) != last - first + 1:
        raise ValueError("missing capture events")
    ordered = [retained[cursor] for cursor in sorted(retained)]
    if ordered[0]["kind"] != "start" or ordered[-1]["kind"] != "end":
        raise ValueError("missing pickup or terminal checkpoint")
    opened, used, paired = {}, set(), []
    for row in ordered[1:-1]:
        kind, request = row["kind"], row.get("request")
        if kind in {"start", "end"}:
            raise ValueError("unexpected capture boundary")
        if kind not in {"user-block", "user-unblock"}:
            continue
        if not isinstance(request, str) or not _ID.fullmatch(request):
            raise ValueError("invalid capture request")
        if kind == "user-block":
            if request in used:
                raise ValueError("conflicting user block")
            used.add(request)
            opened[request] = row
        else:
            if request not in opened:
                raise ValueError("unblock has no recorded user block")
            paired.append((opened.pop(request), row))
    if opened:
        raise ValueError("unresolved user block")
    return paired
