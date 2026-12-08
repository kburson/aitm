"""Claude Code usage from a configured invocation and its exact transcript."""

import json
import re
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field, fields
from datetime import UTC, datetime
from hashlib import sha256
from typing import BinaryIO
from uuid import UUID

from ...types import Availability, SourceRef, TokenCounts, _unique_fields
from ..capture import (
    CaptureEvent,
    CaptureGap,
    ExactReference,
    Observation,
    _read_evidence,
    _validate_byte_limit,
)
from ..claude_review import CLAUDE_STANDARD_GLOBAL, OPUS_REVIEW_MODEL
from ..receipts import (
    Enrollment,
    NativeTurn,
    Outcome,
    TimeBasis,
    UsageReceipt,
    UsageScope,
)

_VERSION = "2.1.331"
_ENTRYPOINTS = {"print": "sdk-cli", "cli": "cli"}
_TERMINAL_RATE_STOPS = (
    "end_turn",
    "max_tokens",
    "stop_sequence",
    "tool_use",
    "pause_turn",
    "refusal",
    "model_context_window_exceeded",
)
_INTERRUPTION = [{"type": "text", "text": "[Request interrupted by user]"}]
_AGENT_SURFACE = "agent"
_RATE_ROUTE = {
    "speed": "standard",
    "service_tier": "standard",
    "inference_geo": "global",
}
_STARTUP_HOOKS = {("system", "hook_started"), ("system", "hook_response")}
_AFTER_RESULT = {("system", "task_summary"), *_STARTUP_HOOKS}
# A resumed, background, isolated or team Agent call is not a foreground child.
_NOT_FOREGROUND = ("resume", "isolation", "team_name")
# Malformed native shapes the checks below do not name explicitly stay gaps.
_MALFORMED = (TypeError, AttributeError, KeyError)


class _Invalid(ValueError):
    def __init__(self, gap: CaptureGap = CaptureGap.MALFORMED) -> None:
        self.gap = gap


def _object(value: object) -> dict:
    if not isinstance(value, dict):
        raise _Invalid()
    return value


def _decode(data: bytes) -> dict:
    try:
        return _object(json.loads(data, object_pairs_hook=_unique_fields))
    except (ValueError, RecursionError):
        raise _Invalid() from None


def _rows(payload: bytes) -> Iterator[tuple[bytes, dict]]:
    for line in payload.splitlines(keepends=True):
        if not line.endswith(b"\n"):
            raise _Invalid()
        yield line, _decode(line)


def _uuid(value: object) -> str:
    if not isinstance(value, str) or len(value) != 36:
        raise _Invalid()
    try:
        if str(UUID(value)) == value:
            return value
    except ValueError:
        pass
    raise _Invalid()


def _key(value: object) -> str:
    if not isinstance(value, str) or not 0 < len(value) <= 256:
        raise _Invalid()
    return value


def _agent(value: object) -> str:
    # The caller opens the child transcript by this name, so it stays a plain
    # file-name component rather than any path the evidence could steer.
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", value):
        raise _Invalid(CaptureGap.WRONG_TURN)
    return value


def _moment(value: object) -> datetime:
    if not isinstance(value, str):
        raise _Invalid()
    try:
        moment = datetime.fromisoformat(value)
        if moment.utcoffset() is not None:
            return moment.astimezone(UTC)
    except (ValueError, OverflowError):
        pass
    raise _Invalid()


def _count(value: object) -> int:
    if type(value) is not int or not 0 <= value < 2**63:
        raise _Invalid()
    return value


@dataclass(frozen=True, slots=True)
class _Usage:
    uncached: int
    read: int
    write_5m: int
    write_1h: int
    output: int
    thinking: int

    def __post_init__(self) -> None:
        _count(self.total)
        if self.thinking > self.output:
            raise _Invalid()

    @property
    def total(self) -> int:
        return self.uncached + self.read + self.write_5m + self.write_1h + self.output

    def __add__(self, other: "_Usage") -> "_Usage":
        return _Usage(
            self.uncached + other.uncached,
            self.read + other.read,
            self.write_5m + other.write_5m,
            self.write_1h + other.write_1h,
            self.output + other.output,
            self.thinking + other.thinking,
        )

    def tokens(self) -> TokenCounts:
        return TokenCounts(
            self.uncached + self.read,
            self.read,
            self.write_5m,
            self.write_1h,
            self.output,
            self.thinking,
            self.total,
        )

    @classmethod
    def from_result(cls, value: object) -> "_Usage":
        row = _object(value)
        usage = cls(
            _count(row.get("inputTokens")),
            _count(row.get("cacheReadInputTokens")),
            _count(row.get("cacheCreationEphemeral5mInputTokens")),
            _count(row.get("cacheCreationEphemeral1hInputTokens")),
            _count(row.get("outputTokens")),
            _count(row.get("thinkingTokens")),
        )
        if usage.write_5m + usage.write_1h != _count(
            row.get("cacheCreationInputTokens")
        ):
            raise _Invalid()
        return usage

    @classmethod
    def from_request(cls, value: object) -> "_Usage":
        row = _object(value)
        cache = _object(row.get("cache_creation"))
        details = _object(row.get("output_tokens_details"))
        usage = cls(
            _count(row.get("input_tokens")),
            _count(row.get("cache_read_input_tokens")),
            _count(cache.get("ephemeral_5m_input_tokens")),
            _count(cache.get("ephemeral_1h_input_tokens")),
            _count(row.get("output_tokens")),
            _count(details.get("thinking_tokens")),
        )
        if usage.write_5m + usage.write_1h != _count(
            row.get("cache_creation_input_tokens")
        ):
            raise _Invalid()
        return usage


_ZERO = _Usage(0, 0, 0, 0, 0, 0)


def _within(part: _Usage, whole: _Usage) -> bool:
    """Every counter of ``part`` is at most the same counter of ``whole``."""
    return all(
        getattr(part, name) <= getattr(whole, name)
        for name in (f.name for f in fields(_Usage))
    )


@dataclass(frozen=True, slots=True)
class _Node:
    line: bytes = field(repr=False)
    row: dict = field(repr=False)
    root: str | None


@dataclass(frozen=True, slots=True)
class _Transcript:
    nodes: dict[str, _Node] = field(repr=False)
    prompts: dict[str, str] = field(repr=False)
    # Prompts any row links to an Agent result, rooted or not.
    agent_prompts: frozenset = frozenset()
    # Every Agent result row in the file, rooted or not:
    # (agentId, owning prompt or None, completed, row position).
    claims: tuple = ()
    # The position of each prompt's last rooted row.
    ends: dict[str, int] = field(default_factory=dict, repr=False)


def _transcript(evidence: bytes, session: str) -> _Transcript:
    nodes = {}
    prompts = {}
    agent_prompts = set()
    agent_links = []
    raw_claims = []
    ends = {}
    for position, (line, row) in enumerate(_rows(evidence)):
        native_session = row.get("sessionId")
        if native_session is not None and native_session != session:
            raise _Invalid(CaptureGap.WRONG_TURN)
        details = row.get("toolUseResult")
        if isinstance(details, dict) and "agentId" in details:
            # Any field that can tie an Agent result to a turn marks it.
            agent_prompts.add(row.get("promptId"))
            links = [
                row.get(key)
                for key in ("uuid", "parentUuid", "sourceToolAssistantUUID")
            ]
            agent_links.extend(links[1:])
            raw_claims.append((details, row.get("promptId"), links, position))
        if "uuid" not in row or row.get("isSidechain") is True:
            continue
        identifier = _uuid(row.get("uuid"))
        if identifier in nodes:
            raise _Invalid(CaptureGap.WRONG_TURN)
        if native_session != session or row.get("isSidechain") is not False:
            raise _Invalid(CaptureGap.WRONG_TURN)
        parent = row.get("parentUuid")
        root = (
            nodes[parent].root if isinstance(parent, str) and parent in nodes else None
        )
        if (
            row.get("type") == "user"
            and row.get("turnPromptId") is not None
            and row.get("turnPromptId") == row.get("promptId")
        ):
            root = _uuid(row["promptId"])
            if root in prompts:
                raise _Invalid(CaptureGap.WRONG_TURN)
            prompts[root] = identifier
        nodes[identifier] = _Node(line, row, root)
        if root is not None:
            ends[root] = position
    for link in agent_links:
        if isinstance(link, str) and link in nodes:
            agent_prompts.add(nodes[link].root)
    claims = []
    for details, prompt, links, position in raw_claims:
        agent = details["agentId"]
        if not isinstance(agent, str):
            # A malformed claim names no child; the owning turn's own
            # lineage check refuses it, and it blocks no other turn.
            continue
        roots = {
            nodes[link].root
            for link in links
            if isinstance(link, str) and link in nodes
        }
        if isinstance(prompt, str) and prompt in prompts:
            roots.add(prompt)
        roots.discard(None)
        root = roots.pop() if len(roots) == 1 else None
        claims.append((agent, root, details.get("status") == "completed", position))
    return _Transcript(nodes, prompts, frozenset(agent_prompts), tuple(claims), ends)


def _linked_without_children(transcript: _Transcript, prompt: str, retained) -> bool:
    """The turn carries Agent evidence but no resolvable Agent call."""
    return (
        prompt in transcript.agent_prompts
        and not retained.children
        and not retained.unresolved_children
    )


@dataclass(frozen=True, slots=True)
class _Child:
    """One foreground Agent call and its completed parent-side result."""

    tool: str
    agent: str
    reported: _Usage | None
    line: bytes = field(repr=False)


@dataclass(frozen=True, slots=True)
class _Retained:
    usage: dict[str, _Usage]
    requests: frozenset[tuple[str, str]]
    request_usage: tuple[TokenCounts, ...]
    outcome: Outcome
    started: datetime
    ended: datetime
    digest: str
    entrypoint: str = ""
    children: tuple[_Child, ...] = ()
    unresolved_children: int = 0
    rate_route: str | None = None


@dataclass(frozen=True, slots=True)
class _Requests:
    seen: dict[str, tuple[str, str]]
    owners: dict[str, str]
    final: dict[str, _Node]
    rate_route_conflict: bool


def _collect(nodes: Iterator[_Node]) -> _Requests:
    """Keep each request's final retained snapshot and refuse conflicting identity."""
    seen: dict[str, tuple[str, str]] = {}
    owners: dict[str, str] = {}
    final: dict[str, _Node] = {}
    route_conflict = False
    for node in nodes:
        row = node.row
        if row.get("type") != "assistant" or row.get("requestId") is None:
            continue
        message = _object(row.get("message"))
        request = _key(row["requestId"])
        message_id = _key(message.get("id"))
        model = _key(message.get("model"))
        if (
            seen.setdefault(request, (message_id, model)) != (message_id, model)
            or owners.setdefault(message_id, request) != request
        ):
            raise _Invalid(CaptureGap.WRONG_TURN)
        previous = final.get(request)
        if previous is not None:
            prior = previous.row["message"]
            if prior.get("stop_reason") is not None:
                if message.get("stop_reason") is None:
                    continue
                earlier_usage = _object(prior.get("usage"))
                later_usage = _object(message.get("usage"))
                if prior["stop_reason"] != message["stop_reason"] or {
                    key: value
                    for key, value in earlier_usage.items()
                    if key not in _RATE_ROUTE
                } != {
                    key: value
                    for key, value in later_usage.items()
                    if key not in _RATE_ROUTE
                }:
                    raise _Invalid()
                route_conflict |= any(
                    earlier_usage.get(key) != later_usage.get(key)
                    for key in _RATE_ROUTE
                )
                continue
        final[request] = node
    return _Requests(seen, owners, final, route_conflict)


def _tool_blocks(row: dict, kind: str) -> list[dict]:
    message = row.get("message")
    content = message.get("content") if isinstance(message, dict) else None
    if not isinstance(content, list):
        return []
    return [
        block
        for block in content
        if isinstance(block, dict) and block.get("type") == kind
    ]


def _children(nodes: list[_Node]) -> tuple[tuple[_Child, ...], int]:
    """Join foreground Agent calls to their completed results by exact tool id.

    The parent-side result names the child transcript through its agentId and
    reports only the child's last metered request, never its total.
    """
    calls: dict[str, tuple[str, bool]] = {}
    for node in nodes:
        if node.row.get("type") != "assistant":
            continue
        for block in _tool_blocks(node.row, "tool_use"):
            if block.get("name") != "Agent":
                continue
            tool = _key(block.get("id"))
            arguments = block.get("input")
            foreground = (
                isinstance(arguments, dict)
                and arguments.get("run_in_background", False) is False
                and not any(key in arguments for key in _NOT_FOREGROUND)
            )
            if calls.setdefault(tool, (node.row["uuid"], foreground)) != (
                node.row["uuid"],
                foreground,
            ):
                raise _Invalid(CaptureGap.WRONG_TURN)
    children: dict[str, _Child] = {}
    settled: set[str] = set()
    for node in nodes:
        row = node.row
        details = row.get("toolUseResult")
        if isinstance(details, dict) and "agentId" in details:
            # Any Agent result must answer a known Agent call of this turn;
            # one without its call, or without a result block, is broken
            # lineage wherever it sits.
            named = [b.get("tool_use_id") for b in _tool_blocks(row, "tool_result")]
            if (
                row.get("type") != "user"
                or not named
                or not all(isinstance(t, str) and t in calls for t in named)
            ):
                raise _Invalid(CaptureGap.WRONG_TURN)
        if row.get("type") != "user":
            continue
        for block in _tool_blocks(row, "tool_result"):
            tool = block.get("tool_use_id")
            if not isinstance(tool, str):
                raise _Invalid()
            if tool not in calls:
                continue
            caller, foreground = calls[tool]
            details = row.get("toolUseResult")
            if tool in children or tool in settled:
                # A second result for one call is ambiguous lineage.
                raise _Invalid(CaptureGap.WRONG_TURN)
            settled.add(tool)
            if (
                row.get("sourceToolAssistantUUID") != caller
                or not foreground
                or block.get("is_error") is True
                or not isinstance(details, dict)
                or details.get("status") != "completed"
            ):
                continue
            agent = _agent(details.get("agentId"))
            if any(child.agent == agent for child in children.values()):
                raise _Invalid(CaptureGap.WRONG_TURN)
            try:
                reported = _Usage.from_request(details.get("usage"))
            except _Invalid:
                reported = None
            children[tool] = _Child(tool, agent, reported, node.line)
    # Calls without a verified completed foreground result stay explicit gaps.
    return tuple(children.values()), len(calls) - len(children)


def _requests(transcript: _Transcript, prompt: str, surface: str) -> _Retained:
    root = transcript.prompts.get(prompt)
    if root is None:
        raise _Invalid(CaptureGap.WRONG_TURN)
    start = transcript.nodes[root]
    interruption = None
    owned = [node for node in transcript.nodes.values() if node.root == prompt]
    for node in owned:
        row = node.row
        if (
            row.get("version") != _VERSION
            or row.get("entrypoint") != _ENTRYPOINTS[surface]
        ):
            raise _Invalid(CaptureGap.UNEXPECTED_HARNESS)
        if row.get("type") == "user" and row.get("turnPromptId") is None:
            message = row.get("message")
            if isinstance(message, dict) and message.get("content") == _INTERRUPTION:
                if interruption is not None or row.get("promptId") != prompt:
                    raise _Invalid(CaptureGap.WRONG_TURN)
                interruption = node
    collected = _collect(iter(owned))
    seen, message_owners, final = (
        collected.seen,
        collected.owners,
        collected.final,
    )

    for node in transcript.nodes.values():
        row = node.row
        if node.root == prompt or row.get("type") != "assistant":
            continue
        request = row.get("requestId")
        message = row.get("message")
        message_id = message.get("id") if isinstance(message, dict) else None
        if (isinstance(request, str) and request in seen) or (
            isinstance(message_id, str) and message_id in message_owners
        ):
            raise _Invalid(CaptureGap.WRONG_TURN)

    usage = {}
    request_usage = []
    standard_global = (
        surface == "print" and bool(final) and not collected.rate_route_conflict
    )
    sources = [start.line]
    for request, node in final.items():
        message = node.row["message"]
        model = seen[request][1]
        native_usage = _object(message.get("usage"))
        observed = _Usage.from_request(native_usage)
        standard_global &= (
            model == OPUS_REVIEW_MODEL
            and message.get("stop_reason") in _TERMINAL_RATE_STOPS
            and all(
                native_usage.get(key) == value for key, value in _RATE_ROUTE.items()
            )
        )
        usage[model] = usage.get(model, _ZERO) + observed
        request_usage.append(observed.tokens())
        sources.append(node.line)
    last = next(reversed(final.values()), start)
    outcome = Outcome.UNKNOWN
    if interruption is not None:
        outcome = Outcome.INTERRUPTED
        last = interruption
        sources.append(interruption.line)
    elif final and last.row["message"].get("stop_reason") in (
        "end_turn",
        "stop_sequence",
        "max_tokens",
    ):
        if any(
            not isinstance(node.row["message"].get("stop_reason"), str)
            for node in final.values()
        ):
            raise _Invalid()
        outcome = Outcome.COMPLETED
    started, ended = (_moment(node.row.get("timestamp")) for node in (start, last))
    if ended < started:
        raise _Invalid()
    children, unresolved = _children(owned)
    return _Retained(
        usage,
        frozenset((request, pair[0]) for request, pair in seen.items()),
        tuple(request_usage),
        outcome,
        started,
        ended,
        sha256(b"".join(sources)).hexdigest(),
        _ENTRYPOINTS[surface],
        children,
        unresolved,
        CLAUDE_STANDARD_GLOBAL if standard_global else None,
    )


@dataclass(frozen=True, slots=True)
class _ChildRetained:
    usage: dict[str, _Usage]
    requests: frozenset[tuple[str, str]]
    request_usage: tuple[TokenCounts, ...]
    outcome: Outcome
    started: datetime
    ended: datetime
    digest: str
    rows: frozenset[tuple[str, str, str]] = frozenset()


@dataclass(frozen=True, slots=True)
class _Owned:
    """Every request and message the parent session owns, across all its turns."""

    requests: frozenset[str]
    messages: frozenset[str]


def _owned(transcript: _Transcript) -> _Owned:
    requests, messages = set(), set()
    for node in transcript.nodes.values():
        row = node.row
        if row.get("type") != "assistant":
            continue
        message = row.get("message")
        if isinstance(row.get("requestId"), str):
            requests.add(row["requestId"])
        if isinstance(message, dict) and isinstance(message.get("id"), str):
            messages.add(message["id"])
    return _Owned(frozenset(requests), frozenset(messages))


_AMBIGUOUS = object()


def _agents(transcript: _Transcript) -> dict[str, object]:
    """Map every agentId the session reports to the one prompt that owns it.

    An agentId claimed under more than one root maps to ``_AMBIGUOUS``, which
    refuses only that agent, never an unrelated child.
    """
    agents: dict[str, object] = {}
    for agent, root, _, _ in transcript.claims:
        # A claim whose turn cannot be resolved owns nothing, so it makes
        # any other claim of the same agentId ambiguous.
        if agents.setdefault(agent, root) != root or root is None:
            agents[agent] = _AMBIGUOUS
    return agents


def _completed_claims(transcript: _Transcript, prompt: str) -> set[str]:
    """Every agentId reported completed no later than ``prompt``'s turn ends.

    The live settlement of a turn read the session as it stood when that turn
    ended, so a child completed after it never belonged to that proof.
    """
    end = transcript.ends.get(prompt, -1)
    return {
        agent
        for agent, _, completed, position in transcript.claims
        if completed and position <= end
    }


def _native_ids(evidence: bytes) -> tuple[set[str], set[str]]:
    """Every request and message id another child transcript names."""
    requests, messages = set(), set()
    for _, row in _rows(evidence):
        if isinstance(row.get("requestId"), str):
            requests.add(row["requestId"])
        message = row.get("message")
        if isinstance(message, dict) and isinstance(message.get("id"), str):
            messages.add(message["id"])
    return requests, messages


def _child_requests(
    evidence: bytes,
    session: str,
    prompt: str,
    parent: _Retained,
    child: _Child,
    owned: _Owned,
) -> _ChildRetained:
    """Verify one foreground child transcript against its parent-side result.

    Claude Code 2.1.331 writes the child beside the parent transcript. Every
    child row names the parent session and the child's agentId, and the child's
    rows carry the parent's promptId. The parent's result reports the child's
    last metered request, which must equal the retained final request.
    """
    nodes = []
    identifiers = set()
    for line, row in _rows(evidence):
        if row.get("sessionId") not in (None, session) or row.get("agentId") not in (
            None,
            child.agent,
        ):
            raise _Invalid(CaptureGap.WRONG_TURN)
        if "uuid" not in row:
            continue
        identifier = _uuid(row.get("uuid"))
        if (
            identifier in identifiers
            or row.get("sessionId") != session
            or row.get("agentId") != child.agent
            or row.get("isSidechain") is not True
        ):
            raise _Invalid(CaptureGap.WRONG_TURN)
        if row.get("version") != _VERSION or row.get("entrypoint") != parent.entrypoint:
            raise _Invalid(CaptureGap.UNEXPECTED_HARNESS)
        if "promptId" in row and row["promptId"] != prompt:
            raise _Invalid(CaptureGap.WRONG_TURN)
        if not nodes:
            # The child root carries the parent's prompt link natively.
            if (
                row.get("parentUuid") is not None
                or row.get("type") != "user"
                or row.get("promptId") != prompt
            ):
                raise _Invalid(CaptureGap.WRONG_TURN)
        elif (
            not isinstance(row.get("parentUuid"), str)
            or row["parentUuid"] not in identifiers
        ):
            # Every later row must descend from that root within this file.
            raise _Invalid(CaptureGap.WRONG_TURN)
        identifiers.add(identifier)
        nodes.append(_Node(line, row, prompt))
    if not nodes:
        raise _Invalid(CaptureGap.MISSING)
    collected = _collect(iter(nodes))
    if not collected.final:
        raise _Invalid(CaptureGap.MISSING)
    # No child request may also be any parent-session request, in any turn.
    if set(collected.seen) & ({r for r, _ in parent.requests} | owned.requests) or set(
        collected.owners
    ) & ({m for _, m in parent.requests} | owned.messages):
        raise _Invalid(CaptureGap.WRONG_TURN)
    usage: dict[str, _Usage] = {}
    request_usage = []
    # The child digest covers every retained child row, so any row a live
    # stream can name is part of the proof the parent revision rests on.
    sources = [child.line, *(node.line for node in nodes)]
    for request, node in collected.final.items():
        observed = _Usage.from_request(node.row["message"].get("usage"))
        model = collected.seen[request][1]
        usage[model] = usage.get(model, _ZERO) + observed
        request_usage.append(observed.tokens())
    last = next(reversed(collected.final.values()))
    stops = [
        node.row["message"].get("stop_reason") for node in collected.final.values()
    ]
    if (
        child.reported is None
        or _Usage.from_request(last.row["message"].get("usage")) != child.reported
    ):
        raise _Invalid()
    outcome = (
        Outcome.COMPLETED
        if all(isinstance(stop, str) for stop in stops)
        and stops[-1] in ("end_turn", "stop_sequence", "max_tokens")
        else Outcome.UNKNOWN
    )
    started, ended = (_moment(node.row.get("timestamp")) for node in (nodes[0], last))
    if ended < started:
        raise _Invalid()
    return _ChildRetained(
        usage,
        frozenset((request, pair[0]) for request, pair in collected.seen.items()),
        tuple(request_usage),
        outcome,
        started,
        ended,
        sha256(b"".join(sources)).hexdigest(),
        frozenset(
            (node.row["uuid"], node.row["requestId"], node.row["message"]["id"])
            for node in nodes
            if node.row.get("type") == "assistant" and "requestId" in node.row
        ),
    )


def _qualified(retained: _Retained) -> bool:
    """The qualified route is at most one completed foreground child per turn."""
    return retained.unresolved_children == 0 and len(retained.children) <= 1


def _parent_digest(
    retained: _Retained, children: dict[str, _ChildRetained], complete: bool
) -> str:
    """Bind a parent revision to the exact child evidence that settled it."""
    if not retained.children and retained.unresolved_children == 0:
        return retained.digest
    if not complete:
        # Every unreconciled view of one parent is the same partial revision,
        # whatever child evidence happened to be readable at the time.
        return sha256(json.dumps([retained.digest, "partial"]).encode()).hexdigest()
    parts = [retained.digest, "complete"]
    parts.extend(children[child.tool].digest for child in retained.children)
    return sha256(json.dumps(parts).encode()).hexdigest()


@dataclass(frozen=True, slots=True)
class ClaudeAdapter:
    """Capture one attempt from a configured Claude Code 2.1.331 session.

    The caller owns the session, account and exact transcript opener. Launch
    one prompt per headless invocation with Claude's native sign-in and
    permissions. On the qualified macOS sign-in, the caller set USER in the
    HarnessCommand environment allowlist; no credential variable was needed.
    Use the independently armed NativeTurn for a Stop hook or an exact read.

    A foreground Agent child is its own exact turn on the ``agent`` surface.
    ``open_child`` opens the caller-authorized child transcript for one
    agentId beside the parent session. The adapter passes only an agentId it
    validated as a plain name; the caller still owns the directory it opens.
    The parent receipt counts only the parent's own requests, so a child is
    counted once, in its own receipt.
    """

    enrollment: Enrollment
    account: SourceRef
    pseudonymize: Callable[[str, str], SourceRef] = field(repr=False)
    session: str = field(repr=False)
    open_transcript: Callable[[str], BinaryIO] | None = field(default=None, repr=False)
    max_bytes: int = 1 << 20
    scope: UsageScope = UsageScope.UNKNOWN
    open_child: Callable[[str, str], BinaryIO] | None = field(
        default=None, repr=False, kw_only=True
    )

    def __post_init__(self) -> None:
        _uuid(self.session)
        _validate_byte_limit(self.max_bytes)
        if not isinstance(self.scope, UsageScope):
            raise ValueError("Expected a caller-authorized usage scope")

    def native_turn(self, prompt: str, *, surface: str) -> NativeTurn:
        return NativeTurn(
            "claude",
            _VERSION,
            surface,
            self.account,
            self.pseudonymize("claude-session", self.session),
            self.pseudonymize("claude-prompt", f"{self.session}:{_uuid(prompt)}"),
        )

    def child_turn(self, prompt: str, agent: str) -> NativeTurn:
        """Name one child by its session, its parent prompt and its agentId."""
        return NativeTurn(
            "claude",
            _VERSION,
            _AGENT_SURFACE,
            self.account,
            self.pseudonymize("claude-session", self.session),
            self.pseudonymize(
                "claude-agent", f"{self.session}:{_uuid(prompt)}:{_agent(agent)}"
            ),
        )

    def _parent(self, parent: NativeTurn, evidence: bytes):
        if (
            parent.provider != "claude"
            or parent.version != _VERSION
            or parent.surface not in _ENTRYPOINTS
            or len(evidence) > self.max_bytes
        ):
            raise _Invalid(CaptureGap.UNEXPECTED_HARNESS)
        transcript = _transcript(evidence, self.session)
        for prompt in transcript.prompts:
            if parent == self.native_turn(prompt, surface=parent.surface):
                return transcript, prompt, _requests(transcript, prompt, parent.surface)
        raise _Invalid(CaptureGap.WRONG_TURN)

    def child_turns(
        self, parent: NativeTurn, evidence: bytes
    ) -> tuple[NativeTurn, ...]:
        """Return the completed foreground children of one exact parent turn."""
        try:
            transcript, prompt, retained = self._parent(parent, evidence)
            agents = _agents(transcript)
            if not _qualified(retained) or any(
                agents.get(c.agent) != prompt for c in retained.children
            ):
                return ()
            return tuple(self.child_turn(prompt, c.agent) for c in retained.children)
        except (_Invalid, *_MALFORMED):
            return ()

    def parent_proof(self, parent: NativeTurn, evidence: bytes) -> str | None:
        """Return the complete parent digest the current child evidence proves.

        A caller compares it with the settled live revision, so a replay is
        the same observation only when it rests on the same child bytes.
        """
        try:
            transcript, prompt, retained = self._parent(parent, evidence)
            children, complete = self._settle_children(transcript, prompt, retained)
        except (_Invalid, *_MALFORMED):
            return None
        if not complete or not retained.children:
            return None
        return _parent_digest(retained, children, True)

    def recover_child(
        self, exact_ref: ExactReference
    ) -> tuple[Observation, str | None]:
        """Recover one child and the parent proof from the same child bytes."""
        try:
            self._check(exact_ref.enrollment)
            wanted = exact_ref.turn
            if (
                wanted.provider != "claude"
                or wanted.version != _VERSION
                or wanted.surface != _AGENT_SURFACE
            ):
                raise _Invalid(CaptureGap.UNEXPECTED_HARNESS)
            if len(exact_ref.evidence) > self.max_bytes:
                raise _Invalid(CaptureGap.EVIDENCE_LIMIT)
            if not exact_ref.evidence:
                raise _Invalid(CaptureGap.MISSING)
            transcript = _transcript(exact_ref.evidence, self.session)
            # Match the exact child identity first, so no other turn of the
            # session is validated on this child's behalf.
            for agent, prompt in _agents(transcript).items():
                if not isinstance(prompt, str) or not re.fullmatch(
                    r"[A-Za-z0-9_-]{1,128}", agent
                ):
                    continue
                if self.child_turn(prompt, agent) != wanted:
                    continue
                for surface in _ENTRYPOINTS:
                    found = self._recover_child(wanted, transcript, prompt, surface)
                    if found is not None:
                        return found
            raise _Invalid(CaptureGap.WRONG_TURN)
        except _Invalid as error:
            return Observation(gap=error.gap), None
        except _MALFORMED:
            return Observation(gap=CaptureGap.MALFORMED), None

    def _child_lookup(self, agent: str) -> bytes:
        if self.open_child is None:
            raise _Invalid(CaptureGap.MISSING)
        try:
            with self.open_child(self.session, agent) as evidence:
                result = _read_evidence(evidence, self.max_bytes)
        except OSError:
            raise _Invalid(CaptureGap.MISSING) from None
        if isinstance(result, CaptureGap):
            raise _Invalid(result)
        return result

    def _verify_child(
        self,
        transcript: _Transcript,
        prompt: str,
        retained: _Retained,
        child: _Child,
    ) -> _ChildRetained:
        agents = _agents(transcript)
        if agents.get(child.agent) != prompt:
            raise _Invalid(CaptureGap.WRONG_TURN)
        verified = _child_requests(
            self._child_lookup(child.agent),
            self.session,
            prompt,
            retained,
            child,
            _owned(transcript),
        )
        self._disjoint(
            transcript,
            prompt,
            {request for request, _ in verified.requests},
            {message for _, message in verified.requests},
            {child.agent},
        )
        return verified

    def _disjoint(
        self,
        transcript: _Transcript,
        prompt: str,
        requests: set[str],
        messages: set[str],
        skip: set[str],
        unread_ok: frozenset[str] = frozenset(),
    ) -> None:
        """Refuse any request or message another session child also names.

        Every child the session reports, ambiguous or not, is compared, so no
        native request is counted twice across parents and children. A claim
        completed by the end of ``prompt``'s turn must be readable to show
        that; any other claim, including a child completed in a later turn,
        was never part of this turn's proof, so only its readable evidence is
        compared.
        """
        completed = _completed_claims(transcript, prompt)
        for agent in _agents(transcript):
            if agent in skip or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", agent):
                continue
            try:
                evidence = self._child_lookup(agent)
            except _Invalid:
                if agent in completed and agent not in unread_ok:
                    raise
                continue
            other_requests, other_messages = _native_ids(evidence)
            if requests & other_requests or messages & other_messages:
                raise _Invalid(CaptureGap.WRONG_TURN)

    def _parent_checks(
        self, transcript: _Transcript, prompt: str, retained: _Retained
    ) -> None:
        """A parent turn's Agent lineage resolves and its requests are its own."""
        if _linked_without_children(transcript, prompt, retained):
            raise _Invalid(CaptureGap.WRONG_TURN)
        # Compare with every session child, its own included: an agentId
        # also claimed by another turn may name evidence counted elsewhere.
        # Only its own unambiguous children may be unread, leaving it partial.
        agents = _agents(transcript)
        self._disjoint(
            transcript,
            prompt,
            {request for request, _ in retained.requests},
            {message for _, message in retained.requests},
            set(),
            frozenset(
                child.agent
                for child in retained.children
                if agents.get(child.agent) == prompt
            ),
        )

    def _settle_children(
        self, transcript: _Transcript, prompt: str, retained: _Retained
    ) -> tuple[dict[str, _ChildRetained], bool]:
        """Read every child; any missing or ambiguous child is a coverage gap."""
        verified = {}
        for child in retained.children:
            try:
                verified[child.tool] = self._verify_child(
                    transcript, prompt, retained, child
                )
            except (_Invalid, *_MALFORMED):
                continue
        complete = (
            _qualified(retained)
            and len(verified) == len(retained.children)
            and all(child.outcome is Outcome.COMPLETED for child in verified.values())
        )
        return verified, complete

    def _check(self, enrollment: Enrollment) -> None:
        if enrollment != self.enrollment:
            raise _Invalid(CaptureGap.WRONG_ATTEMPT)

    def _lookup(self) -> bytes:
        if self.open_transcript is None:
            raise _Invalid(CaptureGap.MISSING)
        try:
            with self.open_transcript(self.session) as evidence:
                result = _read_evidence(evidence, self.max_bytes)
        except OSError:
            raise _Invalid(CaptureGap.MISSING) from None
        if isinstance(result, CaptureGap):
            raise _Invalid(result)
        return result

    def _observation(
        self,
        native: NativeTurn,
        retained: _Retained,
        outcome: Outcome,
        usage: dict[str, _Usage],
        digest: str,
        *,
        children_complete: bool = True,
        rate_route: str | None = None,
    ) -> Observation:
        if not usage:
            return Observation(outcome, gap=CaptureGap.MISSING)
        total = sum(usage.values(), _ZERO)
        model = next(iter(usage)) if len(usage) == 1 else None
        return Observation(
            outcome,
            UsageReceipt(
                self.enrollment.project_id,
                self.enrollment.attempt_id,
                native,
                digest,
                retained.ended,
                1,
                Availability.COMPLETE
                if outcome is Outcome.COMPLETED and children_complete
                else Availability.PARTIAL,
                outcome,
                total.tokens(),
                scope=self.scope,
                schema=UsageReceipt.schema_for(self.scope),
                started_at=retained.started,
                ended_at=retained.ended,
                time_basis=TimeBasis.NATIVE,
            ),
            model=model,
            request_usage=retained.request_usage
            if model and retained.usage == usage
            else None,
            rate_route=rate_route,
        )

    def _recover_child(
        self, wanted: NativeTurn, transcript: _Transcript, prompt: str, surface: str
    ) -> tuple[Observation, str] | None:
        """Recover one child from its exact parent turn and its own transcript.

        The parent proof comes from the same verified child bytes as the
        child receipt, so the two can be compared without a second read.
        """
        root = transcript.nodes[transcript.prompts[prompt]]
        if root.row.get("entrypoint") != _ENTRYPOINTS[surface]:
            return None
        retained = _requests(transcript, prompt, surface)
        for child in retained.children:
            if self.child_turn(prompt, child.agent) != wanted:
                continue
            if not _qualified(retained):
                raise _Invalid(CaptureGap.WRONG_TURN)
            verified = self._verify_child(transcript, prompt, retained, child)
            if verified.outcome is not Outcome.COMPLETED:
                raise _Invalid(CaptureGap.MISSING)
            proof = _parent_digest(retained, {child.tool: verified}, True)
            total = sum(verified.usage.values(), _ZERO)
            model = next(iter(verified.usage)) if len(verified.usage) == 1 else None
            observation = Observation(
                verified.outcome,
                UsageReceipt(
                    self.enrollment.project_id,
                    self.enrollment.attempt_id,
                    wanted,
                    verified.digest,
                    verified.ended,
                    1,
                    Availability.COMPLETE,
                    verified.outcome,
                    total.tokens(),
                    scope=self.scope,
                    schema=UsageReceipt.schema_for(self.scope),
                    started_at=verified.started,
                    ended_at=verified.ended,
                    time_basis=TimeBasis.NATIVE,
                ),
                model=model,
                request_usage=verified.request_usage if model else None,
            )
            return observation, proof
        return None

    def observe(self, event: CaptureEvent) -> Observation:
        outcome = Outcome.UNKNOWN
        try:
            self._check(event.enrollment)
            if len(event.stdout) > self.max_bytes or 1 in event.truncated_streams:
                raise _Invalid(CaptureGap.EVIDENCE_LIMIT)
            if not event.stdout:
                raise _Invalid(CaptureGap.MISSING)
            rows = _rows(event.stdout)
            _, init = next(rows)
            # Configured SessionStart hooks report before init on 2.1.331.
            while (init.get("type"), init.get("subtype")) in _STARTUP_HOOKS:
                if init.get("session_id") != self.session:
                    raise _Invalid(CaptureGap.WRONG_TURN)
                _, init = next(rows, (b"", {}))
            if (
                init.get("type"),
                init.get("subtype"),
                init.get("claude_code_version"),
            ) != (
                "system",
                "init",
                _VERSION,
            ):
                raise _Invalid(CaptureGap.UNEXPECTED_HARNESS)
            if init.get("session_id") != self.session:
                raise _Invalid(CaptureGap.WRONG_TURN)
            witnesses = []
            nested = []
            terminal = None
            for line, row in rows:
                if row.get("session_id") != self.session:
                    raise _Invalid(CaptureGap.WRONG_TURN)
                kind = row.get("type")
                if terminal is not None:
                    # 2.1.331 may report a closing task summary after the result;
                    # no conversational row may follow it.
                    if (kind, row.get("subtype")) not in _AFTER_RESULT:
                        raise _Invalid()
                    continue
                if kind == "result":
                    terminal = (line, row)
                if kind in ("assistant", "user"):
                    if row.get("parent_tool_use_id") is None:
                        witnesses.append(row)
                    elif kind == "assistant":
                        nested.append(
                            (
                                _key(row.get("parent_tool_use_id")),
                                _agent(row.get("agent_id")),
                                _uuid(row.get("uuid")),
                                _key(row.get("request_id")),
                                _key(_object(row.get("message")).get("id")),
                            )
                        )
            if terminal is None:
                raise _Invalid(CaptureGap.MISSING)
            line, result = terminal
            outcome = (
                Outcome.INTERRUPTED
                if result.get("terminal_reason") == "aborted_streaming"
                else Outcome.COMPLETED
                if result.get("terminal_reason") == "completed"
                and result.get("is_error") is False
                else Outcome.FAILED
                if result.get("is_error") is True
                else Outcome.UNKNOWN
            )
            usage = {
                _key(model): _Usage.from_result(counts)
                for model, counts in _object(
                    result.get("model_usage_since_last_result")
                ).items()
            }
            transcript = _transcript(self._lookup(), self.session)
            prompts = set()
            streamed_requests = set()
            for row in witnesses:
                node = transcript.nodes.get(_uuid(row.get("uuid")))
                if (
                    node is None
                    or node.root is None
                    or row.get("type") != node.row.get("type")
                ):
                    raise _Invalid(CaptureGap.WRONG_TURN)
                if row["type"] == "assistant":
                    key = (
                        _key(row.get("request_id")),
                        _key(_object(row.get("message")).get("id")),
                    )
                    if key != (
                        node.row.get("requestId"),
                        _object(node.row.get("message")).get("id"),
                    ):
                        raise _Invalid(CaptureGap.WRONG_TURN)
                    streamed_requests.add(key)
                prompts.add(node.root)
            if len(prompts) != 1:
                raise _Invalid(CaptureGap.WRONG_TURN)
            prompt = prompts.pop()
            retained = _requests(transcript, prompt, "print")
            if not streamed_requests <= retained.requests:
                raise _Invalid(CaptureGap.WRONG_TURN)
            if retained.outcome != outcome:
                raise _Invalid()
            self._parent_checks(transcript, prompt, retained)
            children, complete = self._settle_children(transcript, prompt, retained)
            if complete:
                # The result aggregates parent and child requests; only the
                # parent's own share belongs to the parent receipt. A streamed
                # child row must be a retained row of the child it names.
                agents = {child.tool: child.agent for child in retained.children}
                for tool, agent, uuid, request, message_id in nested:
                    if (
                        tool not in children
                        or agents[tool] != agent
                        or (uuid, request, message_id) not in children[tool].rows
                    ):
                        raise _Invalid(CaptureGap.WRONG_TURN)
                aggregate = dict(retained.usage)
                for verified in children.values():
                    for model, counted in verified.usage.items():
                        aggregate[model] = aggregate.get(model, _ZERO) + counted
            else:
                aggregate = None
                # The result still aggregates the parent's own requests, so a
                # partial parent may not hold more of any model than it does.
                for model, own in retained.usage.items():
                    if not _within(own, usage.get(model, _ZERO)):
                        raise _Invalid()
            if aggregate is not None and aggregate != usage:
                if outcome is not Outcome.INTERRUPTED or retained.usage:
                    raise _Invalid()
                digest = sha256(bytes.fromhex(retained.digest) + line).hexdigest()
                return self._observation(
                    self.native_turn(prompt, surface="print"),
                    retained,
                    outcome,
                    usage,
                    digest,
                )
            return self._observation(
                self.native_turn(prompt, surface="print"),
                retained,
                outcome,
                retained.usage,
                # Only a completed parent can be the complete revision a child
                # settles beside; any other outcome keeps the one partial
                # digest a transcript replay of the same turn also yields.
                _parent_digest(
                    retained, children, complete and outcome is Outcome.COMPLETED
                ),
                children_complete=complete,
                rate_route=retained.rate_route
                if event.first_party_claude_session == self.session
                and self.scope == UsageScope.BOUNDED
                else None,
            )
        except _Invalid as error:
            return Observation(outcome, gap=error.gap)
        except _MALFORMED:
            return Observation(outcome, gap=CaptureGap.MALFORMED)

    def observe_stop(
        self, enrollment: Enrollment, *, expected_turn: NativeTurn, notification: bytes
    ) -> Observation:
        """Match a configured Stop hook to its armed prompt and exact retained turn.

        The caller owns hook execution and may retry a missing read within its
        settle window. The path in the hook body never authorizes a file read.
        """
        try:
            self._check(enrollment)
            if len(notification) > self.max_bytes:
                raise _Invalid(CaptureGap.EVIDENCE_LIMIT)
            event = _decode(notification)
            if (
                event.get("hook_event_name") != "Stop"
                or event.get("stop_hook_active") is not False
            ):
                raise _Invalid()
            turn = self.native_turn(_uuid(event.get("prompt_id")), surface="cli")
            if event.get("session_id") != self.session or turn != expected_turn:
                raise _Invalid(CaptureGap.WRONG_TURN)
            observed = self.recover(ExactReference(enrollment, turn, self._lookup()))
            if (
                observed.receipt is not None
                and observed.outcome is not Outcome.COMPLETED
            ):
                raise _Invalid(CaptureGap.WRONG_TURN)
            return observed
        except _Invalid as error:
            return Observation(gap=error.gap)
        except _MALFORMED:
            return Observation(gap=CaptureGap.MALFORMED)

    def recover_parent(self, exact_ref: ExactReference) -> Observation:
        """Recover a parent with Agent calls from its transcript alone.

        Only the live result proves the parent-plus-child aggregate, so the
        result is partial; the caller compares it with the settled revision.
        """
        try:
            self._check(exact_ref.enrollment)
            wanted = exact_ref.turn
            if len(exact_ref.evidence) > self.max_bytes:
                raise _Invalid(CaptureGap.EVIDENCE_LIMIT)
            if (
                wanted.provider != "claude"
                or wanted.version != _VERSION
                or (wanted.surface not in _ENTRYPOINTS)
            ):
                raise _Invalid(CaptureGap.UNEXPECTED_HARNESS)
            transcript, prompt, retained = self._parent(wanted, exact_ref.evidence)
            if retained.outcome is Outcome.UNKNOWN:
                raise _Invalid(CaptureGap.MISSING)
            self._parent_checks(transcript, prompt, retained)
            children, _ = self._settle_children(transcript, prompt, retained)
            proven = not retained.children and retained.unresolved_children == 0
            return self._observation(
                wanted,
                retained,
                retained.outcome,
                retained.usage,
                _parent_digest(retained, children, proven),
                children_complete=proven,
            )
        except _Invalid as error:
            return Observation(gap=error.gap)
        except _MALFORMED:
            return Observation(gap=CaptureGap.MALFORMED)

    def recover(self, exact_ref: ExactReference) -> Observation:
        try:
            self._check(exact_ref.enrollment)
            wanted = exact_ref.turn
            if (
                wanted.provider != "claude"
                or wanted.version != _VERSION
                or wanted.surface not in _ENTRYPOINTS
            ):
                # A child settles only through recover_child, with the parent
                # proof its receipt must match; generic recovery never
                # publishes one.
                raise _Invalid(CaptureGap.UNEXPECTED_HARNESS)
            if len(exact_ref.evidence) > self.max_bytes:
                raise _Invalid(CaptureGap.EVIDENCE_LIMIT)
            if not exact_ref.evidence:
                raise _Invalid(CaptureGap.MISSING)
            transcript = _transcript(exact_ref.evidence, self.session)
            for prompt in transcript.prompts:
                surface = wanted.surface
                if wanted == self.native_turn(prompt, surface=surface):
                    retained = _requests(transcript, prompt, surface)
                    if (
                        retained.children
                        or retained.unresolved_children
                        or prompt in transcript.agent_prompts
                    ):
                        # Only the live result or recover_parent, which checks
                        # the settled revision first, may settle a parent with
                        # Agent calls; generic recovery never disputes it. A
                        # transcript rewritten so that no row links the turn to
                        # an Agent result is changed evidence, which the store
                        # records as a dispute, as for any other adapter.
                        raise _Invalid(CaptureGap.UNEXPECTED_HARNESS)
                    if retained.outcome is Outcome.UNKNOWN:
                        raise _Invalid(CaptureGap.MISSING)
                    self._parent_checks(transcript, prompt, retained)
                    children, _ = self._settle_children(transcript, prompt, retained)
                    # Only the live result proves the parent-plus-child
                    # aggregate, so a transcript-only parent stays partial.
                    proven = not retained.children and retained.unresolved_children == 0
                    return self._observation(
                        wanted,
                        retained,
                        retained.outcome,
                        retained.usage,
                        _parent_digest(retained, children, proven),
                        children_complete=proven,
                    )
            raise _Invalid(CaptureGap.WRONG_TURN)
        except _Invalid as error:
            return Observation(gap=error.gap)
        except _MALFORMED:
            return Observation(gap=CaptureGap.MALFORMED)
