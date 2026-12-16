"""Strict v1 interchange schema. Legacy stories never enter Core transition history."""

from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    NonNegativeInt,
    PositiveInt,
    model_validator,
)

Hash = Annotated[str, Field(pattern="^[a-f0-9]{64}$")]
Date = Annotated[str, Field(pattern=r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")]
Phase = Literal["refine", "plan", "close"]
Coverage = Literal["unknown", "partial", "disputed", "complete"]
Reason = Literal[
    "unsupported-estimate",
    "missing-estimate",
    "conflicting-estimates",
    "unsupported-log",
    "malformed-time",
    "nonmonotonic",
    "overlap",
    "unverified-duration",
    "missing-seconds",
    "empty-log",
    "summary-count-drift",
    "post-cutoff-edit",
    "unproved-outcome",
    "missing-log",
    "competing-logs",
    "unproved-attribution",
    "unproved-boundary",
    "unproved-duration",
    "unproved-close",
    "unproved-chronology",
    "phase-mismatch",
]


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, hide_input_in_errors=True)


class Reference(Strict):
    repository: Literal[1229884288]
    issue_id: PositiveInt
    kind: Literal["issue", "comment"]
    item: PositiveInt
    url: str
    revision: list[str] = Field(min_length=2, max_length=2)
    created: Date
    actor: PositiveInt
    body: Hash | None


class Estimate(Strict):
    phase: Phase | Literal["total"]
    basis: Literal["proposed", "published", "unspecified"]
    hours: Annotated[str, Field(pattern=r"^\d+(\.\d+)?$")]
    line: PositiveInt


class Row(Strict):
    line: PositiveInt
    at: str
    phase: Phase | None
    event: Literal["start", "done", "other"]
    active: NonNegativeInt | None
    idle: NonNegativeInt | None


class Log(Strict):
    source: Reference
    rows: list[Row]


class Story(Strict):
    version: Literal["aitm.history.story/v1"] = Field(alias="schema")
    parser: Literal["timing-table/v1"]
    origin: Literal["imported"]
    number: PositiveInt
    title: str
    labels: list[str]
    state: Literal["closed", "open"]
    closed_at: Date | None
    outcome: str | None
    source: Reference
    estimates: list[Estimate]
    logs: list[Log]
    coverage: Coverage
    reasons: list[Reason]
    eligible: bool
    attempt: str | None
    actual_seconds: PositiveInt | None

    @model_validator(mode="after")
    def held(self):
        if (
            self.eligible
            or self.attempt is not None
            or self.actual_seconds is not None
            or self.coverage == "complete"
            or not self.reasons
        ):
            raise ValueError("v1 public source cannot prove eligibility")
        return self


class Counts(Strict):
    issues: PositiveInt
    pull_requests: NonNegativeInt
    excluded_issues: NonNegativeInt
    comments: NonNegativeInt
    excluded_comments: NonNegativeInt
    selected: NonNegativeInt
    estimates: NonNegativeInt
    eligible: Literal[0]
    held: PositiveInt
    coverage: dict[Coverage, PositiveInt]
    reasons: dict[Reason, PositiveInt]


class Summary(Strict):
    version: Literal["aitm.history.validation/v1"] = Field(alias="schema")
    capture: Hash
    records: Hash
    counts: Counts
    cutoff: Date


class Manifest(Strict):
    version: Literal["aitm.history.manifest/v1"] = Field(alias="schema")
    record_schema: Literal["aitm.history.story/v1"]
    parser: Literal["timing-table/v1"]
    source: Literal["kburson/ai-task-manager"]
    repository_id: Literal[1229884288]
    capture_schema: Literal["aitm.history.capture/v1"]
    dependencies: dict[str, str]
    record_digests: list[Hash]
    validation: Summary
    unsupported: list[str]
