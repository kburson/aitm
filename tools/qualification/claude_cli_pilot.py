"""Qualify supervised ordinary Claude Code CLI turns on one host (#466).

``run`` enrolls a fresh and a resumed attempt at dispatch, launches one
headless print turn for each in the same native session, settles both from
exact native evidence, checks each receipt against an independent tally of
the transcript, and prints a sanitized summary. ``recover`` switches the
active story, reopens the store as a fresh process would and replays both
settlements. Publish the receipts with the existing ``session-publish``
command.

Raw transcripts are read in place from the Claude projects root and never
copied or printed. The summary names the host tuple the run exercised.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import platform
import sys
from hashlib import sha256
from pathlib import Path
from uuid import UUID, uuid4

from aitm_usage.effort.adapters.claude import ClaudeAdapter
from aitm_usage.effort.capture import CaptureLimits, HarnessCommand
from aitm_usage.effort.receipts import Role, UsageScope
from aitm_usage.effort.session import _MODELS, RateEvidence, SessionStore
from aitm_usage.effort.store import Disposition
from claude_agent_pilot import _MAX_BYTES, _Transcripts, _root, _workdir

_FRESH_PROMPT = "Read fixture.txt and reply with only its second word."
_RESUME_PROMPT = "Read fixture.txt again and reply with only its third word."
_FRESH_LAUNCH = "claude-cli-pilot-fresh"
_RESUME_LAUNCH = "claude-cli-pilot-resume"
_CASES = ("fresh", "resume")
_ORDER = {case: index for index, case in enumerate(_CASES)}


def _host() -> dict:
    """The host tuple this process ran on, without names or paths."""
    release = {}
    try:
        release = platform.freedesktop_os_release()
    except OSError:
        pass
    return {
        "system": platform.system(),
        "machine": platform.machine(),
        "distro": release.get("PRETTY_NAME"),
    }


def _store(args) -> SessionStore:
    return SessionStore(args.database, args.project)


def _attempts(args) -> dict[str, UUID]:
    return {"fresh": args.fresh, "resume": args.resume}


def _adapter(store, args, attempt, transcripts) -> ClaudeAdapter:
    return ClaudeAdapter(
        store.expected(args.pilot_session, attempt).enrollment,
        store.reference("claude-account", args.account_label),
        store.reference,
        args.claude_session,
        open_transcript=transcripts,
        max_bytes=_MAX_BYTES,
        scope=UsageScope.BOUNDED,
    )


def _tally(evidence: bytes) -> list[dict]:
    """Count each prompt's own requests straight from the transcript.

    This is deliberately independent of the adapter: walk each main-thread
    assistant row up its parentUuid chain to the user row that opened its
    turn (the one carrying turnPromptId), keep the last row of each distinct
    request, and return one entry per prompt in transcript order.
    """
    rows = {}
    order = []
    for line in evidence.splitlines():
        if line.strip():
            row = json.loads(line)
            if isinstance(row.get("uuid"), str) and not row.get("isSidechain"):
                rows[row["uuid"]] = row
                order.append(row)
    prompts: dict[str, dict[str, dict]] = {}
    for row in order:
        if row.get("type") == "user" and isinstance(row.get("turnPromptId"), str):
            prompts.setdefault(row["turnPromptId"], {})
        if row.get("type") != "assistant" or not isinstance(row.get("requestId"), str):
            continue
        node, seen = row, set()
        while node is not None and not isinstance(node.get("turnPromptId"), str):
            if node["uuid"] in seen:
                raise SystemExit("transcript parent chain loops")
            seen.add(node["uuid"])
            node = rows.get(node.get("parentUuid"))
        if node is None:
            raise SystemExit("assistant row outside any prompt")
        prompts.setdefault(node["turnPromptId"], {})[row["requestId"]] = row["message"][
            "usage"
        ]
    tallies = []
    for requests in prompts.values():
        if not requests:
            continue
        totals = {"requests": len(requests), "total_tokens": 0, "output_tokens": 0}
        for usage in requests.values():
            totals["output_tokens"] += usage["output_tokens"]
            totals["total_tokens"] += (
                usage["input_tokens"]
                + usage["cache_read_input_tokens"]
                + usage["cache_creation_input_tokens"]
                + usage["output_tokens"]
            )
        tallies.append(totals)
    return tallies


def _effective(published: list[dict]) -> dict[str, dict]:
    latest: dict[str, dict] = {}
    for item in published:
        if (
            item["revision"]
            >= latest.get(item["identity"], {"revision": 0})["revision"]
        ):
            latest[item["identity"]] = item
    return latest


def _summary(store, args, evidence: bytes | None) -> dict:
    receipts = store.public_receipts(args.pilot_session)
    published = [json.loads(item) for item in receipts]
    effective = list(_effective(published).values())
    attempts = _attempts(args)
    names = {store.public_attempt(v): k for k, v in attempts.items()}
    story = store.expected(args.pilot_session, args.fresh).enrollment.story
    states, _ = store.coverage_snapshot([args.pilot_session], story)
    tally = _tally(evidence) if evidence is not None else None
    by_case = {names.get(item["attempt"], "other"): item for item in effective}
    matches = (
        tally is not None
        and [
            {
                "requests": len(by_case[c]["rate_inputs"] or ()),
                "total_tokens": by_case[c]["tokens"]["total_tokens"],
                "output_tokens": by_case[c]["tokens"]["output_tokens"],
            }
            for c in _CASES
            if c in by_case
        ]
        == tally
    )
    qualified = (
        sorted(by_case) == sorted(_CASES)
        and all(item["story"] == story for item in effective)
        and all(item["surface"] == "print" for item in effective)
        and all(item["coverage"] == "complete" for item in effective)
        and all(item["outcome"] == "completed" for item in effective)
        and set(store.status(args.pilot_session).values()) == {"observed"}
        and states == {a: "observed" for a in attempts.values()}
        and bool(matches)
    )
    return {
        "qualified": qualified,
        "host": _host(),
        "status": {
            {v: k for k, v in attempts.items()}.get(a, "other"): s
            for a, s in store.status(args.pilot_session).items()
        },
        "receipts_sha256": sha256(b"".join(receipts)).hexdigest(),
        # Store order follows opaque observation digests; report case order.
        "receipts": sorted(
            (
                {
                    "case": names.get(item["attempt"], "other"),
                    "story": item["story"],
                    "role": item["role"],
                    "surface": item["surface"],
                    "version": item["version"],
                    "coverage": item["coverage"],
                    "outcome": item["outcome"],
                    "model": item["model"],
                    "tokens": item["tokens"],
                    "revision": item["revision"],
                }
                for item in published
            ),
            key=lambda r: (_ORDER.get(r["case"], len(_ORDER)), r["revision"]),
        ),
        "transcript_tally": tally,
        "tally_matches": bool(matches),
        "story_total_tokens": sum(i["tokens"]["total_tokens"] for i in effective),
    }


def _command(args, prompt: str, resume: bool) -> HarnessCommand:
    session = (
        ("--resume", args.claude_session)
        if resume
        else ("--session-id", args.claude_session)
    )
    return HarnessCommand(
        (
            str(args.claude),
            "-p",
            "--output-format",
            "stream-json",
            "--verbose",
            *session,
            "--model",
            args.model,
            "--strict-mcp-config",
            "--mcp-config",
            '{"mcpServers":{}}',
            "--allowedTools",
            "Read",
            "--",
            prompt,
        ),
        _workdir(args.workdir),
        frozenset(args.inherit_env),
    )


def run(args) -> int:
    pinned = _Transcripts.pin(_root(args.projects_root))
    store = _store(args)
    store.select(args.pilot_session, args.story, args.remote, epic=args.epic)
    launches = {
        "fresh": store.reference("launch", _FRESH_LAUNCH),
        "resume": store.reference("launch", _RESUME_LAUNCH),
    }
    attempts = _attempts(args)
    for case in _CASES:
        store.expect(args.pilot_session, attempts[case], Role.WORKER, launches[case])
    holder: dict[str, _Transcripts] = {}

    def transcripts() -> _Transcripts:
        # The transcript only exists after the first launch.
        if "t" not in holder:
            holder["t"] = _Transcripts(pinned, args.claude_session)
        return holder["t"]

    def opener(session: str):
        return transcripts().open_parent(session)

    processes = {}
    for case, prompt in (("fresh", _FRESH_PROMPT), ("resume", _RESUME_PROMPT)):
        result = asyncio.run(
            store.run_owned(
                args.pilot_session,
                attempts[case],
                launches[case],
                _adapter(store, args, attempts[case], opener),
                _command(args, prompt, case == "resume"),
                CaptureLimits(timeout_seconds=args.timeout, stdout_bytes=_MAX_BYTES),
            )
        )
        gap = result.observation.gap
        processes[case] = {
            "process": result.process.state.value,
            "returncode": result.process.returncode,
            "gap": None if gap is None else gap.value,
        }
        if result.observation.receipt is None:
            print(json.dumps(processes), file=sys.stderr)
            return 3
    summary = _summary(store, args, transcripts().parent_bytes())
    summary["processes"] = processes
    print(json.dumps(summary, indent=2))
    return 0 if summary["qualified"] else 4


def recover(args) -> int:
    before = _store(args)
    dispatch = before.expected(args.pilot_session, args.fresh).enrollment.story
    if args.switch_story == dispatch:
        raise SystemExit("--switch-story must differ from the dispatch story")
    before.select(
        args.pilot_session, args.switch_story, before.remote(), epic=args.epic
    )
    store = _store(args)  # a separate store, as a fresh process would open
    transcripts = _Transcripts(
        _Transcripts.pin(_root(args.projects_root)), args.claude_session
    )
    evidence = transcripts.parent_bytes()
    first = store.public_receipts(args.pilot_session)
    replays = {}
    for case, attempt in _attempts(args).items():
        observation = store.recover(
            args.pilot_session,
            attempt,
            _adapter(store, args, attempt, transcripts.open_parent),
            evidence,
        )
        receipt = observation.receipt
        if receipt is None:
            replays[case] = None if observation.gap is None else observation.gap.value
            continue
        rates = None
        if observation.model in _MODELS["claude"]:
            rates = RateEvidence(observation.model, observation.request_usage)
        # Offering the recovered receipt again must be an exact replay.
        replays[case] = store.accept(args.pilot_session, receipt, rates).value
    summary = _summary(store, args, evidence)
    summary["replays"] = replays
    summary["replay_unchanged"] = store.public_receipts(args.pilot_session) == first
    summary["qualified"] = (
        all(v == Disposition.REPLAYED.value for v in replays.values())
        and summary["replay_unchanged"]
        and summary["qualified"]
    )
    print(json.dumps(summary, indent=2))
    return 0 if summary["qualified"] else 4


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("run", "recover"))
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--project", type=UUID, required=True)
    parser.add_argument("--pilot-session", type=UUID, required=True)
    parser.add_argument("--fresh", type=UUID, required=True)
    parser.add_argument("--resume", type=UUID, required=True)
    parser.add_argument("--claude-session", default=str(uuid4()))
    parser.add_argument(
        "--projects-root", type=Path, default=Path.home() / ".claude/projects"
    )
    parser.add_argument("--account-label", default="owner")
    parser.add_argument("--epic", type=int)
    parser.add_argument("--story", type=int)
    parser.add_argument("--switch-story", type=int)
    parser.add_argument("--remote")
    parser.add_argument("--claude", type=Path)
    parser.add_argument("--workdir", type=Path)
    parser.add_argument("--model", default="claude-sonnet-5-5")
    parser.add_argument("--timeout", type=float, default=300)
    parser.add_argument("--inherit-env", action="append", default=["HOME", "USER"])
    args = parser.parse_args(argv)
    args.claude_session = str(UUID(args.claude_session))
    if args.fresh == args.resume:
        parser.error("--fresh and --resume must be distinct attempts")
    if not args.projects_root.is_absolute():
        parser.error("--projects-root must be an absolute path")
    if args.command == "run":
        if None in (args.story, args.remote, args.claude, args.workdir):
            parser.error("run needs --story, --remote, --claude and --workdir")
        return run(args)
    if args.switch_story is None:
        parser.error("recover needs --switch-story")
    return recover(args)


if __name__ == "__main__":
    raise SystemExit(main())
