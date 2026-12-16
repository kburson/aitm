"""Closed ASCII and safe integer subset of the Core v2 exchange grammar.

The installation's independent Authority must pin the complete validated plan,
including membership, strategy, observer provenance and allowed pseudonyms.
It authenticates each exact fact against the source, never against this cache.
"""

import json
import re
from hashlib import sha256
from typing import Protocol


class Authority(Protocol):
    def authorize(self, record: bytes) -> bool: ...
    def checkpoint(self, plan: bytes, producer: str) -> bytes | None: ...


class Observer(Protocol):
    def observe(self, plan: bytes, occurrence: str) -> bytes | None: ...
    def terminal(self, plan: bytes, producer: str) -> bytes | None: ...


def digest(raw: bytes) -> str:
    return sha256(raw).hexdigest()


def require(condition):
    if not condition:
        raise ValueError("invalid metrics observation")


def ref(value):
    return (
        isinstance(value, str)
        and re.fullmatch("[a-zA-Z0-9][a-zA-Z0-9_-]{0,95}", value) is not None
    )


def natural(value):
    return type(value) is int and 0 <= value < 2**53


def _fields(row, required, optional=""):
    required = set(required.split())
    require(
        isinstance(row, dict)
        and required <= row.keys() <= required.union(optional.split())
    )
    for key, value in row.items():
        if key in {
            "previous",
            "plan",
            "source",
            "payload",
            "head",
            "tree",
            "revision",
            "acknowledgment",
            "predecessor",
        }:
            if key == "previous" and value is None:
                continue
            require(isinstance(value, str) and re.fullmatch("[a-f0-9]{64}", value))
        elif key in {"sequence", "at_ms", "cutoff_ms", "effective_ms", "root", "story"}:
            require(natural(value) and (value or key not in {"story", "root"}))
        elif key in {"producers", "routes", "causes", "gates", "predecessors"}:
            require(
                isinstance(value, list)
                and value
                and all(map(ref, value))
                and len(set(value)) == len(value)
            )
        elif key == "exclusive":
            require(value is False)
        elif key == "scope":
            _fields(value, "project root story tree", "parents")
        elif key == "parents":
            require(
                isinstance(value, list)
                and value
                and all(
                    isinstance(edge, list)
                    and len(edge) == 2
                    and all(natural(n) and n for n in edge)
                    for edge in value
                )
            )
        elif key == "assignments":
            require(isinstance(value, list))
            for assignment in value:
                _fields(
                    assignment,
                    "assignment story actor role attempt",
                    "workspace parent phase predecessors parallel_group exclusive",
                )
        else:
            require(ref(value))


_FIELDS = {
    "Fact": (
        "scope plan cycle attempt producer sequence previous event occurrence source payload kind at_ms clock precision",
        "actor assignment route operation causes",
    ),
    "Checkpoint": ("scope plan cycle producer sequence head cutoff_ms",),
    "PlanRevision": (
        "scope cycle revision effective_ms acknowledgment clock producers routes assignments integration_owner",
        "predecessor gates",
    ),
}
ACK = {"channel_ack", "handoff_ack"}
KINDS = (
    ACK
    | set(
        "pickup reopen approval_request approval_response approval_grant issue_close merge notification verification release assignment".split()
    )
    | {
        f"{label}_{edge}"
        for label in "backlog ready owner_block ci tool review validation engagement occupancy idle board post_merge".split()
        for edge in ("start", "end")
    }
)


def decode(raw: bytes, kind: str) -> dict:
    try:
        require(type(raw) is bytes)
        record = json.loads(raw)["record"]
        _fields(record, *_FIELDS[kind])
        if kind == "PlanRevision":
            _membership(record)
        envelope = {"kind": kind, "version": "aitm.metrics/v2", "record": record}
        require(
            json.dumps(envelope, sort_keys=True, separators=(",", ":")).encode() == raw
        )
        return record
    except (KeyError, TypeError, ValueError, RecursionError):
        raise ValueError("invalid metrics record") from None


def selected_stories(scope):
    """Host observations follow the selected subtree, independent of worker assignments."""
    children = {}
    for child, parent in scope.get("parents", []):
        children.setdefault(parent, []).append(child)
    pending = [scope["story"]]
    selected = set()
    while pending:
        node = pending.pop()
        selected.add(node)
        pending.extend(children.get(node, []))
    return selected


def matches(row, plan):
    return (
        row["scope"] == (plan["scope"] | {"story": row["scope"]["story"]})
        and row["scope"]["story"] in selected_stories(plan["scope"])
        and row["cycle"] == plan["cycle"]
        and row["plan"] == plan["revision"]
        and row["producer"] in plan["producers"]
    )


def validate(row, plan):
    require(matches(row, plan) and row["kind"] in KINDS)
    require(row["clock"] == plan["clock"] and row["precision"] in {"ms", "us", "ns"})
    require(row["at_ms"] >= plan["effective_ms"])
    require("route" not in row or row["route"] in plan["routes"])
    # Host and owner boundaries authenticate through producer authority.
    # Any claim about a worker must bind both identifiers to one assignment.
    activity = row["kind"].removesuffix("_start").removesuffix("_end")
    if (
        activity in {"engagement", "idle", "occupancy", "assignment", "release"}
        or "actor" in row
        or "assignment" in row
    ):
        require(
            any(
                a["story"] == row["scope"]["story"]
                and all(a[k] == row.get(k) for k in ("assignment", "actor", "attempt"))
                for a in plan["assignments"]
            )
        )
    if row["kind"] in ACK:
        require(
            (row["kind"] == "channel_ack")
            == (row["scope"]["story"] == row["scope"]["root"])
        )
    if row["kind"] in ACK | {"notification"}:
        require("operation" in row and "route" in row)


def _membership(plan):
    scope = plan["scope"]
    edges = scope.get("parents", [])
    parents = dict(edges)
    require(len(edges) == len(parents) and scope["root"] not in parents)
    reached = {scope["root"]}
    for node in (scope["story"], *parents):
        path = set()
        while node not in reached:
            require(node not in path and node in parents)
            path.add(node)
            node = parents[node]
        reached.update(path)
    assignments = plan["assignments"]
    require(all(a["story"] in reached for a in assignments))
    require(len({a["assignment"] for a in assignments}) == len(assignments))
