"""Qualify one supervised Claude Code foreground Agent parent and child (#467).

``run`` enrolls a parent and its child at dispatch, launches one headless
parent turn that invokes one foreground Agent, settles both from exact native
evidence, and prints a sanitized summary. ``recover`` switches the active story,
reopens the store in a fresh process and replays both settlements. Publish the
resulting receipts with the existing ``session-publish`` command.

Raw transcripts are read in place from the Claude projects root and never
copied or printed.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from hashlib import sha256
from pathlib import Path
from uuid import UUID, uuid4

from aitm_usage.effort.adapters.claude import ClaudeAdapter
from aitm_usage.effort.capture import CaptureLimits, HarnessCommand
from aitm_usage.effort.receipts import Role, UsageScope
from aitm_usage.effort.session import SessionStore
from aitm_usage.effort.session_claude_child import (
    expect_claude_child,
    settle_claude_child,
)

_PROMPT = (
    "Use the Agent tool exactly once, in the foreground, with the general-purpose "
    "subagent, asking it to read fixture.txt and return only its second word. "
    "After it returns, reply with that word and nothing else."
)
_PARENT_LAUNCH = "claude-agent-pilot-parent"
_CHILD_LAUNCH = "claude-agent-pilot-child"


class _Transcripts:
    """Resolve the one parent transcript and its children for an exact session."""

    def __init__(self, root: Path, session: str) -> None:
        matches = sorted(root.glob(f"*/{session}.jsonl"))
        if len(matches) != 1:
            raise SystemExit(f"expected one parent transcript, found {len(matches)}")
        self.parent = matches[0]
        self.children = self.parent.with_suffix("") / "subagents"

    def open_parent(self, _session: str):
        return self.parent.open("rb")

    def open_child(self, _session: str, agent: str):
        return (self.children / f"agent-{agent}.jsonl").open("rb")

    def parent_bytes(self) -> bytes:
        return self.parent.read_bytes()


def _workdir(path: Path) -> Path:
    return path.resolve(strict=True)


def _store(args) -> SessionStore:
    return SessionStore(args.database, args.project)


def _adapter(store, args, attempt, transcripts) -> ClaudeAdapter:
    return ClaudeAdapter(
        store.expected(args.pilot_session, attempt).enrollment,
        store.reference("claude-account", args.account_label),
        store.reference,
        args.claude_session,
        open_transcript=transcripts.open_parent if transcripts else None,
        open_child=transcripts.open_child if transcripts else None,
        max_bytes=8 << 20,
        scope=UsageScope.BOUNDED,
    )


def _summary(store, args) -> dict:
    receipts = store.public_receipts(args.pilot_session)
    published = [json.loads(item) for item in receipts]
    return {
        "status": {
            {args.parent: "parent", args.child: "child"}.get(k, "other"): v
            for k, v in store.status(args.pilot_session).items()
        },
        "receipts_sha256": sha256(b"".join(receipts)).hexdigest(),
        "receipts": [
            {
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
        ],
        "story_total_tokens": sum(i["tokens"]["total_tokens"] for i in published),
    }


def run(args) -> int:
    store = _store(args)
    store.select(args.pilot_session, args.story, args.remote, epic=args.epic)
    launch = store.reference("launch", _PARENT_LAUNCH)
    store.expect(args.pilot_session, args.parent, Role.ORCHESTRATOR, launch)
    expect_claude_child(
        store, args.pilot_session, args.child, args.parent, _CHILD_LAUNCH
    )
    command = HarnessCommand(
        (
            str(args.claude),
            "-p",
            "--output-format",
            "stream-json",
            "--verbose",
            "--session-id",
            args.claude_session,
            "--model",
            args.model,
            "--strict-mcp-config",
            "--mcp-config",
            '{"mcpServers":{}}',
            "--allowedTools",
            "Agent",
            "Read",
            "--",
            _PROMPT,
        ),
        _workdir(args.workdir),
        frozenset(args.inherit_env),
    )
    # The transcripts only exist after launch; resolve them lazily.
    holder: dict[str, _Transcripts] = {}

    def lazy(kind):
        def opener(*key):
            if "t" not in holder:
                holder["t"] = _Transcripts(args.projects_root, args.claude_session)
            return getattr(holder["t"], kind)(*key)

        return opener

    parent = ClaudeAdapter(
        store.expected(args.pilot_session, args.parent).enrollment,
        store.reference("claude-account", args.account_label),
        store.reference,
        args.claude_session,
        open_transcript=lazy("open_parent"),
        open_child=lazy("open_child"),
        max_bytes=8 << 20,
        scope=UsageScope.BOUNDED,
    )
    result = asyncio.run(
        store.run_owned(
            args.pilot_session,
            args.parent,
            launch,
            parent,
            command,
            CaptureLimits(timeout_seconds=args.timeout, stdout_bytes=8 << 20),
        )
    )
    observation = result.observation
    print(
        json.dumps(
            {
                "process": result.process.state.value,
                "returncode": result.process.returncode,
                "parent_gap": None
                if observation.gap is None
                else observation.gap.value,
            }
        ),
        file=sys.stderr,
    )
    if observation.receipt is None:
        return 3
    transcripts = _Transcripts(args.projects_root, args.claude_session)
    code = settle_claude_child(
        store,
        args.pilot_session,
        args.child,
        _CHILD_LAUNCH,
        _adapter(store, args, args.child, transcripts),
        transcripts.parent_bytes(),
    )
    print(json.dumps({"child": code, **_summary(store, args)}, indent=2))
    return code


def recover(args) -> int:
    before = _store(args)
    before.select(
        args.pilot_session, args.switch_story, before.remote(), epic=args.epic
    )
    store = _store(args)  # a separate store, as a fresh process would open
    transcripts = _Transcripts(args.projects_root, args.claude_session)
    evidence = transcripts.parent_bytes()
    first = store.public_receipts(args.pilot_session)
    store.recover(
        args.pilot_session,
        args.parent,
        _adapter(store, args, args.parent, transcripts),
        evidence,
    )
    code = settle_claude_child(
        store,
        args.pilot_session,
        args.child,
        _CHILD_LAUNCH,
        _adapter(store, args, args.child, transcripts),
        evidence,
    )
    summary = _summary(store, args)
    summary["replay_unchanged"] = store.public_receipts(args.pilot_session) == first
    print(json.dumps({"child": code, **summary}, indent=2))
    return code


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("run", "recover"))
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--project", type=UUID, required=True)
    parser.add_argument("--pilot-session", type=UUID, required=True)
    parser.add_argument("--parent", type=UUID, required=True)
    parser.add_argument("--child", type=UUID, required=True)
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
    if args.command == "run":
        if None in (args.story, args.remote, args.claude, args.workdir):
            parser.error("run needs --story, --remote, --claude and --workdir")
        return run(args)
    if args.switch_story is None:
        parser.error("recover needs --switch-story")
    return recover(args)


if __name__ == "__main__":
    raise SystemExit(main())
