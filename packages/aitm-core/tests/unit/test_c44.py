"""Retain typed usage and planning lineage without new lifecycle authority."""

from dataclasses import replace
from hashlib import sha256
from types import SimpleNamespace

import pytest

from aitm_core.events import core_reducers, fold
from aitm_core.ext.api import EventRegistration
from aitm_core.ext.ownership import ExtensionWriteAuthorizer
from aitm_core.ext.registry import load_extensions
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import LocalOutcome
from aitm_core.models.config import ExtensionConfig
from aitm_core.models.events import BackfillRecord, validate_envelope
from aitm_core.models.evidence import UsageRecorded
from aitm_core.models.lifecycle import Estimate
from aitm_core.models.operations import (
    AuthorityOrigin,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.outcomes import (
    CloseOutcomeInput,
    build_close_outcome,
    report_outcomes,
    triad,
)
from aitm_core.relationships import EventContext
from aitm_core.services import ServicePorts
from aitm_core.store.memory_backend import MemoryBackend
from aitm_core.usage import UsageObservation, UsageSource, ingest_usage
from tests.unit.test_c14_ownership import extension, owner
from tests.unit.test_c62 import TERMINAL, WORKFLOW
from tests.unit.test_c71_split import NOW, append_events

STORY = 51
PATH = story_event_path(STORY)
POLICY = "a" * 64
STAMP = "2026-12-08T12:00:00Z"
EVENT = "fixture.usage.recorded"
RECEIPT = dict(
    receipt_id="session:1",
    unit="provider-input-tokens",
    availability="partial",
    quantity=23,
    source_digest="b" * 64,
    proof_refs=("fixture:observation",),
)


def registry(*, enabled=True, version=1):
    policy = SimpleNamespace(
        config=SimpleNamespace(
            extensions=ExtensionConfig(enabled=("fixture",) if enabled else ())
        )
    )
    declaration = extension(
        "fixture",
        events=(EventRegistration(id=EVENT, version=version, model=UsageObservation),),
    )
    return load_extensions(policy, (declaration,))


def raw_story(initial=WORKFLOW):
    return append_events(
        b"",
        owner(None),
        STORY,
        "graduate",
        [
            (
                "core.story.graduated",
                {
                    "kind": "story",
                    "source_kind": "draft",
                    "source_id": "fixture:draft",
                    "source_digest": "d" * 64,
                    "issue": "fixture:51",
                    "initial_state": initial.model_dump(mode="json"),
                },
            ),
        ],
        policy=POLICY,
    )


def source(raw=None, allow=True):
    declarations = registry()

    def core(*_):
        return WriteAuthorization(allowed=allow, origin=AuthorityOrigin.REGISTERED)

    backend = MemoryBackend(
        {PATH: raw_story() if raw is None else raw},
        ports=ServicePorts(
            write_authorization=ExtensionWriteAuthorizer(declarations, core)
        ),
    )
    return UsageSource(
        backend=backend,
        snapshot=backend.snapshot(),
        story=STORY,
        context=EventContext("usage-1", owner(None), STAMP, POLICY),
        registry=declarations,
        extension="fixture",
        event_type=EVENT,
        version=1,
    )


def replay(view):
    raw = view.backend.read(view.backend.snapshot(), (PATH,))[PATH]
    return fold(raw.splitlines(keepends=True), core_reducers())


def test_typed_ingress_only_appends_usage_and_retries_without_write():
    bound = source()
    before = replay(bound)
    value = UsageObservation(**RECEIPT)
    result = ingest_usage(bound, value)
    assert result.command.local is LocalOutcome.COMPLETED, result.reason
    state = replay(bound)
    (observation,) = state.domains["evidence"].usage.values()
    assert observation.availability == "partial" and observation.quantity == 23
    assert observation.provenance.source_digest == RECEIPT["source_digest"]
    assert state.domains["lifecycle"] == before.domains["lifecycle"]
    assert set(state.domains["evidence"].facts) == {"core.usage.recorded"}
    current = bound.backend.snapshot()
    fresh = replace(
        bound, snapshot=current, context=replace(bound.context, operation="usage-retry")
    )
    assert ingest_usage(fresh, value).command.local is LocalOutcome.COMPLETED
    assert bound.backend.snapshot() == current
    assert ingest_usage(bound, value).command.local is LocalOutcome.COMPLETED
    assert bound.backend.snapshot() == current


@pytest.mark.parametrize(
    "changed",
    [
        {"source_digest": "f" * 64},
        {"quantity": 24},
        {"proof_refs": ("fixture:another",)},
        {"availability": "observed"},
    ],
)
def test_conflicting_receipt_cannot_append(changed):
    bound = source()
    assert (
        ingest_usage(bound, UsageObservation(**RECEIPT)).command.local
        is LocalOutcome.COMPLETED
    )
    current = bound.backend.snapshot()
    fresh = replace(
        bound, snapshot=current, context=replace(bound.context, operation="usage-2")
    )
    result = ingest_usage(fresh, UsageObservation(**(RECEIPT | changed)))
    assert result.command.local is LocalOutcome.CONFLICT
    assert bound.backend.snapshot() == current


def test_constrained_authority_and_cas_are_preserved():
    view = source()
    value = UsageObservation(**RECEIPT)
    assert (
        ingest_usage(
            replace(view, registry=registry(enabled=False)), value
        ).command.local
        is LocalOutcome.UNAVAILABLE
    )
    assert (
        ingest_usage(replace(view, version=2), value).command.local
        is LocalOutcome.UNAVAILABLE
    )
    assert (
        ingest_usage(
            replace(view, context=replace(view.context, owner=owner())), value
        ).command.local
        is LocalOutcome.REFUSED
    )
    denied = source(allow=False)
    assert ingest_usage(denied, value).command.local is LocalOutcome.REFUSED
    assert ingest_usage(view, value).command.local is LocalOutcome.COMPLETED
    stale = replace(view, context=replace(view.context, operation="usage-late"))
    late = UsageObservation(**(RECEIPT | {"receipt_id": "session:2"}))
    assert ingest_usage(stale, late).command.local is LocalOutcome.CONFLICT
    assert len(replay(view).domains["evidence"].usage) == 1


def test_old_and_unknown_evidence_retains_units_without_deriving_cost():
    old = UsageRecorded(
        producer="fixture",
        receipt_id="historical",
        unit="tokens",
        availability="estimated",
        quantity=9,
        proof_refs=(),
    )
    raw = append_events(
        raw_story(),
        owner(None),
        STORY,
        "old-receipt",
        [
            ("core.usage.recorded", old.model_dump(mode="json", exclude_none=True)),
        ],
        policy=POLICY,
    )
    view = source(raw)
    unknown = UsageObservation(
        **(RECEIPT | {"availability": "unknown", "quantity": None})
    )
    assert ingest_usage(view, unknown).command.local is LocalOutcome.COMPLETED
    state = replay(view)
    assert state.domains["evidence"].usage["fixture", "historical"] == old
    snapshot = view.backend.snapshot()
    result = report_outcomes(view.backend, snapshot, (STORY,))
    assert result.snapshot == snapshot
    assert {item.quantity for item in result.stories[0].usage} == {None, 9}
    assert not result.stories[0].complete_effort
    assert result.stories[0].close_outcomes == ()


def test_triad_preserves_separate_phases_and_revisions():
    phases = [("refine", 2.0), ("plan", 3.0), ("jit", 4.0), ("plan", 2.5)]
    events = [
        (
            "core.estimate.set",
            Estimate(
                phase=phase,
                agent_hours=amount,
                size="S",
                priority="P1",
                source=f"reviewed:{sequence}",
                rationale="fixture",
            ).model_dump(mode="json"),
        )
        for sequence, (phase, amount) in enumerate(phases)
    ]
    raw = append_events(
        raw_story(), owner(None), STORY, "planning", events, policy=POLICY
    )
    result = triad(raw)
    assert [
        result.refine.agent_hours,
        result.plan.agent_hours,
        result.jit.agent_hours,
    ] == [2.0, 2.5, 4.0]
    assert [item.agent_hours for item in result.estimate_history] == [
        2.0,
        3.0,
        4.0,
        2.5,
    ]
    assert not result.complete_effort


def close_history(*, delivered, measured, partial=False):
    candidate = SourceSnapshot(commit="1" * 40, tree="2" * 40)
    raw = append_events(
        raw_story(),
        owner(None),
        STORY,
        "plan",
        [
            (
                "core.estimate.set",
                Estimate(
                    phase=phase, agent_hours=3.0, size="S", priority="P1"
                ).model_dump(mode="json"),
            )
            for phase in ("refine", "plan", "jit")
        ],
        policy=POLICY,
    )
    raw = append_events(
        raw,
        owner(None),
        STORY,
        "attempt",
        [
            (
                "core.attempt.started",
                {
                    "attempt": "implementation",
                    "generation": 1,
                    "source": candidate.model_dump(mode="json"),
                    "binding": "fixture",
                    "plan_generation": 1,
                    "allowance_millis": 10_800_000,
                },
            ),
            (
                "core.attempt.clock.changed",
                {
                    "attempt": "implementation",
                    "generation": 1,
                    "cause_event_id": "attempt:1",
                    "from": None,
                    "to": "active",
                    "observed_at": NOW,
                    "used_millis": 0,
                },
            ),
        ],
        policy=POLICY,
    )
    if delivered:
        raw = append_events(
            raw,
            owner(None),
            STORY,
            "delivery",
            [
                (
                    "core.delivery.verified",
                    {
                        "attempt": "implementation",
                        "generation": 1,
                        "source": candidate.model_dump(mode="json"),
                        "deliverable_digest": None,
                        "target": "refs/heads/trunk",
                        "result_ref": "3" * 40,
                        "result_digest": "c" * 64,
                        "method": "merge",
                        "proof_refs": ["proof:merge"],
                        "receipt_digest": "d" * 64,
                    },
                ),
            ],
            policy=POLICY,
        )
    disposition = "delivered" if delivered else "unverified"
    references = ("delivery:delivery:1",) if delivered else ()
    outcome = build_close_outcome(
        CloseOutcomeInput(
            TERMINAL,
            disposition,
            measured,
            not partial,
            references,
            ("Retain the result tree.",),
        )
    )
    return append_events(
        raw,
        owner(None),
        STORY,
        "close",
        [
            (
                "core.signoff.recorded",
                {
                    "retro": ".aitm/stories/000/51/retro/close.md",
                    "confidence": 5,
                    "verdict": "delivered" if delivered else "not-delivered",
                    "by": {"kind": "agent"},
                },
            ),
            ("core.outcome.recorded", outcome.model_dump(mode="json")),
            (
                "core.state.changed",
                {
                    "from": WORKFLOW.model_dump(mode="json"),
                    "to": TERMINAL.model_dump(mode="json"),
                    "edge": {
                        "id": "fixture.close",
                        "workflow_id": TERMINAL.workflow_id,
                        "revision": TERMINAL.revision,
                        "source": WORKFLOW.state_id,
                        "target": TERMINAL.state_id,
                        "kind": "terminal",
                    },
                    "mode": "enforce",
                    "attempt": "implementation",
                    "disposition": disposition,
                },
            ),
        ],
        policy=POLICY,
    )


def as_backfilled(raw):
    prefix = b""
    for index, row in enumerate(raw.splitlines(keepends=True)):
        event = validate_envelope(row)
        changes = {"prior_log_digest": sha256(prefix).hexdigest()}
        if index == 0:
            changes["backfill"] = BackfillRecord(
                recorded_at=STAMP,
                by=owner(None).actor,
                source=".aitm/legacy.md",
                source_digest="a" * 64,
            )
        prefix += (
            event.model_copy(update=changes).model_dump_json(exclude_none=True).encode()
            + b"\n"
        )
    return prefix


@pytest.mark.parametrize(
    ("delivered", "measured", "partial", "imported", "qualified"),
    [
        (True, 3_600_000, False, False, True),
        (True, 3_600_000, True, False, False),
        (True, None, False, False, False),
        (False, 3_600_000, False, False, False),
        (True, 3_600_000, False, True, False),
    ],
)
def test_close_retains_exact_source_and_effort_qualification(
    delivered, measured, partial, imported, qualified
):
    raw = close_history(delivered=delivered, measured=measured, partial=partial)
    result = triad(as_backfilled(raw) if imported else raw)
    (close,) = result.close_outcomes
    assert close.attempted.commit == "1" * 40
    assert close.outcome.lessons == ("Retain the result tree.",)
    assert close.outcome.actual_agent_hours == (1.0 if measured is not None else None)
    if delivered:
        assert close.delivered.source == close.attempted
        assert close.delivered.result_ref == "3" * 40
    else:
        assert close.delivered is None
    assert result.complete_effort is qualified


def test_forged_quantity_and_receipt_source_do_not_write():
    view = source()
    value = UsageObservation(**RECEIPT)
    invalid = value.model_copy(update={"availability": "unknown"})
    assert ingest_usage(view, invalid).command.local is LocalOutcome.REFUSED
    assert view.backend.snapshot() == view.snapshot


def test_duplicate_wire_events_do_not_duplicate_estimate_history():
    estimate = Estimate(phase="plan", agent_hours=2, size="S", priority="P1")
    raw = append_events(
        raw_story(),
        owner(None),
        STORY,
        "plan",
        [("core.estimate.set", estimate.model_dump(mode="json"))],
        policy=POLICY,
    )
    duplicate = raw.splitlines(keepends=True)[-1]
    assert triad(raw + duplicate).estimate_history == (estimate,)


def test_outcome_without_same_operation_terminal_transition_is_incomplete():
    raw = close_history(delivered=True, measured=3_600_000)
    events = raw.splitlines(keepends=True)
    terminal = validate_envelope(events[-1])
    assert terminal.type == "core.state.changed"
    events[-1] = (
        terminal.model_copy(update={"operation_id": "another"})
        .model_dump_json()
        .encode()
    )
    status = triad(b"".join(events))
    assert status.close_outcomes[0].delivered is None
    assert not status.complete_effort
