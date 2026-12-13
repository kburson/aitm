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
import io
import json
import platform
import sys
from hashlib import sha256
from pathlib import Path
from uuid import UUID, uuid4

from aitm_usage.effort.adapters.claude import ClaudeAdapter
from aitm_usage.effort.capture import CaptureLimits, HarnessCommand
from aitm_usage.effort.capture import recover as recover_turn
from aitm_usage.effort.receipts import Role, UsageScope
from aitm_usage.effort.session import RateEvidence, RateEvidenceV2, SessionStore
from aitm_usage.types import _decode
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


_FIELDS = (
    "input_tokens",
    "cached_input_tokens",
    "cache_write_5m_tokens",
    "cache_write_1h_tokens",
    "output_tokens",
    "reasoning_output_tokens",
    "total_tokens",
)


def _vector(usage: dict) -> dict:
    """Convert one native request usage to the full receipt token vector.

    Written from the 2.1.331 transcript fields, not from the adapter: input
    counts uncached plus cache-read tokens, the two cache-write tiers must
    add up to the reported cache creation, and thinking is part of output.
    """
    cache = usage.get("cache_creation") or {}
    write_5m = cache.get("ephemeral_5m_input_tokens", 0)
    write_1h = cache.get("ephemeral_1h_input_tokens", 0)
    if write_5m + write_1h != usage["cache_creation_input_tokens"]:
        raise SystemExit("cache-write tiers disagree with cache creation")
    read = usage["cache_read_input_tokens"]
    output = usage["output_tokens"]
    thinking = (usage.get("output_tokens_details") or {}).get("thinking_tokens", 0)
    if thinking > output:
        raise SystemExit("thinking exceeds output")
    vector = {
        "input_tokens": usage["input_tokens"] + read,
        "cached_input_tokens": read,
        "cache_write_5m_tokens": write_5m,
        "cache_write_1h_tokens": write_1h,
        "output_tokens": output,
        "reasoning_output_tokens": thinking,
    }
    vector["total_tokens"] = (
        vector["input_tokens"] + write_5m + write_1h + vector["output_tokens"]
    )
    return vector


def _tally(evidence: bytes) -> list[dict]:
    """Count each prompt's own requests straight from the transcript.

    This is deliberately independent of the adapter: walk each main-thread
    assistant row up its parentUuid chain to the user row that opened its
    turn (the one carrying turnPromptId). Each request counts its terminal
    snapshot (non-null stop_reason); a later interim snapshot is ignored, a
    second terminal snapshot must agree, and a request without one, or one
    claimed by two prompts, refuses the tally. Returns one entry per prompt
    in transcript order, with the per-request vectors and their sum.
    """
    rows = {}
    order = []
    for line in evidence.splitlines():
        if line.strip():
            row = json.loads(line)
            if isinstance(row.get("uuid"), str) and not row.get("isSidechain"):
                rows[row["uuid"]] = row
                order.append(row)
    prompts: dict[str, dict[str, dict | None]] = {}
    owners: dict[str, str] = {}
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
        prompt, request = node["turnPromptId"], row["requestId"]
        if owners.setdefault(request, prompt) != prompt:
            raise SystemExit("one request is claimed by two prompts")
        requests = prompts.setdefault(prompt, {})
        requests.setdefault(request, None)
        message = row["message"]
        if message.get("stop_reason") is None:
            # An interim snapshot never counts, so its usage is not read.
            continue
        vector = _vector(message["usage"])
        if requests[request] is not None and requests[request] != vector:
            raise SystemExit("conflicting terminal snapshots for one request")
        requests[request] = vector
    tallies = []
    for prompt, requests in prompts.items():
        if not requests:
            continue
        if any(vector is None for vector in requests.values()):
            raise SystemExit("a request has no terminal snapshot")
        vectors = list(requests.values())
        tallies.append(
            {
                "prompt": prompt,
                "requests": vectors,
                "tokens": {f: sum(v[f] for v in vectors) for f in _FIELDS},
            }
        )
    return tallies


def _canonical(vectors) -> list[str]:
    return sorted(
        json.dumps({f: v.get(f) for f in _FIELDS}, sort_keys=True)
        for v in vectors or ()
    )


def _matches(receipt: dict, tally: dict) -> bool:
    """Every token counter, and every per-request rate input, agrees."""
    return {f: receipt["tokens"].get(f) for f in _FIELDS} == tally[
        "tokens"
    ] and _canonical(receipt["rate_inputs"]) == _canonical(tally["requests"])


def _effective(published: list[dict]) -> dict[str, dict]:
    latest: dict[str, dict] = {}
    for item in published:
        if (
            item["revision"]
            >= latest.get(item["identity"], {"revision": 0})["revision"]
        ):
            latest[item["identity"]] = item
    return latest


def _bound_tallies(store, args, attempt: UUID, tally: list[dict]) -> list[dict]:
    """The tallies whose prompt is the native turn this attempt is bound to."""
    native = store.expected(args.pilot_session, attempt).native
    if native is None:
        return []
    adapter = _adapter(store, args, attempt, None)
    found = []
    for entry in tally:
        try:
            canonical = str(UUID(entry["prompt"])) == entry["prompt"]
        except ValueError:
            canonical = False
        if canonical and (
            adapter.native_turn(entry["prompt"], surface=native.surface) == native
        ):
            found.append(entry)
    return found


def _reproduces(store, args, attempt: UUID, evidence: bytes) -> bool:
    """The final pinned bytes alone reproduce the settled receipt digest.

    This reads the transcript through the shipped recovery without touching
    the ledger.
    """
    expected = store.expected(args.pilot_session, attempt)
    if expected.native is None:
        return False
    observation = recover_turn(
        _adapter(store, args, attempt, lambda _session: io.BytesIO(evidence)),
        enrollment=expected.enrollment,
        expected_turn=expected.native,
        evidence=io.BytesIO(evidence),
        max_bytes=max(len(evidence), 1),
    )
    receipt = observation.receipt
    return receipt is not None and receipt.digest == _settled(store, attempt)["digest"]


def _summary(store, args, story: int, evidence: bytes) -> dict:
    receipts = store.public_receipts(args.pilot_session)
    published = [json.loads(item) for item in receipts]
    effective = list(_effective(published).values())
    attempts = _attempts(args)
    names = {store.public_attempt(v): k for k, v in attempts.items()}
    states, _ = store.coverage_snapshot([args.pilot_session], story)
    tally = _tally(evidence)
    by_case = {names.get(item["attempt"], "other"): item for item in effective}
    # Pair each receipt with the tally of the very prompt its attempt is
    # bound to, never by transcript position.
    bound = {c: _bound_tallies(store, args, attempts[c], tally) for c in _CASES}
    matches = (
        sorted(by_case) == sorted(_CASES)
        and len(effective) == len(_CASES)
        and len(tally) == len(_CASES)
        and all(len(bound[c]) == 1 for c in _CASES)
        and all(_matches(by_case[c], bound[c][0]) for c in _CASES)
    )
    reproducible = all(_reproduces(store, args, attempts[c], evidence) for c in _CASES)
    qualified = (
        matches
        and reproducible
        and all(item["story"] == story for item in effective)
        and all(item["surface"] == "print" for item in effective)
        and all(item["coverage"] == "complete" for item in effective)
        and all(item["outcome"] == "completed" for item in effective)
        and set(store.status(args.pilot_session).values()) == {"observed"}
        and states == {a: "observed" for a in attempts.values()}
    )
    return {
        "qualified": qualified,
        "host": _host(),
        "story": story,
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
                    "requests": len(item["rate_inputs"] or ()),
                    "revision": item["revision"],
                }
                for item in published
            ),
            key=lambda r: (_ORDER.get(r["case"], len(_ORDER)), r["revision"]),
        ),
        "transcript_tally": [
            {"requests": len(t["requests"]), "tokens": t["tokens"]}
            for c in _CASES
            for t in bound[c]
        ],
        "tally_matches": matches,
        "evidence_reproduces_receipts": reproducible,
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
    # An attempt enrolled earlier keeps its own story; refuse to launch unless
    # both are on the story this run was asked to qualify.
    _require_dispatch(store, args, args.story)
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
    summary = _summary(store, args, args.story, transcripts().parent_bytes())
    summary["processes"] = processes
    print(json.dumps(summary, indent=2))
    return 0 if summary["qualified"] else 4


def _require_dispatch(store, args, story: int) -> None:
    """Each attempt is enrolled on the given story with its own case's launch.

    The launch reference is what tells the fresh attempt from the resumed
    one, so swapped --fresh and --resume arguments are refused.
    """
    launches = {"fresh": _FRESH_LAUNCH, "resume": _RESUME_LAUNCH}
    for case, attempt in _attempts(args).items():
        expected = store.expected(args.pilot_session, attempt)
        if expected.enrollment.story != story:
            raise SystemExit("an attempt is enrolled on a different story")
        if expected.launch != store.reference("launch", launches[case]):
            raise SystemExit(f"the {case} attempt was dispatched as another case")


def _rates_match(observation, payload: str) -> bool:
    """The recovered rate evidence is present and equals the settled one."""
    settled = json.loads(payload)
    model = RateEvidenceV2 if "rate_route" in settled else RateEvidence
    stored = _decode(payload, model)
    return (
        observation.model is not None
        and bool(observation.request_usage)
        and stored.model == observation.model
        and tuple(stored.requests or ()) == tuple(observation.request_usage)
        and getattr(stored, "rate_route", None) == observation.rate_route
    )


def _settled(store, attempt: UUID) -> dict:
    """The attempt's effective revision, its rate evidence and the store's
    conflict and pending counts, read straight from the settled store."""
    with store._transaction() as db:
        rows = db.execute(
            """SELECT r.digest, r.payload FROM effective e
               JOIN revisions r USING (observation, revision) WHERE e.attempt=?""",
            (str(attempt),),
        ).fetchall()
        if len(rows) != 1:
            raise SystemExit("attempt has no single effective revision")
        digest, payload = rows[0]
        rate = db.execute(
            "SELECT payload FROM session_rate_evidence WHERE digest=?", (digest,)
        ).fetchall()
        return {
            "digest": digest,
            "payload": payload,
            "rates": rate,
            "conflicts": db.execute("SELECT count(*) FROM conflicts").fetchone()[0],
            "pending": db.execute("SELECT count(*) FROM pending").fetchone()[0],
        }


def recover(args) -> int:
    before = _store(args)
    _require_dispatch(before, args, args.story)
    if args.switch_story == args.story:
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
        settled = _settled(store, attempt)
        # The shipped recovery settles the receipt itself; it refuses rate
        # evidence that differs from the settled revision's.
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
        # An exact replay is the settled revision itself, and recovery left
        # the revision, its rate evidence, conflicts and pending untouched.
        exact = (
            len(settled["rates"]) == 1
            and _rates_match(observation, settled["rates"][0][0])
            and receipt.digest == settled["digest"]
            and receipt.to_json() == settled["payload"]
            and _settled(store, attempt) == settled
        )
        replays[case] = "replayed" if exact else "changed"
    summary = _summary(store, args, args.story, evidence)
    summary["replays"] = replays
    summary["replay_unchanged"] = store.public_receipts(args.pilot_session) == first
    summary["qualified"] = (
        all(v == "replayed" for v in replays.values())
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
    if None in (args.story, args.switch_story):
        parser.error("recover needs --story (the dispatch story) and --switch-story")
    return recover(args)


if __name__ == "__main__":
    raise SystemExit(main())
