"""Local v2 wire format for ONE independently identified adapter request.

Pass one Observation.request_usage entry with its authenticated host binding.
Never spread a turn total over requests. Grok's receipt extras are usable only
on a single-call turn (adapters/grok.py _receipt). All references must already
be pseudonymized by the host. No session, provider native ID or messages.
"""

import json
import re
from dataclasses import asdict, dataclass

from aitm_usage.types import TokenCounts


@dataclass(frozen=True, slots=True, kw_only=True)
class Invocation:
    tokens: TokenCounts
    provider: str
    model: str
    tier: str
    occurrence: str
    source: str
    invocation: str
    actor: str
    assignment: str
    attempt: str
    start_ms: int
    end_ms: int
    watermark_ms: int
    grok_cache_creation_tokens: int | None = None
    grok_cost_usd_ticks: int | None = None

    @property
    def cached(self):
        return self.tokens.cached_input_tokens

    @property
    def output(self):
        return self.tokens.output_tokens

    @property
    def reasoning(self):
        return self.tokens.reasoning_output_tokens

    @property
    def total(self):
        return self.tokens.total_tokens

    @property
    def cache_write(self):
        if self.provider == "grok":
            return self.grok_cache_creation_tokens
        if self.provider == "codex":
            return None  # No write field on the adapter receipt
        short, long = (
            self.tokens.cache_write_5m_tokens,
            self.tokens.cache_write_1h_tokens,
        )
        return None if short is None or long is None else short + long

    @property
    def new(self):
        gross = self.tokens.input_tokens
        # Claude _Usage.tokens includes reads but excludes both write durations.
        extra = self.cache_write if self.provider == "claude" else 0
        if gross is None or self.cached is None or extra is None:
            return None
        return gross - self.cached + extra

    def __post_init__(self):
        if type(self.tokens) is not TokenCounts:
            raise ValueError("unexpected adapter fields")
        for ref in (
            self.occurrence,
            self.invocation,
            self.actor,
            self.assignment,
            self.attempt,
            self.tier,
        ):
            _check(ref, r"[A-Za-z0-9][A-Za-z0-9_-]{0,95}")
        _check(self.model, r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}")
        _check(self.source, r"[a-f0-9]{64}")
        if self.provider not in ("codex", "claude", "grok"):
            raise ValueError("unsupported adapter")
        for n in (self.start_ms, self.end_ms, self.watermark_ms):
            _count(n)
        if not self.start_ms <= self.end_ms <= self.watermark_ms:
            raise ValueError("invalid request bounds")

        grok = (self.grok_cache_creation_tokens, self.grok_cost_usd_ticks)
        writes = (self.tokens.cache_write_5m_tokens, self.tokens.cache_write_1h_tokens)
        if self.provider != "grok" and grok != (None, None):
            raise ValueError("unexpected Grok quantities")
        if self.provider != "claude" and writes != (None, None):
            raise ValueError("unexpected Claude write buckets")
        for value in (*asdict(self.tokens).values(), *grok, self.cache_write, self.new):
            if value is not None:
                _count(value)

        gross = self.tokens.input_tokens
        minimum = (self.cached or 0) + (self.grok_cache_creation_tokens or 0)
        if gross is not None and minimum > gross:
            raise ValueError("reads or creation exceed gross")
        if self.output is not None and (self.reasoning or 0) > self.output:
            raise ValueError("reasoning exceeds output")
        lower = (
            (gross or minimum)
            + sum(n or 0 for n in writes)
            + (self.output or self.reasoning or 0)
        )
        complete = (
            gross is not None
            and self.output is not None
            and (self.provider != "claude" or None not in writes)
        )
        if self.total is not None and (
            lower > self.total or (complete and lower != self.total)
        ):
            raise ValueError("inconsistent total")


def _check(value, pattern):
    if type(value) is not str or not re.fullmatch(pattern, value):
        raise ValueError("invalid invocation reference")


def _count(n):
    if type(n) is not int or not 0 <= n < 2**53:
        raise ValueError("invalid count or timestamp")


def normalize(tokens: TokenCounts, **binding) -> bytes:
    row = Invocation(tokens=tokens, **binding)
    payload = dict(asdict(row), version="aitm.invocation/v2", new=row.new)
    return json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()


def decode(raw: bytes) -> Invocation:
    """Recompute all derived values and reject extensions and duplicate keys."""
    try:
        data = json.loads(raw)
        del data["version"], data["new"]
        tokens = TokenCounts(**data.pop("tokens"))
        if normalize(tokens, **data) == raw:
            return Invocation(tokens=tokens, **data)
    except (ValueError, KeyError, TypeError, RecursionError):
        pass
    raise ValueError("invalid invocation") from None
