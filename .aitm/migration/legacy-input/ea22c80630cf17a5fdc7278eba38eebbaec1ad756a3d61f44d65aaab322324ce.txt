"""Probe the legacy dashboard intake on a disposable repository.

Run with the trunk e7fd06064 root on PYTHONPATH. The payloads are synthetic.
"""
from datetime import UTC, datetime
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile

from tools.story_dashboard.attribution import resolve_timing
from tools.story_dashboard.evidence import read_tree
from tools.story_dashboard.timing import project_timing


def encoded(doc):
    return (json.dumps(doc, sort_keys=True, separators=(",", ":")) + "\n").encode()


def inspect(repo, mode):
    root = repo / ".aitm/stories/001/186"
    path = "attachments/timing/probe-186.json"
    legacy = {"issue": 186, "actual_agent_hours": 0.25, "coverage": "Partial"}
    stamp = "2026-12-10T00:20:00Z"
    receipt = {
        "schema": "aitm.story-timing-receipt/v1", "project": "aitm", "subject": 186,
        "batch": "probe", "recorded_at_utc": stamp,
        "source": {"ref": "synthetic-registration-control"},
        "observations": [
            {
                "observation_id": "synthetic-activity", "actor": "agent",
                "phase": "implement", "role": "implementer", "turn": "turn-1",
                "kind": "agent-turn", "coverage": "complete",
                "basis": "synthetic-known-activity",
                "start_utc": "2026-12-10T00:00:00Z", "end_utc": "2026-12-10T00:15:00Z",
            },
        ],
    }
    payload = encoded(receipt if mode == "registered_receipt" else legacy)
    (root / path).write_bytes(payload)
    event = {"v": 0, "story": 186, "ts": stamp, "type": "core.evidence.recorded",
             "actor": {"kind": "agent", "harness": "codex"},
             "provenance": {"route": "manual-bootstrap", "runtime_transition": False},
             "data": {"kind": "story-timing-receipt", "path": path,
                      "sha256": hashlib.sha256(payload).hexdigest(), "scope": {"story": 186, "project": "aitm"}}}
    done = {"v": 0, "story": 186, "ts": "2026-12-10T00:21:00Z",
            "type": "core.state.entered", "data": {"state": "done"}}
    rows = [done] if mode == "attachment_only" else [event, done]
    (root / "events.jsonl").write_bytes(b"".join(map(encoded, rows)))
    subprocess.run(["git", "-C", str(repo), "add", ".aitm"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", mode], check=True)
    pin = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    tree = read_tree(repo, pin, datetime.now(UTC))
    timing = project_timing(tree, resolve_timing(tree))[186].actual
    return {"receipt_count": len(tree.receipts), "engagement_ms": timing.milliseconds,
            "coverage": timing.coverage, "gaps": sorted({gap.code for gap in tree.gaps})}


with tempfile.TemporaryDirectory(prefix="aitm-1143-registration-") as tmp:
    repo = Path(tmp)
    for command in (["init", "-q"], ["config", "user.name", "AITM fixture"], ["config", "user.email", "fixture@example.invalid"], ["config", "commit.gpgsign", "false"]):
        subprocess.run(["git", "-C", tmp, *command], check=True)
    path = repo / ".aitm/stories/001/186"
    (path / "attachments/timing").mkdir(parents=True)
    (path / "story.md").write_text('---\nschema: "aitm.story/v0"\nid: 186\ntitle: "Registration control"\nstate: "done"\nparent: null\nchildren: []\n---\n')
    result = {mode: inspect(repo, mode) for mode in ("attachment_only", "registered_legacy_shape", "registered_receipt")}
    assert result["attachment_only"]["engagement_ms"] is None
    assert result["registered_legacy_shape"]["engagement_ms"] is None
    assert "invalid-receipt" in result["registered_legacy_shape"]["gaps"]
    assert result["registered_receipt"]["engagement_ms"] == 900000
    print(json.dumps(result, indent=2, sort_keys=True))
