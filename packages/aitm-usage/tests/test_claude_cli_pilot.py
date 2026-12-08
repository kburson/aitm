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
if flag == "--resume" and os.environ.get("FAKE_REKEY_FIRST_PROMPT"):
    # Give the settled first turn a different prompt id, same lineage and counters.
    old = rows[0]["promptId"]
    new = str(uuid.uuid4())
    for row in rows:
        for key in ("promptId", "turnPromptId"):
            if row.get(key) == old:
                row[key] = new
    transcript.write_text("".join(json.dumps(row) + "\n" for row in rows))
turn = len([r for r in rows if r.get("turnPromptId")]) + 1
counters = 1 if os.environ.get("FAKE_EQUAL_TURNS") else turn
prompt, root, reply = (str(uuid.uuid4()) for _ in range(3))
output = 4 + counters
usage = {
    "input_tokens": 3,
    "cache_read_input_tokens": 1000 * counters,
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
since = {model: {"inputTokens": 3, "cacheReadInputTokens": 1000 * counters,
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


def _setup(tmp_path, monkeypatch, *inherit):
    fake = tmp_path / "claude"
    fake.write_text(f"#!{sys.executable}\n{_FAKE}")
    fake.chmod(0o755)
    (tmp_path / "projects").mkdir()
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.setenv("FAKE_CLAUDE_ROOT", str(tmp_path / "projects"))
    return _common(tmp_path) + [
        "--story",
        "466",
        "--remote",
        _REMOTE,
        "--claude",
        str(fake),
        "--workdir",
        str(work),
        "--inherit-env",
        "FAKE_CLAUDE_ROOT",
        *(arg for name in inherit for arg in ("--inherit-env", name)),
    ]


_REMOTE = "https://example.invalid/planning.git"


def _vector(cached, output, total, *, write_1h=200):
    return {
        "input_tokens": cached + 3,
        "cached_input_tokens": cached,
        "cache_write_5m_tokens": 0,
        "cache_write_1h_tokens": write_1h,
        "output_tokens": output,
        "reasoning_output_tokens": 0,
        "total_tokens": total,
    }


def test_fresh_resume_and_recovery_qualify_on_fixture(
    pilot, tmp_path, monkeypatch, capsys
):
    run = _setup(tmp_path, monkeypatch)

    assert pilot.main(["run", *run]) == 0
    live = json.loads(capsys.readouterr().out)
    assert live["qualified"] and live["tally_matches"]
    assert [r["case"] for r in live["receipts"]] == ["fresh", "resume"]
    assert {r["story"] for r in live["receipts"]} == {466}
    assert live["transcript_tally"] == [
        {"requests": 1, "tokens": _vector(1000, 5, 1208)},
        {"requests": 1, "tokens": _vector(2000, 6, 2209)},
    ]
    assert [r["tokens"] for r in live["receipts"]] == [
        _vector(1000, 5, 1208),
        _vector(2000, 6, 2209),
    ]
    assert live["story_total_tokens"] == 3417

    recover = _common(tmp_path) + ["--story", "466", "--switch-story", "467"]
    assert pilot.main(["recover", *recover]) == 0
    replay = json.loads(capsys.readouterr().out)
    assert replay["replays"] == {"fresh": "replayed", "resume": "replayed"}
    assert replay["replay_unchanged"]
    assert replay["receipts_sha256"] == live["receipts_sha256"]
    assert {r["story"] for r in replay["receipts"]} == {466}


def test_run_refuses_attempts_enrolled_on_another_story(pilot, tmp_path, monkeypatch):
    from aitm_usage.effort.receipts import Role
    from aitm_usage.effort.session import SessionStore

    run = _setup(tmp_path, monkeypatch)
    store = SessionStore(tmp_path / "effort.db", UUID(int=1))
    store.select(UUID(int=2), 465, _REMOTE)
    for attempt, launch in ((3, pilot._FRESH_LAUNCH), (4, pilot._RESUME_LAUNCH)):
        store.expect(
            UUID(int=2),
            UUID(int=attempt),
            Role.WORKER,
            store.reference("launch", launch),
        )

    with pytest.raises(SystemExit, match="different story"):
        pilot.main(["run", *run])
    assert not (tmp_path / "projects" / "proj").exists()


def test_recovery_that_changes_the_settled_revision_is_not_a_replay(
    pilot, tmp_path, monkeypatch, capsys
):
    run = _setup(tmp_path, monkeypatch)
    assert pilot.main(["run", *run]) == 0
    live = json.loads(capsys.readouterr().out)
    transcript = tmp_path / "projects" / "proj" / f"{UUID(int=5)}.jsonl"
    rows = [json.loads(line) for line in transcript.read_text().splitlines()]
    # Same counters, so the tally still agrees; only the retained model moves.
    rows[1]["message"]["model"] = "claude-unrecognized"
    transcript.write_text("".join(json.dumps(row) + "\n" for row in rows))

    recover = _common(tmp_path) + ["--story", "466", "--switch-story", "467"]
    assert pilot.main(["recover", *recover]) == 4
    replay = json.loads(capsys.readouterr().out)
    assert replay["replays"]["fresh"] != "replayed"
    assert replay["replays"]["resume"] == "replayed"
    assert not replay["qualified"]
    assert replay["receipts_sha256"] == live["receipts_sha256"]


def test_recovery_refuses_swapped_case_arguments(pilot, tmp_path, monkeypatch, capsys):
    # Equal usage in both turns, so only the dispatch launch tells them apart.
    monkeypatch.setenv("FAKE_EQUAL_TURNS", "1")
    run = _setup(tmp_path, monkeypatch, "FAKE_EQUAL_TURNS")
    assert pilot.main(["run", *run]) == 0
    fresh_tokens, resume_tokens = (
        r["tokens"] for r in json.loads(capsys.readouterr().out)["receipts"]
    )
    assert fresh_tokens == resume_tokens == _vector(1000, 5, 1208)
    swapped = _common(tmp_path)
    fresh, resume = swapped.index("--fresh") + 1, swapped.index("--resume") + 1
    swapped[fresh], swapped[resume] = swapped[resume], swapped[fresh]

    with pytest.raises(SystemExit, match="dispatched as another case"):
        pilot.main(["recover", *swapped, "--story", "466", "--switch-story", "467"])


def test_recovery_without_rate_evidence_is_not_a_replay(
    pilot, tmp_path, monkeypatch, capsys
):
    from dataclasses import replace

    from aitm_usage.effort.session import SessionStore

    run = _setup(tmp_path, monkeypatch)
    assert pilot.main(["run", *run]) == 0
    capsys.readouterr()
    original = SessionStore.recover

    def stripped(self, *args, **kwargs):
        observation = original(self, *args, **kwargs)
        return replace(observation, model=None, request_usage=())

    monkeypatch.setattr(SessionStore, "recover", stripped)
    recover = _common(tmp_path) + ["--story", "466", "--switch-story", "467"]
    assert pilot.main(["recover", *recover]) == 4
    replay = json.loads(capsys.readouterr().out)
    assert replay["replays"] == {"fresh": "changed", "resume": "changed"}
    assert not replay["qualified"]


def test_run_binds_each_tally_to_the_receipts_own_prompt(
    pilot, tmp_path, monkeypatch, capsys
):
    # The fresh turn's prompt id changes after settlement; its counters and
    # lineage stay, so only the prompt binding can tell.
    monkeypatch.setenv("FAKE_REKEY_FIRST_PROMPT", "1")
    run = _setup(tmp_path, monkeypatch, "FAKE_REKEY_FIRST_PROMPT")

    assert pilot.main(["run", *run]) == 4
    live = json.loads(capsys.readouterr().out)
    assert not live["qualified"]
    assert not live["tally_matches"]
    assert not live["evidence_reproduces_receipts"]


def _usage(read=2, output=4, write_1h=3, thinking=0):
    return {
        "input_tokens": 1,
        "cache_read_input_tokens": read,
        "cache_creation_input_tokens": write_1h,
        "cache_creation": {
            "ephemeral_5m_input_tokens": 0,
            "ephemeral_1h_input_tokens": write_1h,
        },
        "output_tokens": output,
        "output_tokens_details": {"thinking_tokens": thinking},
    }


def _row(uuid, parent, **extra):
    return json.dumps({"uuid": uuid, "parentUuid": parent, **extra}).encode()


def _assistant(uuid, parent, request, usage, stop="end_turn", **extra):
    message = {"usage": usage, "stop_reason": stop}
    return _row(
        uuid, parent, type="assistant", requestId=request, message=message, **extra
    )


def test_tally_attributes_requests_to_their_opening_prompt(pilot):
    evidence = b"\n".join(
        [
            _row("a", None, type="user", turnPromptId="p1"),
            _assistant("b", "a", "r1", _usage(), stop="tool_use"),
            _row("c", "b", type="user", turnPromptId=None),
            _assistant("d", "c", "r2", _usage(output=1), stop=None),
            _assistant("e", "d", "r2", _usage(thinking=2)),
            _row("f", "e", type="user", turnPromptId="p2"),
            _assistant("g", "f", "r3", _usage()),
            _assistant("h", "g", "r4", _usage(read=50), isSidechain=True),
        ]
    )

    first, second = pilot._tally(evidence)
    assert first["tokens"] == {
        "input_tokens": 6,
        "cached_input_tokens": 4,
        "cache_write_5m_tokens": 0,
        "cache_write_1h_tokens": 6,
        "output_tokens": 8,
        "reasoning_output_tokens": 2,
        "total_tokens": 20,
    }
    assert len(first["requests"]) == 2
    assert second["tokens"]["total_tokens"] == 10
    assert len(second["requests"]) == 1


def test_tally_keeps_the_terminal_snapshot_over_a_later_interim_row(pilot):
    no_usage = json.dumps(
        {
            "uuid": "e",
            "parentUuid": "d",
            "type": "assistant",
            "requestId": "r1",
            "message": {"stop_reason": None},
        }
    ).encode()
    evidence = b"\n".join(
        [
            _row("a", None, type="user", turnPromptId="p1"),
            _assistant("b", "a", "r1", _usage()),
            _assistant("c", "b", "r1", _usage(read=900), stop=None),
            _assistant("d", "c", "r1", _usage()),
            no_usage,
        ]
    )

    (tally,) = pilot._tally(evidence)
    assert tally["tokens"]["cached_input_tokens"] == 2


@pytest.mark.parametrize(
    ("rows", "message"),
    [
        (
            [
                _assistant("b", "a", "r1", _usage()),
                _assistant("c", "b", "r1", _usage(read=9)),
            ],
            "conflicting terminal",
        ),
        ([_assistant("b", "a", "r1", _usage(), stop=None)], "no terminal"),
        (
            [
                _assistant("b", "a", "r1", _usage()),
                _row("c", "b", type="user", turnPromptId="p2"),
                _assistant("d", "c", "r1", _usage()),
            ],
            "two prompts",
        ),
    ],
    ids=["conflicting-terminal", "no-terminal", "two-prompts"],
)
def test_tally_refuses_ambiguous_request_evidence(pilot, rows, message):
    evidence = b"\n".join([_row("a", None, type="user", turnPromptId="p1"), *rows])

    with pytest.raises(SystemExit, match=message):
        pilot._tally(evidence)


def test_every_counter_and_rate_input_must_match(pilot):
    vector = _vector(1000, 5, 1208)
    tally = {"requests": [vector], "tokens": vector}
    receipt = {"tokens": dict(vector), "rate_inputs": [dict(vector)]}
    assert pilot._matches(receipt, tally)

    # Total and output stay the same while another counter moves.
    shifted = {**vector, "cached_input_tokens": 999, "input_tokens": 1002}
    assert not pilot._matches({**receipt, "tokens": shifted}, tally)
    assert not pilot._matches({**receipt, "rate_inputs": [shifted]}, tally)
    assert not pilot._matches({**receipt, "rate_inputs": [vector, vector]}, tally)
