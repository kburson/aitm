"""Exercise atomic graduation and relationship operations against real Git."""

from dataclasses import replace
from datetime import UTC, datetime
from hashlib import sha256
from json import dumps, loads

from aitm_core.drafts import CreateEntity, Intake
from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import AttemptStarted, ClockChanged, SourceSnapshot
from aitm_core.models.binding import EntityRef
from aitm_core.models.events import EventActor, validate_envelope
from aitm_core.models.operations import (
    AuthorityOrigin,
    OperationCategory,
    OperationOwner,
    PreflightOutcome,
    PreflightResult,
)
from aitm_core.relationships import EventContext
from aitm_core.services import ServicePorts, preflight_policy
from tests.integration.test_c08 import DEFAULT, WORKFLOW, commit_file, git
from tests.unit.test_c90_profile import WORKFLOW as PROFILE

STAMP = "2026-11-27T12:00:00Z"
OWNER = OperationOwner(actor=EventActor(kind="tool", harness="fixture"))


def install_profile(topology):
    commit_file(
        topology.code, WORKFLOW, PROFILE.replace('"plan"', '"backlog"').encode()
    )
    git(topology.code, "push", "-q", "origin", f"HEAD:{DEFAULT}")


def create_draft(installation, title):
    repo = installation.repository
    policy = preflight_policy(installation).policy
    assert policy is not None
    created = Intake(
        installation,
        repo.tip(),
        policy.source.digest,
        OWNER,
        datetime(2026, 11, 27, tzinfo=UTC),
    ).create_draft(CreateEntity(title, "Original draft body\n"))
    assert created.command.publication == "verified"
    return EntityRef(identity=created.identity, document=created.document)


def with_attempt(raw, story, *, source=None, generation=1):
    context = EventContext("fixture-attempt", OWNER, STAMP, "a" * 64)
    opened = (
        context.encode(
            story,
            "core.attempt.started",
            fold(raw.splitlines(keepends=True), core_reducers()),
            AttemptStarted(
                attempt="fixture-attempt",
                generation=generation,
                plan_generation=generation,
                source=source or SourceSnapshot(commit="b" * 40, tree="c" * 40),
                binding="fixture-binding",
                allowance_millis=3000,
            ),
            "open",
        )
        + b"\n"
    )
    # The open event requires its clock in the same batch. Capture its prefix
    # using the already-validated input and the exact open envelope bytes.
    tail = fold(raw.splitlines(keepends=True), core_reducers())
    started = validate_envelope(opened)
    after_open = replace(
        tail,
        next_sequence=started.sequence + 1,
        prior_log_digest=sha256(raw + opened).hexdigest(),
    )
    clock = context.encode(
        story,
        "core.attempt.clock.changed",
        after_open,
        ClockChanged(
            attempt="fixture-attempt",
            generation=generation,
            cause_event_id=started.id,
            **{"from": None, "to": "active"},
            observed_at=datetime.fromisoformat(STAMP),
            used_millis=0,
        ),
        "clock",
    )
    clock = loads(clock)
    clock["data"]["from"] = None
    return raw + opened + dumps(clock, separators=(",", ":")).encode() + b"\n"


def graduation_preflight(calls, outcome=PreflightOutcome.PASSED):
    def check(context):
        assert context.operation.category == OperationCategory.NORMAL
        assert context.operation.intent.kind == "core.graduated"
        assert tuple(attempt.started.attempt for attempt in context.attempts) == (
            "fixture-attempt",
        )
        calls.append(context.operation.operation_id)
        return PreflightResult(outcome=outcome, origin=AuthorityOrigin.FIXTURE)

    return ServicePorts(attempt_preflight=check)
