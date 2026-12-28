"""Run from a clone containing the immutable planning objects with the #72 wheel."""

import collections
import hashlib
import json
import subprocess
from datetime import datetime, timedelta

from aitm_core.activity import ActivityObservation, ingest_activity
from aitm_core.epic_cost import read_usage_report
from aitm_core.epic_metrics import Subject, _events, _registered_timing
from aitm_core.ext.api import ProducerRef
from aitm_core.rules.timing import _covered


def git(*args):
    return subprocess.check_output(["git", *args])


def blob(pin, path):
    return git("show", pin + ":" + path)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


pin = "bd17cac3706ea591b1d99af82da2308d736f0381"
base = "c794b1b0be8b7bb67ba7bb1d530fe8a80296f95b"
folder = ".aitm/stories/002/227/attachments/"
q = json.loads(blob(base, folder + "qualification.json"))
epic = q["historical"]["epic"]
cutoff = datetime.fromisoformat(epic["as_of_utc"])
ms = timedelta(milliseconds=1)
counts = collections.Counter()
for number, record in q["timing_receipts"].items():
    root = f".aitm/stories/001/{number}/"
    subject = Subject(int(number), blob(epic["planning"], root + "events.jsonl"), None)
    events = _events(subject)
    registered = {
        root + e["data"]["path"]: e["data"]["sha256"]
        for e in events
        if e["type"] == "core.evidence.recorded"
        and e["data"].get("kind") == "story-timing-receipt"
    }
    assert registered == record["receipt_sha256_by_path"]
    evidence = {p: blob(epic["planning"], p) for p in registered}
    assert {p: sha(raw) for p, raw in evidence.items()} == registered
    for raw in evidence.values():
        counts.update(o["coverage"] for o in json.loads(raw)["observations"])
    effort, _, paths = _registered_timing(subject, events, evidence, cutoff, None)
    print(
        number,
        len(evidence),
        "legacy direct ms",
        record["direct_ms"],
        "Core receipt ms",
        effort // ms if effort is not None else None,
    )
print("coverage", dict(counts))
producer = ProducerRef(
    id="fixture.timing",
    version=1,
    measurement_contract="engaged-interval/v1",
    coverage_class="measured-engagement",
)
fixtures = json.loads(blob(base, folder + "shared-fixtures.json"))
start = datetime.fromisoformat(fixtures["base_utc"])


def at(m):
    return start + timedelta(minutes=m)


for name, case in fixtures["cases"].items():
    exp = case["expected"]
    work = collections.defaultdict(list)
    wait = []
    bounds = {}
    for r in case["intervals"]:
        if r["story"] != exp.get("subject", r["story"]) or r.get("admission") == "held":
            continue
        k = r["kind"]
        if k.startswith("workflow-") and r["story"] == 181:
            bounds[k] = at(
                r["start_minute"] if k == "workflow-start" else r["end_minute"]
            )
            continue
        a, b = at(r["start_minute"]), at(r["end_minute"])
        if k == "owner-wait":
            wait.append((a, b))
        if k == "agent-turn":
            o = ActivityObservation(
                r["key"],
                r["actor"],
                "agent",
                r["turn"],
                r["attempt"],
                1,
                str(r["story"]),
                a,
                b,
                b,
                (r["key"],),
            )
            batch = ingest_activity(producer, [o, o])
            assert len(batch.records) == 1 and batch.records[0].qualified
            work[o.actor].append((a, b))
    actual = (
        sum((_covered(v) for v in work.values()), timedelta()) // ms if work else None
    )
    assert exp["actual_ms"] == actual
    if "owner_wait_ms" in exp:
        assert _covered(wait) // ms == exp["owner_wait_ms"]
    if bounds:
        assert (bounds["workflow-delivered"] - bounds["workflow-start"]) // ms == exp[
            "all_phase_elapsed_ms"
        ]
        assert _covered(sum(work.values(), [])) // ms == exp["working_wall_ms"]
    print(name, actual)
end = datetime.fromisoformat("2026-12-14T03:05:33Z")
for n in [461, 508]:
    root = f".aitm/stories/{n // 100:03}/{n}/"
    if n == 461:
        (path,) = (
            git(
                "ls-tree",
                "-r",
                "--name-only",
                pin,
                root + "attachments/effort/reports/",
            )
            .decode()
            .splitlines()
        )
        raw = blob(pin, path)
        print(path, sha(raw))
        report = read_usage_report(n, path, raw, end)
        assert report and report.engagement_us is None
        print(n, sha(raw), "engagement Unknown")
    else:
        s = Subject(n, blob(pin, root + "events.jsonl"), None)
        path = root + "attachments/timing/native-model-recovery-20261209-508.json"
        raw = blob(pin, path)
        duration, _, paths = _registered_timing(s, _events(s), {path: raw}, end, None)
        print(n, sha(raw), len(paths), duration)
