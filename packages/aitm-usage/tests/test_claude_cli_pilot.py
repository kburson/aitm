"""Fixture run of the ordinary Claude CLI pilot (#466) against a fake binary.

The fake writes a 2.1.331-shaped transcript and stream for each print turn,
so the pilot's own wiring (fresh and resumed dispatch in one native session,
independent tally, story switch and replay) runs without a provider.
"""

import importlib
import json
import sys
from pathlib import Path
from uuid import UUID

import pytest

_TOOLS = Path(__file__).resolve().parents[3] / "tools" / "qualification"

_FAKE = r"""
import json, os, sys, uuid
from pathlib import Path

args = sys.argv[1:]
flag = "--resume" if "--resume" in args else "--session-id"
session = args[args.index(flag) + 1]
prompt_text = args[-1]
model = args[args.index("--model") + 1]
project = Path(os.environ["FAKE_CLAUDE_ROOT"]) / "proj"
project.mkdir(parents=True, exist_ok=True)
transcript = project / f"{session}.jsonl"
rows = [json.loads(l) for l in transcript.read_text().splitlines()] if transcript.exists() else []
if flag == "--resume" and not rows:
    sys.exit(2)
turn = len([r for r in rows if r.get("turnPromptId")]) + 1
prompt, root, reply = (str(uuid.uuid4()) for _ in range(3))
output = 4 + turn
usage = {
    "input_tokens": 3,
    "cache_read_input_tokens": 1000 * turn,
    "cache_creation_input_tokens": 200,
    "cache_creation": {"ephemeral_5m_input_tokens": 0, "ephemeral_1h_input_tokens": 200},
    "output_tokens": output,
    "output_tokens_details": {"thinking_tokens": 0},
}
common = {"sessionId": session, "version": "2.1.331", "entrypoint": "sdk-cli", "isSidechain": False}
user = {**common, "type": "user", "uuid": root, "parentUuid": rows[-1]["uuid"] if rows else None,
        "promptId": prompt, "turnPromptId": prompt, "timestamp": "2026-12-07T18:00:00Z",
        "message": {"role": "user", "content": prompt_text}}
message = {"id": f"msg_{turn}", "model": model, "stop_reason": "end_turn", "usage": usage}
assistant = {**common, "type": "assistant", "uuid": reply, "parentUuid": root,
             "timestamp": "2026-12-07T18:00:01Z", "requestId": f"req_{turn}", "message": message}
with transcript.open("a") as f:
    for row in (user, assistant):
        f.write(json.dumps(row) + "\n")
since = {model: {"inputTokens": 3, "cacheReadInputTokens": 1000 * turn,
                 "cacheCreationInputTokens": 200, "cacheCreationEphemeral5mInputTokens": 0,
                 "cacheCreationEphemeral1hInputTokens": 200, "outputTokens": output,
                 "thinkingTokens": 0}}
for row in (
    {"type": "system", "subtype": "init", "session_id": session, "claude_code_version": "2.1.331"},
    {"type": "assistant", "session_id": session, "uuid": reply, "request_id": f"req_{turn}",
     "message": message, "parent_tool_use_id": None},
    {"type": "result", "session_id": session, "terminal_reason": "completed", "subtype": "success",
     "is_error": False, "usage": {"output_tokens": output}, "modelUsage": {},
     "model_usage_since_last_result": since},
):
    print(json.dumps(row))
"""


@pytest.fixture
def pilot(monkeypatch):
    monkeypatch.syspath_prepend(str(_TOOLS))
    return importlib.import_module("claude_cli_pilot")


def _common(tmp_path):
    return [
        "--database",
        str(tmp_path / "effort.db"),
        "--project",
        str(UUID(int=1)),
        "--pilot-session",
        str(UUID(int=2)),
        "--fresh",
        str(UUID(int=3)),
        "--resume",
        str(UUID(int=4)),
        "--claude-session",
        str(UUID(int=5)),
        "--projects-root",
        str(tmp_path / "projects"),
    ]


def test_fresh_resume_and_recovery_qualify_on_fixture(
    pilot, tmp_path, monkeypatch, capsys
):
    fake = tmp_path / "claude"
    fake.write_text(f"#!{sys.executable}\n{_FAKE}")
    fake.chmod(0o755)
    (tmp_path / "projects").mkdir()
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.setenv("FAKE_CLAUDE_ROOT", str(tmp_path / "projects"))
    run = _common(tmp_path) + [
        "--story",
        "466",
        "--remote",
        "https://example.invalid/planning.git",
        "--claude",
        str(fake),
        "--workdir",
        str(work),
        "--inherit-env",
        "FAKE_CLAUDE_ROOT",
    ]

    assert pilot.main(["run", *run]) == 0
    live = json.loads(capsys.readouterr().out)
    assert live["qualified"] and live["tally_matches"]
    assert [r["case"] for r in live["receipts"]] == ["fresh", "resume"]
    assert {r["story"] for r in live["receipts"]} == {466}
    assert live["transcript_tally"] == [
        {"requests": 1, "total_tokens": 1208, "output_tokens": 5},
        {"requests": 1, "total_tokens": 2209, "output_tokens": 6},
    ]
    assert live["story_total_tokens"] == 3417

    recover = _common(tmp_path) + ["--switch-story", "467"]
    assert pilot.main(["recover", *recover]) == 0
    replay = json.loads(capsys.readouterr().out)
    assert replay["replays"] == {"fresh": "replayed", "resume": "replayed"}
    assert replay["replay_unchanged"]
    assert replay["receipts_sha256"] == live["receipts_sha256"]
    assert {r["story"] for r in replay["receipts"]} == {466}


def test_tally_attributes_requests_to_their_opening_prompt(pilot):
    def row(uuid, parent, **extra):
        return json.dumps({"uuid": uuid, "parentUuid": parent, **extra}).encode()

    usage = {
        "input_tokens": 1,
        "cache_read_input_tokens": 2,
        "cache_creation_input_tokens": 3,
        "output_tokens": 4,
    }
    evidence = b"\n".join(
        [
            row("a", None, type="user", turnPromptId="p1"),
            row("b", "a", type="assistant", requestId="r1", message={"usage": usage}),
            row("c", "b", type="user", turnPromptId=None),
            row("d", "c", type="assistant", requestId="r2", message={"usage": usage}),
            row("e", "d", type="assistant", requestId="r2", message={"usage": usage}),
            row("f", "e", type="user", turnPromptId="p2"),
            row("g", "f", type="assistant", requestId="r3", message={"usage": usage}),
            row(
                "h",
                "g",
                type="assistant",
                isSidechain=True,
                requestId="r4",
                message={"usage": usage},
            ),
        ]
    )

    assert pilot._tally(evidence) == [
        {"requests": 2, "total_tokens": 20, "output_tokens": 8},
        {"requests": 1, "total_tokens": 10, "output_tokens": 4},
    ]
