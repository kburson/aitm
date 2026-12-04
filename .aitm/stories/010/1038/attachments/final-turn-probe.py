"""Isolated final-turn timing experiment using the shipped CLI and synthetic fixtures."""

import hashlib
import json
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from threading import Timer
from uuid import UUID

from aitm_usage.effort.session import SessionStore
from test_effort_session_codex import SESSION, TURN, metadata, transcript_bytes, turn

PROJECT = UUID(int=8201)
SESSION_KEY = UUID(int=8202)


def run(args, *, expected=0, data=None):
    started = time.perf_counter()
    result = subprocess.run(args, input=data, capture_output=True, check=False)
    elapsed = round(1000 * (time.perf_counter() - started), 2)
    assert result.returncode == expected, (args, result.returncode, result.stderr)
    return result.stdout, elapsed


def trial(base, name, index):
    root = (base / f"{name}-{index}").resolve()
    root.mkdir(mode=0o700)
    db = root / "effort.db"
    repo = root / "checkout"
    remote = root / "remote.git"
    path = root / "owner.jsonl"
    cli = [
        sys.executable, "-m", "aitm_usage.effort.cli",
        "--database", str(db), "--project", str(PROJECT),
    ]
    hook = ["session-codex-hook", str(SESSION_KEY), SESSION, "fixture", str(root)]
    def effort(*args, **kw):
        return run([*cli, *map(str, args)], **kw)
    def callback(event, *, with_path=True, expected=0):
        payload = {"hook_event_name": event, "session_id": SESSION, "turn_id": TURN}
        if with_path:
            payload["transcript_path"] = str(path)
        return effort(*hook, expected=expected, data=json.dumps(payload).encode())
    def batch(story):
        return effort("session-export-batch", SESSION_KEY, story)[0]

    effort("session-select", SESSION_KEY, 1038, remote)
    callback("UserPromptSubmit")
    store = SessionStore(db, PROJECT)
    attempt = UUID(hex=store.reference("codex-owner", f"{SESSION}:{TURN}").value[-64:-32])
    assert store.expected(SESSION_KEY, attempt).enrollment.story == 1038
    path.write_bytes(transcript_bytes([metadata(), *turn(terminal=None)]))
    terminal = "turn_aborted" if name == "interrupt" else "task_complete"
    _, initial = callback(
        "Interrupt" if name == "interrupt" else "Stop",
        with_path=name != "missing-path",
        expected=3,
    )
    if name == "missing-path":
        # The current handler returns pending before retaining a replayable callback.
        effort(*hook, "--retry", attempt, expected=2)
        assert not json.loads(batch(1038))["receipts"]
        return {"stop_ms": initial}

    effort("session-select", SESSION_KEY, 468, remote)
    assert not json.loads(batch(1038))["receipts"]

    def flush():
        path.write_bytes(transcript_bytes([metadata(), *turn(terminal=terminal)]))

    if name == "bounded":
        # A sibling fixture writer can flush while the retry helper is out of process.
        timer = Timer(0.35, flush)
        timer.start()
        start = time.perf_counter()
        try:
            retries = 0
            while retries < 10 and time.perf_counter() - start < 2:
                retries += 1
                result = subprocess.run(
                    [*cli, *hook, "--retry", str(attempt)], capture_output=True, check=False
                )
                if result.returncode == 0:
                    break
                assert result.returncode == 3, result.stderr
                time.sleep(0.075)
            else:
                raise AssertionError("bounded recovery timed out")
        finally:
            timer.join()
        elapsed = round(1000 * (time.perf_counter() - start), 2)
    else:
        flush()
        retries = 1
        _, elapsed = effort(*hook, "--retry", attempt)

    frozen = batch(1038)
    receipts = json.loads(frozen)["receipts"]
    assert len(receipts) == 1 and receipts[0]["story"] == 1038
    assert not json.loads(batch(468))["receipts"]
    row = receipts[0]
    assert row["coverage"] == ("partial" if name == "interrupt" else "complete")
    effort(*hook, "--retry", attempt)
    assert batch(1038) == frozen
    metrics = {"stop_ms": initial, "recovery_ms": elapsed, "retry_invocations": retries}

    if name == "next-boundary" and index == 0:
        run(["git", "init", "--bare", str(remote)])
        run(["git", "init", "-b", "planning", str(repo)])
        def git(*args):
            return run(["git", "-C", str(repo), *args])[0].strip()
        story = repo / ".aitm/stories/010/1038"
        story.mkdir(parents=True)
        (story / "story.md").write_text("---\nid: 1038\n---\n")
        git("add", ".")
        git("-c", "user.email=fixture@example.invalid", "-c", "user.name=Fixture",
            "-c", "commit.gpgsign=false", "commit", "-m", "fixture")
        git("remote", "add", "origin", str(remote))
        git("push", "origin", "planning")
        file = root / "frozen.json"
        file.write_bytes(frozen)
        _, metrics["publish_ms"] = effort("session-publish-batch", 1038, repo, file)
        bare = lambda *args: run(["git", "--git-dir", str(remote), *args])[0]
        tip = bare("rev-parse", "planning")
        paths = bare("diff-tree", "--no-commit-id", "--name-only", "-r", "planning")
        expected = f".aitm/stories/010/1038/attachments/effort/session/{row['identity']}-r1.json"
        assert paths.decode().strip() == expected
        observed = bare("show", f"planning:{expected}")
        assert observed == json.dumps(row, sort_keys=True, separators=(",", ":")).encode()
        assert bare("ls-tree", "planning", expected).startswith(b"100644 blob ")
        _, metrics["publish_replay_ms"] = effort("session-publish-batch", 1038, repo, file)
        assert bare("rev-parse", "planning") == tip
        metrics["receipt_sha256"] = hashlib.sha256(observed).hexdigest()
    return metrics


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="aitm-468-") as directory:
        results = {
            name: [trial(Path(directory), name, index) for index in range(count)]
            for name, count in (("next-boundary", 5), ("bounded", 5), ("interrupt", 1), ("missing-path", 1))
        }
    for name in ("next-boundary", "bounded"):
        results[name + "-median-ms"] = {
            key: statistics.median(row[key] for row in results[name])
            for key in ("stop_ms", "recovery_ms")
        }
    print(json.dumps(results, indent=2, sort_keys=True))
