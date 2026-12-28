"""Qualify a single disposable lifecycle, user block and external review."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
from threading import Thread
import uuid

import pytest

ROOT = Path(__file__).resolve().parent
SOURCE = Path(os.environ["PROBE_CORE_SOURCE"]).resolve()
USAGE = Path(os.environ["PROBE_USAGE_PYTHON"]).absolute()
sys.path[:0] = [str(SOURCE / "packages/aitm-core"), str(SOURCE / "packages/aitm-core/src"),
                str(next((USAGE.parent.parent / "lib").glob("python*/site-packages")))]

from aitm_usage.effort.delivery_capture import DeliveryRecorder, DeliveryScope, dispatch_gate, verify_bundle

def digest(value):
    return hashlib.sha256(value).hexdigest()

def note(kind, **fields):
    with (ROOT / "progress.jsonl").open("a") as f:
        print(json.dumps({"kind": kind, **fields}, sort_keys=True), file=f, flush=True)

def put(name, payload):
    (ROOT / name).write_text(json.dumps(payload, sort_keys=True, separators=(",", ":")))

def process(*args, cwd=None, timeout=60):
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, timeout=timeout).stdout

def core_ref(row):
    return "core:" + digest(json.dumps([row["id"], row["operation_id"]]).encode())

def native_and_review(recorder, scope, case, source, tested, snapshot):
    candidate = process("git", "-C", str(case.root), "show", source.commit + ":first.txt")
    assert candidate == b"correct fixture implementation\n"
    wrong = process("git", "-C", str(case.root), "show", source.commit + "^:first.txt")
    assert wrong != candidate and digest(wrong) != digest(candidate)
    parts = runpy.run_path(str(ROOT / "native-probe.py"))
    server = parts["ThreadingHTTPServer"](("127.0.0.1", 0), parts["Endpoint"])
    Thread(target=server.serve_forever, daemon=True).start()
    native = parts["Native"](server)
    try:
        thread = native.start()
        turn = native.turn(thread, "PROBE_TOOL_INPUT")
        question = native.wait("item/tool/requestUserInput", turn)
        native_source = "codex:" + digest(json.dumps([thread, turn, question["id"],
                                                      question["params"]["itemId"]]).encode())
        request = "native-owner-request"
        assert dispatch_gate(recorder, scope, "open-request", "opening-owner", "block",
                             lambda: True, request=request, source=native_source)
        operation = "external-review"
        envelope = {
            "story": scope.story, "cycle": str(scope.cycle), "attempt": case.lease.attempt,
            "assignment": "opening-owner", "source_head": source.commit, "source_tree": source.tree,
            "tested_head": tested.commit, "tested_tree": tested.tree, "planning": snapshot.snapshot.revision,
            "candidate_sha256": digest(candidate), "review_model": "grok-4.7",
        }
        owner_ref = "grok:" + digest(json.dumps(envelope, sort_keys=True).encode())
        intent = recorder.append(scope, "review-start", "opening-owner", "work-start",
                                 operation=operation, role="review", source=owner_ref)
        assert intent.created
        put("review-intent.json", {"binding": envelope, "event": intent.record})
        prompt = ROOT / "private-review-prompt.md"
        prompt.write_text(
            "Read-only independent review of a disposable test candidate. Do not use tools. "
            "Check whether the only content below exactly matches the specification string "
            "correct fixture implementation, with one terminating newline. "
            "Reply with PASS or FAIL on the first line, followed by the exact head and SHA256 "
            "printed below and any finding. No other source was provided.\n"
            f"Head {source.commit}\nSHA256 {digest(candidate)}\n"
            f"Candidate bytes represented as Python text: {candidate.decode()!r}\n"
        )
        note("review-dispatch", source_head=source.commit, planning=snapshot.snapshot.revision)
        command = ["grok", "--no-memory", "--no-subagents", "--no-plan", "--disable-web-search",
                   "--permission-mode", "dontAsk", "--disallowed-tools",
                   "Bash,Glob,Grep,Read,Find,Task,Write,Edit", "--max-turns", "1",
                   "-m", "grok-4.7", "--output-format", "json", "--prompt-file", str(prompt)]
        with (ROOT / "private-review.json").open("xb") as reply, (ROOT / "private-review.err").open("xb") as stderr:
            review = subprocess.Popen(command, cwd=ROOT, stdout=reply, stderr=stderr)
            try:
                process(str(USAGE), str(ROOT / "handoff.py"), str(recorder.database),
                        str(scope.project), str(scope.story), str(scope.cycle), request)
                assert DeliveryRecorder(recorder.database).status(scope)["request"] == request
                result = review.wait(timeout=180)
            finally:
                if review.poll() is None:
                    review.kill()
                    review.wait()
        assert result == 0
        response_bytes = (ROOT / "private-review.json").read_bytes()
        response = json.loads(response_bytes)
        verdict = response["text"].strip()
        assert verdict.splitlines()[0].strip() == "PASS" and digest(candidate) in verdict and source.commit in verdict
        assert response["stopReason"] == "end_turn" and response["num_turns"] == 1
        models = sorted(response["modelUsage"])
        assert models and set(models) <= {"grok-4.7", "grok-4.7-build"}
        observed = recorder.append(scope, "review-end", "opening-owner", "work-end",
                                   operation=operation, outcome="exited", exit_code=0)
        assert observed.created
        put("review-receipt.json", {
            "binding": envelope, "response_sha256": digest(response_bytes), "models": models,
            "verdict": verdict, "event": observed.record, "stale_candidate_rejected": True,
        })
        def respond():
            native.push({"id": question["id"], "result": {"answers": {
                "approval1144": {"answers": ["Proceed (Recommended)"]}}}})
            native.receive(lambda message: message.get("method") == "serverRequest/resolved"
                           and message.get("params", {}).get("requestId") == question["id"])
            return True
        cold = DeliveryRecorder(recorder.database)
        assert dispatch_gate(cold, scope, "reply-request", "resuming-owner", "decision",
                             respond, request=request, disposition="reply", source=native_source)
        native.wait("turn/completed", turn)
        note("review-and-handoff", source_head=source.commit, restored="resuming-owner")
        return envelope
    finally:
        native.process.stdin.close()
        try:
            native.close()
        except subprocess.TimeoutExpired:
            native.process.kill()
            native.process.wait(timeout=5)
        server.shutdown()
        server.server_close()

class Pilot:
    def pytest_collection_finish(self, session):
        from tests.integration import test_c100 as fixture
        self.fixture = fixture
        old_state = fixture.Case.state
        old_ci = fixture.Case.publish_ci
        self.scope = DeliveryScope(uuid.UUID(int=1006), int(fixture.STORY), uuid.uuid4())
        self.recorder = DeliveryRecorder(ROOT / "integrated.sqlite")
        self.case = None
        self.initial = None
        self.pickup = None
        self.link = None

        def watch(case):
            state = old_state(case)
            if self.case is None:
                assert state.phase == "plan"
                self.case = case
                self.initial = {"planning": state.snapshot.revision,
                                "journal_sha256": digest(state.raw),
                                "plan_acceptance_event": state.facts("core.doc.accepted")[0]["id"]}
                self.recorder.append(self.scope, "enroll", "opening-owner", "enroll", children=[])
                note("enrolled", story=self.scope.story, cycle=str(self.scope.cycle), **self.initial)
            if self.pickup is None and state.phase == "dev":
                (delta,) = state.facts("core.attempt.started")
                actions = [row for row in state.facts("core.state.changed")
                           if row["operation_id"] == delta["operation_id"]]
                (row,) = [row for row in actions if row["data"]["to"]["state_id"] == "dev"]
                projected = self.recorder.append(self.scope, "active", "opening-owner",
                                                 "phase", phase="active", source=core_ref(row))
                self.pickup = {"event": row["id"], "operation": row["operation_id"],
                               "planning": state.snapshot.revision, "core_utc": row["ts"],
                               "recorder_event": projected.record}
                note("dev", event=row["id"], planning=state.snapshot.revision)
            return state

        def hosted(case, source, base, tested, outcome):
            if self.link is None and outcome == "passed":
                data = process("git", "-C", str(case.root), "show", source.commit + ":first.txt")
                if data == b"correct fixture implementation\n":
                    self.link = native_and_review(self.recorder, self.scope, case, source, tested, old_state(case))
            return old_ci(case, source, base, tested, outcome)

        fixture.Case.state = watch
        fixture.Case.publish_ci = hosted
        self.read_core = old_state

    def pytest_runtest_logreport(self, report):
        result = report
        note("pytest", stage=result.when, result=result.outcome)
        if result.when != "call" or not result.passed:
            return
        assert self.link and self.pickup
        end = self.read_core(self.case)
        assert end.phase == "done"
        (close,) = end.facts("core.attempt.closed")
        (event,) = [row for row in end.facts("core.state.changed")
                    if row["operation_id"] == close["operation_id"]
                    and row["data"]["to"]["state_id"] == "done"]
        host_head = self.fixture.git(self.case.code, "rev-parse", self.fixture.RELEASE)
        parents = self.fixture.git(self.case.code, "show", "-s", "--format=%P", host_head).split()
        assert parents[-1] == self.link["source_head"]
        receipt = {"initial": self.initial, "pickup": self.pickup, "done": {
            "event": event["id"], "operation": event["operation_id"],
            "planning": end.snapshot.revision, "core_utc": event["ts"],
            "journal_sha256": digest(end.raw), "fixture_merge_head": host_head,
            "fixture_merge_source_parent": parents[-1],
        }, "limitations": ["seeded Plan only", "Core hosted adapter remained C100 fixture",
                            "Grok evidence was recorded independently of Core sign-off"]}
        self.recorder.append(self.scope, "done", "resuming-owner", "done",
                             source=core_ref(event), children=[])
        mark = self.recorder.checkpoint(self.scope)
        bundle = self.recorder.bundle(self.scope)
        rows = verify_bundle(bundle, mark)
        assert next(r["sequence"] for r in rows if r["id"]=="review-start") < next(r["sequence"] for r in rows if r["id"]=="handoff") < next(r["sequence"] for r in rows if r["id"]=="review-end")
        put("checkpoint.json", mark)
        (ROOT / "bundle.json").write_bytes(bundle)
        put("core-evidence.json", receipt)
        note("sealed", count=len(rows), planning=end.snapshot.revision)

os.chdir(SOURCE / "packages/aitm-core")
raise SystemExit(pytest.main(["-xq", "-p", "no:cacheprovider", "--basetemp", str(ROOT / "pytest"),
    "tests/integration/test_c100.py::test_installed_configured_hosted_rework_and_closeout"], plugins=[Pilot()]))
