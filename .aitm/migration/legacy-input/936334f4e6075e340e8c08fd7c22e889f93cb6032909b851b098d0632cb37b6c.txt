"""Run only against a disposable origin and isolated Codex app-server."""
import json
import runpy
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from time import sleep
from uuid import UUID

from aitm_usage.effort.delivery_capture import (
    CaptureFault, DeliveryRecorder, DeliveryScope, dispatch_gate, run_work, verify_bundle,
)
from aitm_usage.effort.delivery_publication import publish_delivery
from aitm_usage.effort.session_publication import GitReceiptPublisher

parts = runpy.run_path(str(Path(__file__).with_name("native-probe.py")))
project = UUID(int=1006)
case_a = DeliveryScope(project, 16, UUID(int=101))
case_b = DeliveryScope(project, 17, UUID(int=102))
epic = DeliveryScope(project, 18, UUID(int=103))
fault_case = DeliveryScope(project, 19, UUID(int=104))

def command(seconds):
    return [sys.executable, "-c", "import sys,time; time.sleep(float(sys.argv[1]))", str(seconds)]

def git(path, *args):
    return subprocess.run(["git", "-C", str(path), *args], check=True, capture_output=True).stdout

def native_ref(*fields):
    return "codex:" + sha256(":".join(map(str, fields)).encode()).hexdigest()

def phase(recorder, stream, name):
    recorder.append(stream, name, "owner", "phase", phase=name, source=f"fixture:workflow:{name}")

def exercise(directory, native):
    recorder = DeliveryRecorder(directory / "producer.sqlite")
    for stream in (case_a, case_b, epic, fault_case):
        children = [case_a.wire(), case_b.wire()] if stream == epic else []
        recorder.append(stream, "enroll", "owner", "enroll", children=children)
    sleep(.04)
    for stream in (case_a, case_b, epic, fault_case):
        phase(recorder, stream, "ready")
    sleep(.04)
    for stream in (case_a, case_b, epic, fault_case):
        phase(recorder, stream, "active")
    assert run_work(recorder, epic, "orchestrate", "owner", "agent", "fixture:epic-worker", command(.05)).exit_code == 0

    thread = native.start()
    turn = native.turn(thread, "PROBE_TOOL_INPUT")
    question = native.wait("item/tool/requestUserInput", turn)
    request = "native-gate"
    source = native_ref(thread, turn, question["id"], question["params"]["itemId"])
    observed = []
    def notify():
        assert recorder.status(case_a)["pending_forward"]
        observed.append("notify")
        return True
    assert dispatch_gate(recorder, case_a, "block-a", "owner", "block", notify,
                         request=request, source=source)
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [
            pool.submit(run_work, recorder, case_a, "local", "owner", "tool", "fixture:local-tool", command(.20)),
            pool.submit(run_work, recorder, case_a, "ci", "owner", "ci", "fixture:ci-run", command(.15)),
            pool.submit(run_work, recorder, case_a, "review", "owner", "review", "fixture:review-run", command(.12)),
            pool.submit(run_work, recorder, case_b, "worker", "owner", "agent", "fixture:child-b-worker", command(.08)),
        ]
        assert [future.result().exit_code for future in futures] == [0, 0, 0, 0]

    cold = DeliveryRecorder(directory / "producer.sqlite")
    cold.append(case_a, "transfer", "owner", "transfer", successor="successor")
    def reply():
        assert cold.status(case_a)["pending_forward"]
        native.push({"id": question["id"], "result": {"answers": {
            "approval1144": {"answers": ["Proceed (Recommended)"]}
        }}})
        native.receive(lambda message: message.get("method") == "serverRequest/resolved"
                       and message.get("params", {}).get("requestId") == question["id"])
        observed.append("reply")
        return True
    assert dispatch_gate(cold, case_a, "reply-a", "successor", "decision", reply,
                         request=request, disposition="reply", source=source)
    assert not dispatch_gate(cold, case_a, "reply-a", "successor", "decision", reply,
                             request=request, disposition="reply", source=source)
    assert observed == ["notify", "reply"]
    native.wait("turn/completed", turn)
    assert run_work(cold, case_a, "successor-work", "successor", "agent",
                    "fixture:successor-work", command(.05)).exit_code == 0
    cold.append(case_a, "done", "successor", "done", source="fixture:workflow:done-a", children=[])
    cold.append(case_b, "done", "owner", "done", source="fixture:workflow:done-b", children=[])
    child_marks = [cold.checkpoint(stream) for stream in (case_a, case_b)]
    cold.append(epic, "done", "owner", "done", source="fixture:workflow:done-epic", children=child_marks)
    def lost():
        raise ConnectionError("fixture lost external forwarding acknowledgement")
    try:
        dispatch_gate(cold, fault_case, "fault-gate", "owner", "block", lost,
                      request="fault-request", source="fixture:failed-gateway")
    except ConnectionError:
        pass
    assert cold.status(fault_case)["pending_forward"]
    try:
        cold.append(fault_case, "done", "owner", "done", source="fixture:invalid-close", children=[])
    except CaptureFault:
        pass
    else:
        raise AssertionError("pending effect yielded terminal checkpoint")
    return cold, child_marks, observed

def publish(directory, recorder, child_marks):
    repository, remote = directory / "work", directory / "remote.git"
    repository.mkdir()
    remote.mkdir()
    git(remote, "init", "--bare")
    git(repository, "init", "-b", "planning")
    git(repository, "config", "user.email", "pilot@example.invalid")
    git(repository, "config", "user.name", "Delivery pilot fixture")
    for stream in (case_a, case_b, epic):
        file = repository / f".aitm/stories/000/{stream.story}/story.md"
        file.parent.mkdir(parents=True)
        file.write_text(f"---\nid: {stream.story}\n---\n")
    git(repository, "add", ".aitm")
    git(repository, "commit", "-m", "Disposable planning stories")
    git(repository, "remote", "add", "origin", str(remote))
    git(repository, "push", "origin", "planning")
    git(repository, "tag", "-a", "local-only", "-m", "must stay local")
    git(repository, "config", "push.followTags", "true")
    original = GitReceiptPublisher._run
    lost_ack = []
    def forget_response(adapter, *args, **kwargs):
        result = original(adapter, *args, **kwargs)
        if args[0] == "push" and not lost_ack:
            assert result.returncode == 0
            lost_ack.append(args[-1].split(":")[0])
            return subprocess.CompletedProcess(result.args, 124, b"", b"")
        return result
    GitReceiptPublisher._run = forget_response
    try:
        try:
            publish_delivery(recorder, epic, repository, str(remote),
                             child_checkpoints=child_marks)
        except ValueError as error:
            assert "child artifact" in str(error)
        else:
            raise AssertionError("epic published before its children")
        rows = []
        for stream in (case_a, case_b, epic):
            marks = child_marks if stream == epic else []
            artifact, tip = publish_delivery(recorder, stream, repository, str(remote),
                                             child_checkpoints=marks)
            bytes_at_tip = git(remote, "show", f"{tip}:{artifact}")
            expected = recorder.checkpoint(stream)
            events = verify_bundle(bytes_at_tip, expected, marks)
            evidence = Path(__file__).resolve().parent / "evidence"
            evidence.mkdir(exist_ok=True)
            (evidence / f"story-{stream.story}-bundle.json").write_bytes(bytes_at_tip)
            (evidence / f"story-{stream.story}-producer-checkpoint.json").write_text(
                json.dumps(expected, sort_keys=True, separators=(",", ":")))
            assert publish_delivery(recorder, stream, repository, str(remote),
                                    child_checkpoints=marks) == (artifact, tip)
            assert len(git(remote, "log", "--format=%H", "planning", "--", artifact).splitlines()) == 1
            for index in (1, -1):
                corrupt = json.loads(bytes_at_tip)
                del corrupt["events"][index]
                try:
                    verify_bundle(json.dumps(corrupt, sort_keys=True, separators=(",", ":")).encode(),
                                  expected, marks)
                except CaptureFault:
                    pass
                else:
                    raise AssertionError("missing event was not detected")
            start = events[0]["utc_ms"]
            rows.append({"scope": stream.wire(), "checkpoint": expected,
                         "events": [{**{k: e[k] for k in ("sequence","id","kind","assignment","facts")},
                                     "elapsed_ms": e["utc_ms"] - start} for e in events]})
        assert lost_ack and git(remote, "cat-file", "-t", lost_ack[0]).strip() == b"commit"
        assert git(remote, "tag", "--list") == b""
    finally:
        GitReceiptPublisher._run = original
    return rows

def main():
    server = parts["ThreadingHTTPServer"](("127.0.0.1", 0), parts["Endpoint"])
    Thread(target=server.serve_forever, daemon=True).start()
    native = parts["Native"](server)
    try:
        with TemporaryDirectory() as tmp:
            directory = Path(tmp)
            recorder, child_marks, observed = exercise(directory, native)
            rows = publish(directory, recorder, child_marks)
            print(json.dumps({
                "scope": "controlled managed pilot",
                "native_transport": "real isolated Codex app-server with loopback model fixture",
                "local_processes": "real",
                "ci_and_review": "local stand-ins with separate scoped source identities",
                "workflow_phase_and_done": "fixture authority; installed Core C100 checked separately",
                "forwarded": observed,
                "withdrawn_ack_verified_by_git_readback": True,
                "unrelated_annotated_tag_not_published": True,
                "epic_rejected_before_child_artifacts_were_published": True,
                "deleted_middle_and_tail_rejected_for_each_stream": True,
                "pending_forward_prevented_seal": recorder.status(fault_case)["pending_forward"],
                "streams": rows,
            }, indent=2))
    finally:
        native.process.stdin.close()
        try:
            native.close()
        except subprocess.TimeoutExpired:
            native.process.kill()
            native.process.wait(timeout=5)
        server.shutdown()
        server.server_close()

if __name__ == "__main__":
    main()
