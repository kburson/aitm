"""Drive a real isolated Codex app-server with a scripted localhost Responses endpoint."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
from queue import Queue, Empty
import subprocess
import shlex
import shutil
import sys
from threading import Thread
from time import monotonic

ROOT = Path(__file__).parent.resolve()
RUN = ROOT / "native-runtime"
RUN.mkdir(exist_ok=True)
HOME = RUN / "home"
HOME.mkdir(exist_ok=True)
WORK = RUN / "work"
WORK.mkdir(exist_ok=True)
LOG = ROOT / "native.jsonl"

def record(**fields):
    fields["monotonic_ns"] = __import__("time").monotonic_ns()
    with LOG.open("a") as f:
        f.write(json.dumps(fields, separators=(",", ":")) + "\n")

def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for leaf in value.values():
            yield from strings(leaf)
    elif isinstance(value, list):
        for leaf in value:
            yield from strings(leaf)

CASES = {
    "PROBE_MANUAL_PICKUP": "Manual fixture picked up.",
    "PROBE_MANUAL_DONE": "Manual fixture completed.",
    "PROBE_PICKUP": "Fixture picked up.",
    "PROBE_ORDINARY": "Ordinary response.",
    "PROBE_OPTIONAL": "What color do you prefer? I am continuing meanwhile.",
    "PROBE_BLOCK": "Which approval can authorize story continuation? Story progress is paused.",
    "PROBE_TOOL_INPUT": "Structured requester completed.",
    "PROBE_TOOL_CANCEL": "Structured requester interrupted.",
    "PROBE_CONCURRENT": "Contributor ran local work while requester waited.",
    "PROBE_REPLY": "Matched fixture reply received.",
    "PROBE_CANCELLATION": "Waiting for another approval.",
    "PROBE_RELEASE": "Assignment released while awaiting a reply.",
    "PROBE_LATE_REPLY": "Old assignment remains released.",
    "PROBE_DONE": "Fixture done.",
}
TOOLS = ("PROBE_OPTIONAL", "PROBE_BLOCK", "PROBE_CANCELLATION", "PROBE_CONCURRENT")

def action(body):
    values = body.get("input", [])
    user = [x for x in values if isinstance(x, dict) and x.get("role") == "user"]
    trigger = next((t for msg in reversed(user) for s in strings(msg) for t in CASES if t in s), "")
    turn_start = max((i for i, item in enumerate(values)
                      if isinstance(item, dict) and item.get("role") == "user"), default=-1)
    outputs = [item for item in values[turn_start + 1:] if isinstance(item, dict)
               and item.get("type") in {"function_call_output", "custom_tool_call_output"}]
    tool_names = [x.get("name") for x in body.get("tools", [])]
    reminder_seen = any("CAPTURE_REMINDER_1144" in x for x in strings(values))
    record(direction="model_request_summary", trigger=trigger, has_tool_result=bool(outputs),
           reminder_seen=reminder_seen, tools=tool_names)
    if trigger.startswith("PROBE_MANUAL_") and not outputs:
        last_user = " ".join(strings(user[-1]))
        arm = "manual-replaced" if "ARM_REPLACED" in last_user else "manual-fresh"
        phase = "pickup" if trigger.endswith("PICKUP") else "done"
        command = shlex.join([sys.executable, str(ROOT / "manual_fixture.py"),
                              str(WORK / arm), phase, "capture" if reminder_seen else "omit"])
        return "exec_command", {"cmd": command, "workdir": str(WORK)}
    if trigger in ("PROBE_TOOL_INPUT", "PROBE_TOOL_CANCEL") and not outputs:
        return "request_user_input", {"questions": [{
            "id": "approval1144", "header": "Authorization",
            "question": "May story 16 proceed after the local check?",
            "options": [{"label": "Proceed (Recommended)", "description": "Resume the fixture."},
                        {"label": "Wait", "description": "Keep the fixture paused."}]}]}
    if trigger in TOOLS and not outputs and "exec_command" in tool_names:
        args = {"cmd": "printf '%s\\n' fixture-local-tool", "workdir": str(WORK)}
        if trigger in ("PROBE_BLOCK", "PROBE_CANCELLATION"):
            args.update(sandbox_permissions="require_escalated", justification="Fixture approval pause")
        return "exec_command", args
    return None, CASES.get(trigger, "Fixture response.")

class Endpoint(BaseHTTPRequestHandler):
    hits = 0

    def log_message(self, *unused):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        tool, payload = action(body)
        Endpoint.hits += 1
        seq = Endpoint.hits
        item_id = f"fixture-item-{seq}"
        response = {"id": f"fixture-response-{seq}", "object": "response",
                    "created_at": 1730000000, "status": "completed",
                    "model": body.get("model", "fixture"), "output": [],
                    "usage": {"input_tokens": 12, "output_tokens": 4, "total_tokens": 16}}
        if tool:
            item = {"type": "function_call", "id": item_id, "call_id": f"call-fixture-{seq}",
                    "name": tool, "arguments": json.dumps(payload), "status": "completed"}
        else:
            item = {"type": "message", "id": item_id, "role": "assistant",
                    "status": "completed", "content": [{"type": "output_text",
                    "text": payload, "annotations": []}]}
        events = [
            {"type": "response.created", "response": {**response, "status": "in_progress"}},
            {"type": "response.output_item.added", "output_index": 0, "item": item},
            {"type": "response.output_item.done", "output_index": 0, "item": item},
            {"type": "response.completed", "response": {**response, "output": [item]}},
        ]
        if not tool:
            events.insert(2, {"type": "response.output_text.delta", "item_id": item_id,
                              "output_index": 0, "content_index": 0, "delta": payload})
        data = "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in events).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

class Native:
    def __init__(self, endpoint):
        self.inbox = Queue()
        self.message_id = 0
        self.home = HOME / ".codex"
        self.home.mkdir(exist_ok=True)
        cfg = self.home / "config.toml"
        cfg.write_text(f'''model = "fixture-model"
model_provider = "fixture"
approval_policy = "on-request"
sandbox_mode = "workspace-write"
[model_providers.fixture]
name = "Isolated fixture"
base_url = "http://127.0.0.1:{endpoint.server_port}/v1"
wire_api = "responses"
request_max_retries = 0
stream_max_retries = 0
[features]
default_mode_request_user_input = true
''')
        env = {key: os.environ[key] for key in ("PATH", "SHELL", "LANG") if key in os.environ}
        env.update(HOME=str(HOME), CODEX_HOME=str(self.home), TMPDIR=str(RUN), USER="fixture",
                   RUST_LOG="error", XDG_CACHE_HOME=str(RUN / "cache"))
        stderr = (RUN / "stderr.log").open("w")
        self.process = subprocess.Popen(["codex", "app-server", "--stdio"], cwd=WORK, env=env,
                                        text=True, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=stderr)
        Thread(target=self.reader, daemon=True).start()

    def reader(self):
        for line in self.process.stdout:
            msg = json.loads(line)
            method = msg.get("method")
            p = msg.get("params") or {}
            item = p.get("item") or {}
            turn = p.get("turn") or {}
            fields = {"method": method, "id": msg.get("id"),
                      "thread": p.get("threadId") or (p.get("thread") or {}).get("id"),
                      "turn": p.get("turnId") or turn.get("id"), "turn_status": turn.get("status"),
                      "item": item.get("type"), "item_id": p.get("itemId") or item.get("id"),
                      "command": item.get("command") or p.get("command"),
                      "text": item.get("text"), "question_ids": [q["id"] for q in p.get("questions", [])] or None,
                      "status": item.get("status") or p.get("status"),
                      "request": p.get("requestId"), "error": msg.get("error") or p.get("error")}
            record(direction="native", **{k: v for k, v in fields.items() if v is not None})
            self.inbox.put(msg)

    def push(self, value):
        record(direction="client", **value)
        self.process.stdin.write(json.dumps(value) + "\n")
        self.process.stdin.flush()

    def receive(self, predicate, timeout=12):
        end = monotonic() + timeout
        while monotonic() < end:
            try:
                msg = self.inbox.get(timeout=max(0, end - monotonic()))
            except Empty:
                break
            if predicate(msg):
                return msg
        raise TimeoutError("app-server returned no matching event")

    def request(self, method, params=None):
        self.message_id += 1
        identity = self.message_id
        self.push({"id": identity, "method": method, "params": params or {}})
        msg = self.receive(lambda m: m.get("id") == identity and not m.get("method"))
        if "error" in msg:
            raise RuntimeError(msg["error"])
        return msg["result"]

    def start(self):
        result = self.request("initialize", {"clientInfo": {
            "name": "probe1144", "title": "Isolated probe", "version": "0.1"},
            "capabilities": {"experimentalApi": True}})
        record(direction="native_start", user_agent=result.get("userAgent"))
        self.push({"method": "initialized"})
        return self.thread()

    def thread(self):
        return self.request("thread/start", {"cwd": str(WORK)})["thread"]["id"]

    def turn(self, thread, text):
        return self.request("turn/start", {"threadId": thread, "input": [{
            "type": "text", "text": text, "text_elements": []}]})["turn"]["id"]

    def wait(self, method, turn=None):
        return self.receive(lambda msg: msg.get("method") == method and
            (turn is None or msg.get("params", {}).get("turnId") == turn
             or msg.get("params", {}).get("turn", {}).get("id") == turn))

    def close(self):
        self.process.terminate()
        self.process.wait(timeout=5)

def protocol(role, request, kind):
    response = subprocess.check_output(
        [sys.executable, str(ROOT / "block_protocol.py"), str(RUN / "protocol.sqlite"),
         "story-16", role, request, kind], text=True)
    recorded = json.loads(response)
    record(direction="explicit_protocol", kind=kind, **recorded)
    return recorded

def run_manual_controls(native):
    for arm, replace in (("manual-fresh", False), ("manual-replaced", True)):
        path = WORK / arm
        if path.is_dir():
            shutil.rmtree(path)
        thread = native.thread()
        label = "ARM_REPLACED" if replace else "ARM_FRESH"
        pickup = native.turn(thread, f"PROBE_MANUAL_PICKUP {label} CAPTURE_REMINDER_1144")
        native.wait("turn/completed", pickup)
        finishing = native.thread() if replace else thread
        done = native.turn(finishing, f"PROBE_MANUAL_DONE {label}")
        native.wait("turn/completed", done)
        inventory = [json.loads(line) for line in (path / "independent.jsonl").read_text().splitlines()]
        captured = [json.loads(line)["capture"] for line in (path / "capture.jsonl").read_text().splitlines()]
        assert [row["event"] for row in inventory] == ["pickup", "done"]
        assert captured == (["pickup"] if replace else ["pickup", "done"])
        record(direction="manual_fixture", arm=arm, independent=inventory, captured=captured,
               context_replaced=replace)

def main():
    LOG.unlink(missing_ok=True)
    (RUN / "protocol.sqlite").unlink(missing_ok=True)
    server = ThreadingHTTPServer(("127.0.0.1", 0), Endpoint)
    Thread(target=server.serve_forever, daemon=True).start()
    native = Native(server)
    try:
        first = native.start()
        protocol("assignment-A", "-", "assignment")
        for label in ("PICKUP", "ORDINARY", "OPTIONAL"):
            turn = native.turn(first, f"PROBE_{label} " +
                ("CAPTURE_REMINDER_1144" if label == "PICKUP" else ""))
            native.wait("turn/completed", turn)
        turn = native.turn(first, "PROBE_BLOCK")
        approval = native.wait("item/commandExecution/requestApproval", turn)
        native.push({"id": approval["id"], "result": {"decision": "accept"}})
        native.wait("turn/completed", turn)
        reply = native.turn(first, "PROBE_REPLY")
        native.wait("turn/completed", reply)
        turn = native.turn(first, "PROBE_CANCELLATION")
        approval = native.wait("item/commandExecution/requestApproval", turn)
        native.push({"id": approval["id"], "result": {"decision": "cancel"}})
        native.wait("turn/completed", turn)

        turn = native.turn(first, "PROBE_TOOL_INPUT")
        question = native.wait("item/tool/requestUserInput", turn)
        assert protocol("assignment-A", "request-A", "block")["committed"]
        contributor = native.thread()
        ci = __import__("ci_fixture")
        ci_request = ci.launch(RUN, record)
        concurrent = native.turn(contributor, "PROBE_CONCURRENT")
        native.wait("turn/completed", concurrent)
        ci_request.wait(timeout=5)
        record(direction="fixture_ci", run="run1144", status="completed",
               conclusion="success", rc=ci_request.returncode)
        assert protocol("assignment-A", "unknown", "reply")["committed"] is False
        assert protocol("assignment-A", "request-A", "reply")["disposition"] == "resume-assignment"
        assert protocol("assignment-A", "request-A", "reply")["replay"]
        native.push({"id": question["id"], "result": {"answers": {"approval1144": {"answers": ["Proceed (Recommended)"]}}}})
        native.wait("turn/completed", turn)
        turn = native.turn(first, "PROBE_TOOL_CANCEL")
        native.wait("item/tool/requestUserInput", turn)
        assert protocol("assignment-A", "request-B", "block")["committed"]
        assert protocol("assignment-A", "request-B", "cancel")["disposition"] == "request-canceled"
        native.request("turn/interrupt", {"threadId": first, "turnId": turn})
        native.wait("turn/completed", turn)
        assert protocol("assignment-A", "request-C", "block")["committed"]
        assert protocol("assignment-A", "-", "release")["committed"]
        turn = native.turn(first, "PROBE_RELEASE")
        native.wait("turn/completed", turn)
        second = native.thread()
        assert protocol("assignment-A", "request-C", "reply")["disposition"] == "late-reply-no-resume"
        assert protocol("assignment-B", "-", "assignment")["committed"]
        for label in ("LATE_REPLY", "DONE"):
            turn = native.turn(second, "PROBE_" + label)
            native.wait("turn/completed", turn)
        run_manual_controls(native)
    finally:
        native.close()
        server.shutdown()
        server.server_close()

if __name__ == "__main__":
    main()
