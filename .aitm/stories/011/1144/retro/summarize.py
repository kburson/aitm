"""Verify fixture observations and export a path/UUID-free boundary proof."""
import json
from pathlib import Path
import sys

root = Path(__file__).resolve().parent

def read(name):
    return [json.loads(line) for line in (root / name).read_text().splitlines() if line.strip()]

rows = read("native.jsonl")
checks = [r for r in rows if r.get("direction") == "model_request_summary"]
native = [r for r in rows if r.get("direction") == "native"]
manual = [r for r in rows if r.get("direction") == "manual_fixture"]
protocol, ci = [[r for r in rows if r.get("direction") == kind]
                for kind in ("explicit_protocol", "fixture_ci")]
native_version = next(r["user_agent"] for r in rows if r.get("direction") == "native_start")
thread_aliases = {}
turn_aliases = {}
def alias(table, value, prefix):
    return table.setdefault(value, f"{prefix}-{len(table) + 1}")

def marker(turn):
    return next(r for r in native if r.get("method") == "turn/completed" and r.get("turn") == turn)

expected_order = [r["params"]["input"][0]["text"].split()[0] for r in rows
                  if r.get("direction") == "client" and r.get("method") == "turn/start"]
starts = [r for r in native if r.get("method") == "turn/started"]
assert len(starts) == len(expected_order)
turns = []
for label, start in zip(expected_order, starts, strict=True):
    turn = start["turn"]
    end = marker(turn)
    between = [r for r in native if r.get("turn") == turn]
    turns.append({
        "probe": label, "thread": alias(thread_aliases, start["thread"], "thread"),
        "turn": alias(turn_aliases, turn, "turn"), "turn_status": end["turn_status"],
        "completed_items": [{"type": r["item"], **({"status": r["status"]} if "status" in r else {})}
                            for r in between if r.get("method") == "item/completed" and "item" in r],
    })
requests = []
for request in native:
    if request.get("method") not in ("item/tool/requestUserInput",
                                     "item/commandExecution/requestApproval"):
        continue
    identity = request["id"]
    matched = next(r for r in native if r.get("method") == "serverRequest/resolved"
                   and r.get("request") == identity)
    status = "waitingOnUserInput" if request["method"] == "item/tool/requestUserInput" else "waitingOnApproval"
    assert any(status in r.get("status", {}).get("activeFlags", []) for r in native
               if r.get("method") == "thread/status/changed" and r.get("thread") == request["thread"]
               and r["monotonic_ns"] <= request["monotonic_ns"])
    if identity == 2:
        contributing = next(t for t in turns if t["probe"] == "PROBE_CONCURRENT")
        contributor_id = next(k for k, v in turn_aliases.items() if v == contributing["turn"])
        active_tool = next(r for r in native if r.get("turn") == contributor_id
                           and r.get("method") == "item/completed" and r.get("item") == "commandExecution")
        assert request["monotonic_ns"] < ci[0]["monotonic_ns"] < active_tool["monotonic_ns"]
        assert active_tool["monotonic_ns"] < ci[1]["monotonic_ns"] < matched["monotonic_ns"]
    requests.append({"id": identity, "method": request["method"], "active_flag": status,
                     "thread": thread_aliases[request["thread"]], "turn": turn_aliases[request["turn"]],
                     "item_id": request["item_id"], "question_ids": request.get("question_ids", []),
                     "matching_resolved": True,
                     "turn_status": marker(request["turn"])["turn_status"]})
assert [r["id"] for r in requests] == [0, 1, 2, 3]
assert [r["turn_status"] for r in requests] == ["completed", "interrupted", "completed", "interrupted"]
assert [r["reminder_seen"] for r in checks if r["trigger"] == "PROBE_MANUAL_DONE"
        and not r["has_tool_result"]] == [True, False]
assert [r["captured"] for r in manual] == [["pickup", "done"], ["pickup"]]

core = read(sys.argv[1] if len(sys.argv) > 1 else "core-trunk.jsonl")
commands, checkpoints, completions = [], [], []
prev = []
for r in core:
    if r["kind"] == "command":
        args = r["args"]
        length = 2 if args[0] in ("managed", "test", "evidence", "pr") else 1
        item = {"command": args[:length], "exit": r.get("rc"), "local": r.get("local")}
        commands.append(item)
    elif r["kind"] == "checkpoint":
        events = r["rows"]
        assert events[:len(prev)] == prev
        checkpoints.append({"phase": r["phase"], "new_events": [e["event"] for e in events[len(prev):]]})
        prev = events
    elif r["kind"] == "pytest":
        completions.append({"stage": r["stage"], "outcome": r["result"]})

proof = {
    "context": {"trunk": "e7fd060643959d3f86a1784ee579731e20e9ddfd",
                "prototype_source_only": "afe8814501269dde991a65eee8fc32cbcaf6ebaf",
                "codex_cli": native_version.split()[0].split("/")[1],
                "native_transport": "real app-server with scripted localhost Responses endpoint",
                "arm": "disposable fixture"},
    "native_turns": turns, "native_requests": requests,
    "continuing_work_order": ["structured request open", "CI run pending",
                              "separate native command completed", "CI success", "native resolution"],
    "ci_adapter_simulated": [{k: v for k, v in r.items() if k not in {"direction", "monotonic_ns"}} for r in ci],
    "explicit_protocol": [{k: v for k, v in r.items() if k not in {"direction", "monotonic_ns"}} for r in protocol],
    "manual_controls": [{k: v for k, v in r.items() if k not in {"direction", "monotonic_ns"}} for r in manual],
    "core_installed": {"commands": commands, "journal_checkpoints": checkpoints, "pytest": completions},
}
(root / "boundary-proof.json").write_text(json.dumps(proof, indent=2) + "\n")
