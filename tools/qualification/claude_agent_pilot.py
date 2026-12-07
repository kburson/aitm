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
import os
import stat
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
    recover_claude_parent,
    settle_claude_child,
)
from aitm_usage.effort.store import Disposition

_PROMPT = (
    "Use the Agent tool exactly once, in the foreground, with the general-purpose "
    "subagent, asking it to read fixture.txt and return only its second word. "
    "After it returns, reply with that word and nothing else."
)
_PARENT_LAUNCH = "claude-agent-pilot-parent"
_CHILD_LAUNCH = "claude-agent-pilot-child"


_MAX_BYTES = 8 << 20


class _Transcripts:
    """Resolve the one parent transcript and its child under a pinned root.

    The root is opened once, and discovery and every later open go through
    that one descriptor. Every directory and file below it is opened without
    following symbolic links, a leaf open never blocks on a special file, its
    kind is checked on the opened descriptor, and it is read within the
    adapter's byte limit.
    """

    @staticmethod
    def pin(root: Path) -> int:
        """Open the absolute root from "/" one no-follow component at a time.

        The caller pins the root before dispatch, so a root that cannot be
        opened this way never consumes the one-shot launch.
        """
        directory = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
        for part in root.parts[1:]:
            try:
                inner = os.open(
                    part,
                    os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                    dir_fd=directory,
                )
            finally:
                os.close(directory)
            directory = inner
        return directory

    def __init__(self, root: int, session: str) -> None:
        self.session = session
        self.root = os.dup(root)
        matches = []
        with os.scandir(self.root) as entries:
            for entry in entries:
                if not entry.is_dir(follow_symlinks=False):
                    continue
                try:
                    os.stat(
                        f"{entry.name}/{session}.jsonl",
                        dir_fd=self.root,
                        follow_symlinks=False,
                    )
                except FileNotFoundError:
                    continue
                matches.append(entry.name)
        if len(matches) != 1:
            os.close(self.root)
            raise SystemExit(f"expected one parent transcript, found {len(matches)}")
        self.project = matches[0]

    def _open(self, *parts: str):
        directory = os.dup(self.root)
        try:
            for part in parts[:-1]:
                inner = os.open(
                    part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory
                )
                os.close(directory)
                directory = inner
            descriptor = os.open(
                parts[-1],
                os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                dir_fd=directory,
            )
        finally:
            os.close(directory)
        if not stat.S_ISREG(os.fstat(descriptor).st_mode):
            os.close(descriptor)
            raise OSError("expected a regular transcript file")
        os.set_blocking(descriptor, True)
        return os.fdopen(descriptor, "rb")

    def open_parent(self, _session: str):
        return self._open(self.project, f"{self.session}.jsonl")

    def open_child(self, _session: str, agent: str):
        return self._open(
            self.project, self.session, "subagents", f"agent-{agent}.jsonl"
        )

    def parent_bytes(self) -> bytes:
        with self.open_parent(self.session) as stream:
            data = stream.read(_MAX_BYTES + 1)
        if len(data) > _MAX_BYTES:
            raise SystemExit("parent transcript exceeds the evidence limit")
        return data


def _workdir(path: Path) -> Path:
    return path.resolve(strict=True)


def _root(path: Path) -> Path:
    # Use the root as given: the descriptor opens it no-follow, so a symbolic
    # link there is refused rather than resolved.
    if not path.is_absolute():
        raise SystemExit("--projects-root must be an absolute path")
    return path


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
        max_bytes=_MAX_BYTES,
        scope=UsageScope.BOUNDED,
    )


def _effective(published: list[dict]) -> list[dict]:
    latest: dict[str, dict] = {}
    for item in published:
        if (
            item["revision"]
            >= latest.get(item["identity"], {"revision": 0})["revision"]
        ):
            latest[item["identity"]] = item
    return list(latest.values())


def _qualified(store, args, effective: list[dict]) -> bool:
    """Both receipts are complete, completed and on the parent's dispatch story.

    The story's own coverage view must also see both attempts as observed, so
    a disputed revision never passes.
    """
    story = store.expected(args.pilot_session, args.parent).enrollment.story
    roles = sorted((item["role"], item["surface"]) for item in effective)
    states, _ = store.coverage_snapshot([args.pilot_session], story)
    return (
        roles == [("orchestrator", "print"), ("worker", "agent")]
        and all(item["story"] == story for item in effective)
        and all(item["coverage"] == "complete" for item in effective)
        and all(item["outcome"] == "completed" for item in effective)
        and set(store.status(args.pilot_session).values()) == {"observed"}
        and states == {args.parent: "observed", args.child: "observed"}
    )


def _summary(store, args) -> dict:
    receipts = store.public_receipts(args.pilot_session)
    published = [json.loads(item) for item in receipts]
    effective = _effective(published)
    return {
        "qualified": _qualified(store, args, effective),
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
        "story_total_tokens": sum(i["tokens"]["total_tokens"] for i in effective),
    }


def run(args) -> int:
    # Pin the projects root before anything is enrolled or dispatched.
    pinned = _Transcripts.pin(_root(args.projects_root))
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
                holder["t"] = _Transcripts(pinned, args.claude_session)
            return getattr(holder["t"], kind)(*key)

        return opener

    parent = ClaudeAdapter(
        store.expected(args.pilot_session, args.parent).enrollment,
        store.reference("claude-account", args.account_label),
        store.reference,
        args.claude_session,
        open_transcript=lazy("open_parent"),
        open_child=lazy("open_child"),
        max_bytes=_MAX_BYTES,
        scope=UsageScope.BOUNDED,
    )
    result = asyncio.run(
        store.run_owned(
            args.pilot_session,
            args.parent,
            launch,
            parent,
            command,
            CaptureLimits(timeout_seconds=args.timeout, stdout_bytes=_MAX_BYTES),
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
    # Settle the child through the same pinned root the parent capture used.
    if "t" not in holder:
        holder["t"] = _Transcripts(pinned, args.claude_session)
    transcripts = holder["t"]
    child = settle_claude_child(
        store,
        args.pilot_session,
        args.child,
        _CHILD_LAUNCH,
        _adapter(store, args, args.child, transcripts),
        transcripts.parent_bytes(),
    )
    summary = _summary(store, args)
    summary["child"] = None if child is None else child.value
    # Qualified only when this settlement itself succeeded.
    summary["qualified"] = child is Disposition.INSERTED and summary["qualified"]
    print(json.dumps(summary, indent=2))
    return 0 if summary["qualified"] else 4


def recover(args) -> int:
    before = _store(args)
    dispatch = before.expected(args.pilot_session, args.parent).enrollment.story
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
    parent = recover_claude_parent(
        store,
        args.pilot_session,
        args.parent,
        _adapter(store, args, args.parent, transcripts),
        evidence,
    )
    child = settle_claude_child(
        store,
        args.pilot_session,
        args.child,
        _CHILD_LAUNCH,
        _adapter(store, args, args.child, transcripts),
        evidence,
    )
    summary = _summary(store, args)
    summary["parent"] = None if parent is None else parent.value
    summary["child"] = None if child is None else child.value
    summary["replay_unchanged"] = store.public_receipts(args.pilot_session) == first
    # Qualified only when both replays themselves succeeded unchanged.
    summary["qualified"] = (
        child is Disposition.REPLAYED
        and parent is Disposition.REPLAYED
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
    # Validate before anything is dispatched: a launch happens at most once.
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
