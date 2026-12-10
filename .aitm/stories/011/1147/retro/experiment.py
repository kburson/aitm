#!/usr/bin/env python3
"""Synthetic identity contract experiment for AITM #1147. Python 3.10+."""
from dataclasses import dataclass, replace
import json


@dataclass(frozen=True)
class Scope:
    story: str
    delivery: str
    assignment: str
    role: str
    actor: str


@dataclass(frozen=True)
class Record:
    label: str
    key: tuple
    lookup: tuple
    span: tuple[int, int] | None
    actor: str
    claimed_story: str | None = None
    candidate: str | None = None


ALICE = Scope("A", "A.1", "a1", "delivery", "alice")
BOB = Scope("A", "A.1", "a2", "delivery", "bob")
BOB_AGAIN = Scope("A", "A.2", "a3", "delivery", "bob")
CASEY = Scope("B", "B.1", "b1", "delivery", "casey")
COORD = Scope("E", "E.1", "e1", "orchestration", "coord")
REVIEWER = Scope("A", "A.1", "r1", "review", "reviewer")
CI = Scope("A", "A.1", "ci-request", "ci", "actions")
CUT = Scope("A", "A.1", "handoff-a1-a2", "handoff", "alice")
START = Scope("A", "A.1", "a1", "user-block", "alice")
END = Scope("A", "A.1", "a2", "user-unblock", "bob")

# Each source binds its own keys in a separate retained enrollment, launch, or request record.
# Repeated local strings below are intentional. The whole identity determines equality.
CORE = lambda ref: ("core", "planning-installation", ref)
HARNESS = lambda session, turn: ("harness", "provider/account", session, turn)
GITHUB = lambda attempt: ("github", 11, 702, attempt, 981)
REVIEW = lambda invocation: ("review", "review-service", "request-r", invocation)
REQUEST = lambda boundary: ("request", "installation", "A", "A.1", "request-r", boundary)
BOUND = {
    CORE("handoff"): (CUT,),
    HARNESS("alice-session", "turn-1"): (ALICE,),
    HARNESS("bob-session", "turn-1"): (BOB,),
    HARNESS("bob-session", "turn-2"): (BOB_AGAIN,),
    HARNESS("casey-session", "turn-1"): (CASEY,),
    HARNESS("coord-session", "turn-1"): (COORD,),
    HARNESS("other-session", "ambiguous"): (BOB, CASEY),
    GITHUB(1): (CI,), GITHUB(2): (CI,),
    REVIEW("invocation-1"): (REVIEWER,), REVIEW("invocation-2"): (REVIEWER,),
    REQUEST("start"): (START,), REQUEST("end"): (END,),
}
EXACT_CANDIDATE = {
    GITHUB(1): "candidate-a", GITHUB(2): "candidate-a",
    REVIEW("invocation-1"): "candidate-a", REVIEW("invocation-2"): "candidate-a",
}
# Request custody transfers at minute 30 with the same outstanding request.
# CI/review have their own assignments under A.1 and can cross that boundary.
ASSIGNMENTS = {ALICE: (0, 30), BOB: (30, 60), BOB_AGAIN: (100, 120), CASEY: (5, 75)}
HANDOFF = {"from": ALICE, "to": BOB, "at": 30, "requests": ("request-r",),
           "predecessor_checkpoint": "ack-a1", "successor_checkpoint": "ack-a2"}


def event(label, key, span, actor, story=None, *, candidate=None):
    return Record(label, key, key, span, actor, story, candidate)


def request_boundary(label, kind, producer, span, actor):
    return Record(label, producer, REQUEST(kind), span, actor, "A")


TURNS = [
    event("alice-work", HARNESS("alice-session", "turn-1"), (0, 19), "alice", "A"),
    event("bob-work", HARNESS("bob-session", "turn-1"), (48, 60), "bob", "A"),
    event("bob-reopened", HARNESS("bob-session", "turn-2"), (100, 120), "bob", "A"),
    event("casey-parallel", HARNESS("casey-session", "turn-1"), (5, 75), "casey", "B"),
    event("direct-orchestration", HARNESS("coord-session", "turn-1"), (0, 10), "coord", "E"),
    event("handoff", CORE("handoff"), (30, 30), "alice", "A"),
    request_boundary("user-block", "start", HARNESS("alice-session", "block-1"), (20, 20), "alice"),
    request_boundary("user-unblock", "end", HARNESS("bob-session", "unblock-1"), (48, 48), "bob"),
    event("ci-action", GITHUB(1), (25, 35), "actions", "A", candidate="candidate-a"),
    event("review-activity", REVIEW("invocation-1"), (32, 43), "reviewer", "A", candidate="candidate-a"),
    event("wrong-ci-head", GITHUB(2), (25, 35), "actions", "A", candidate="candidate-b"),
    event("wrong-reviewer", REVIEW("invocation-2"), (32, 43), "bob", "A", candidate="candidate-a"),
    event("unbound", HARNESS("other-session", "unknown"), (25, 35), "unbound"),
    event("ambiguous", HARNESS("other-session", "ambiguous"), (25, 35), "bob"),
]
REPLAY = replace(TURNS[9], label="replayed-review")
PARENT_CLAIM = replace(TURNS[9], label="parent-copy-of-review", claimed_story="E")


def reconcile(records):
    accepted, held = {}, {}
    for row in records:
        owners = BOUND.get(row.lookup, ())
        if len(owners) != 1:
            held[row.label] = "ambiguous-binding" if owners else "unbound"
            continue
        owner = owners[0]
        if row.claimed_story is not None and row.claimed_story != owner.story:
            held[row.label] = "conflicting-story-claim"
            continue
        if row.actor != owner.actor:
            held[row.label] = "conflicting-actor"
            continue
        if row.lookup in EXACT_CANDIDATE and row.candidate != EXACT_CANDIDATE[row.lookup]:
            held[row.label] = "conflicting-candidate"
            continue
        accepted.setdefault(row.key, []).append((row, owner))
    kept, repeats = {}, []
    for group in accepted.values():
        claim = group[0]
        if len({(replace(row, label=""), owner) for row, owner in group}) > 1:
            for row, _ in group:
                held[row.label] = "conflicting-source-payload"
        else:
            canonical = sorted(group, key=lambda item: item[0].label.startswith("replayed-"))
            row, owner = canonical[0]
            kept[row.label] = owner
            repeats.extend(row.label for row, _ in canonical[1:])
    return kept, held, sorted(repeats)


# Separate authoritative lifecycle facts, linked by story plus operation identity.
CLOSES = {("A", "A-close-1"): ("A.1", 60), ("B", "B-close-1"): ("B.1", 75),
          ("A", "A-close-2"): ("A.2", 120)}
EPIC_SNAPSHOTS = {
    "E-close-1": {"at": 80, "roster": ("A", "B"), "pins": {"A": "A-close-1", "B": "B-close-1"}},
    "E-close-2": {"at": 135, "roster": ("A", "B"), "pins": {"A": "A-close-2", "B": "B-close-1"}},
}


def read_snapshot(snapshot):
    rows, gaps = {}, {}
    for story in snapshot["roster"]:
        pin = snapshot["pins"].get(story)
        close = CLOSES.get((story, pin))
        if pin is None:
            gaps[story] = "missing-close-pin"
        elif close is None or close[1] > snapshot["at"]:
            gaps[story] = "missing-or-ineligible-pinned-close"
        else:
            rows[story] = pin
    return rows, gaps


def timeline(records):
    """Independent fixture check by one-minute enumeration after identity reconciliation."""
    events = {row.label: row.span for row in records}
    pause = set(range(events["user-block"][0], events["user-unblock"][0]))
    concurrent_a = set(range(*events["ci-action"])) | set(range(*events["review-activity"]))
    only_user = pause - concurrent_a
    a_first = CLOSES["A", "A-close-1"][1] - len(only_user)
    reopen_extra = len(range(*events["bob-reopened"]))
    b = len(range(*events["casey-parallel"]))
    direct = len(range(*events["direct-orchestration"]))
    return {"user_only_minutes": len(only_user), "A-close-1": a_first,
            "A-close-2": a_first + reopen_extra, "B-close-1": b,
            "epic_direct_minutes": direct, "E-close-1_rollup": a_first + b + direct,
            "E-close-1_calendar": 80, "E-close-2_rollup": a_first + reopen_extra + b + direct}


def main():
    records = TURNS + [REPLAY, PARENT_CLAIM]
    kept, held, repeats = reconcile(records)
    assert kept["alice-work"] == ALICE and kept["bob-work"] == BOB
    assert kept["bob-reopened"] == BOB_AGAIN and kept["casey-parallel"] == CASEY
    assert kept["direct-orchestration"] == COORD and kept["review-activity"] == REVIEWER
    assert kept["ci-action"] == CI and kept["handoff"] == CUT
    assert kept["user-block"] == START and kept["user-unblock"] == END
    assert ASSIGNMENTS[ALICE][1] == HANDOFF["at"] == ASSIGNMENTS[BOB][0]
    assert HANDOFF["from"] == ALICE and HANDOFF["to"] == BOB
    assert REQUEST("start")[:-1] == REQUEST("end")[:-1]
    assert REQUEST("start")[4] in HANDOFF["requests"]
    assert HANDOFF["predecessor_checkpoint"] != HANDOFF["successor_checkpoint"]
    assert len({ALICE.actor, BOB.actor, REVIEWER.actor}) == 3
    assert repeats == ["replayed-review"]
    assert held == {
        "wrong-ci-head": "conflicting-candidate", "wrong-reviewer": "conflicting-actor",
        "unbound": "unbound", "ambiguous": "ambiguous-binding",
        "parent-copy-of-review": "conflicting-story-claim",
    }
    assert reconcile([replace(row, span=None) for row in reversed(records)]) == (kept, held, repeats)

    altered = replace(TURNS[9], label="review-altered", span=(31, 43))
    bad_kept, bad_held, _ = reconcile(TURNS + [altered])
    assert "review-activity" not in bad_kept
    assert {bad_held[label] for label in ("review-activity", "review-altered")} == {"conflicting-source-payload"}

    original, gaps = read_snapshot(EPIC_SNAPSHOTS["E-close-1"])
    newer, newer_gaps = read_snapshot(EPIC_SNAPSHOTS["E-close-2"])
    assert (original, gaps) == ({"A": "A-close-1", "B": "B-close-1"}, {})
    assert (newer, newer_gaps) == ({"A": "A-close-2", "B": "B-close-1"}, {})
    partial, gap = read_snapshot({"at": 80, "roster": ("A", "B"), "pins": {"A": "A-close-1"}})
    assert (partial, gap) == ({"A": "A-close-1"}, {"B": "missing-close-pin"})
    future, wrong = read_snapshot({"at": 80, "roster": ("A", "B"),
                                   "pins": {"A": "A-close-2", "B": "A-close-1"}})
    assert not future and wrong == dict.fromkeys(("A", "B"), "missing-or-ineligible-pinned-close")

    minutes = timeline(row for row in records if row.label in kept)
    assert minutes == {"user_only_minutes": 10, "A-close-1": 50, "A-close-2": 70,
                       "B-close-1": 70, "epic_direct_minutes": 10, "E-close-1_rollup": 130,
                       "E-close-1_calendar": 80, "E-close-2_rollup": 150}
    print(json.dumps({
        "qualification": "synthetic",
        "accepted": {label: [scope.story, scope.delivery, scope.assignment, scope.role, scope.actor]
                     for label, scope in kept.items()},
        "exact_replays": repeats, "held": held,
        "altered_same_source": bad_held["review-altered"],
        "timestamp_free_join_reordered": "pass",
        "snapshots": {"original": original, "reclosed": newer, "missing_pin": gap,
                      "wrong_or_future_pin": wrong},
        "fixture_minutes": minutes,
    }, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
