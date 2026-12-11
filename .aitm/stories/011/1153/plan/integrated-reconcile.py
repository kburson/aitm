"""Independently reconcile the recorded delivery, the Core journal and Grok output."""
import hashlib
import json
from pathlib import Path
import subprocess

from aitm_usage.effort.delivery_capture import CaptureFault, verify_bundle

root = Path(__file__).resolve().parent
def evidence_path(name):
    path = root / name
    if not path.exists():
        destination = "integrated-producer-checkpoint.json" if name == "checkpoint.json" else "integrated-" + name
        path = root / destination
    return path
def read(name):
    return json.loads(evidence_path(name).read_bytes())
def hash_bytes(data):
    return hashlib.sha256(data).hexdigest()
def core_ref(event):
    return "core:" + hash_bytes(json.dumps([event["event"], event["operation"]]).encode())

bundle = evidence_path("bundle.json").read_bytes()
checkpoint = read("checkpoint.json")
rows = verify_bundle(bundle, checkpoint)
by_id = {row["id"]: row for row in rows}
core = read("core-evidence.json")
intent = read("review-intent.json")
observed = read("review-receipt.json")
def verify_review_binding(expected, actual):
    if expected != actual:
        raise ValueError("review belongs to another story, cycle, assignment or candidate")
verify_review_binding(intent["binding"], observed["binding"])
try:
    verify_review_binding(intent["binding"], dict(observed["binding"], source_head="0"*40))
except ValueError:
    pass
else:
    raise AssertionError("stale candidate was accepted")
try:
    verify_review_binding(intent["binding"], dict(observed["binding"], cycle="other"))
except ValueError:
    pass
else:
    raise AssertionError("other cycle was accepted")
for key, witness in (("active", "pickup"), ("done", "done")):
    assert by_id[key]["facts"]["source"] == core_ref(core[witness])
    assert by_id[key]["scope"] == checkpoint["scope"]
assert by_id["review-start"] == intent["event"]
assert by_id["review-end"] == observed["event"]
assert by_id["review-start"]["facts"]["source"] == "grok:" + hash_bytes(
    json.dumps(intent["binding"], sort_keys=True).encode()
)
assert observed["binding"]["source_head"] == core["done"]["fixture_merge_source_parent"]
assert observed["binding"]["candidate_sha256"] in observed["verdict"]
assert observed["binding"]["source_head"] in observed["verdict"]
assert str(checkpoint["scope"]["cycle"]) == intent["binding"]["cycle"]
assert (checkpoint["scope"]["story"], by_id["review-start"]["assignment"]) == (
    intent["binding"]["story"], intent["binding"]["assignment"])
order = ["active", "open-request", "review-start", "handoff", "review-end", "reply-request", "done"]
assert [by_id[key]["sequence"] for key in order] == sorted(by_id[key]["sequence"] for key in order)
for event in ("handoff", "reply-request", "done"):
    assert by_id[event]["scope"] == checkpoint["scope"]
latest = by_id["reply-request"]["assignment"]
assert latest == by_id["handoff"]["facts"]["successor"] == by_id["done"]["assignment"]
assert by_id["open-request"]["facts"]["request"] == by_id["reply-request"]["facts"]["request"]
assert by_id["open-request"]["facts"]["source"] == by_id["reply-request"]["facts"]["source"]
wrong = json.loads(bundle)
wrong["events"].pop()
try:
    verify_bundle(json.dumps(wrong, sort_keys=True, separators=(",", ":")).encode(), checkpoint)
except CaptureFault:
    pass
else:
    raise AssertionError("missing Done was accepted")
private = root / "private-review.json"
checked_sources = private.is_file()
response_identity = None
if checked_sources:
    assert hash_bytes(private.read_bytes()) == observed["response_sha256"]
    hosted = read("private-review.json")
    assert hosted["stopReason"] == "end_turn" and hosted["num_turns"] == 1
    assert sorted(hosted["modelUsage"]) == observed["models"]
    assert hosted["text"].strip() == observed["verdict"]
    response_identity = {
        "request_id_sha256": hash_bytes(hosted["requestId"].encode()),
        "session_id_sha256": hash_bytes(hosted["sessionId"].encode()),
        "model_usage": {model: {key: usage[key] for key in (
            "modelCalls", "inputTokens", "cacheCreationInputTokens", "cacheReadInputTokens", "outputTokens")}
            for model, usage in hosted["modelUsage"].items()},
    }
    native_log = [json.loads(line) for line in (root/"native.jsonl").read_bytes().splitlines()]
    native_request, = [row for row in native_log if row["direction"] == "native"
                       and row.get("method") == "item/tool/requestUserInput"]
    resolved, = [row for row in native_log if row["direction"] == "native"
                 and row.get("method") == "serverRequest/resolved"
                 and row.get("request") == native_request["id"]]
    assert resolved["monotonic_ns"] >= native_request["monotonic_ns"]
    native_data = [native_request[key] for key in ("thread", "turn", "id", "item_id")]
    assert "codex:" + hash_bytes(json.dumps(native_data).encode()) == by_id["open-request"]["facts"]["source"]
    planning = root/"pytest/test_installed_configured_host0/planning.git"
    journal = subprocess.check_output(["git", "-C", str(planning), "show",
        f'{core["done"]["planning"]}:.aitm/stories/000/{checkpoint["scope"]["story"]}/events.jsonl'])
    assert hash_bytes(journal) == core["done"]["journal_sha256"]
    stream = hashlib.sha256()
    commits = {}
    for index, raw in enumerate(journal.splitlines(keepends=True),1):
        event = json.loads(raw)
        assert event["prior_log_digest"] == stream.hexdigest() and event["sequence"] == index
        stream.update(raw)
        commits[event["id"]] = event
    for name, phase in (("pickup","dev"),("done","done")):
        record = core[name]
        event = commits[record["event"]]
        assert event["operation_id"] == record["operation"] and event["data"]["to"]["state_id"] == phase
        assert event["ts"] == record["core_utc"]

result = {
    "result": "controlled same-cycle sources reconciled",
    "scope": checkpoint["scope"], "events": len(rows), "reviewer": observed["models"],
    "provider_observed_elapsed_ms": by_id["review-end"]["utc_ms"] - by_id["review-start"]["utc_ms"],
    "user_request_observed_elapsed_ms": (by_id["reply-request:observed"]["utc_ms"]
                                          - by_id["open-request"]["utc_ms"]),
    "review_event_inside_user_request": True,
    "missing_done_rejected": True,
    "stale_candidate_rejected": True,
    "other_cycle_rejected": True,
    "private_source_readback_performed": checked_sources,
    "provider_response_identity": response_identity,
    "production_actual_qualified": False,
    "production_holds": core["limitations"],
}
(root / "reconciliation.json").write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
print(json.dumps(result, indent=2))
