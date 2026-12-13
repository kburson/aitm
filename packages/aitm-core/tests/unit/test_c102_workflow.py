"""Exercise the installed Review rework transaction with a seeded Git observations."""

from datetime import datetime

from aitm_core.cli.lifecycle import handle
from aitm_core.models.attempts import ClockChanged
from aitm_core.models.common import LocalOutcome, PublicationOutcome
from aitm_core.models.evidence import ExpansionReservationResolved, ExpansionReserved
from aitm_core.models.operations import story_event_path
from aitm_core.models.source_review import SourceFinding, SourceReviewRecord
from aitm_core.relationships import EventContext, read_graph
from aitm_core.reviews.source import ReviewCapsule, capsule_path
from aitm_core.rules.expansion import _reservation
from aitm_core.rules.trips import current_attempt
from aitm_core.services import ServicePorts
from tests.integration.test_c28 import PROFILE
from tests.integration.test_c42 import append_fixture, publish_fixture
from tests.support.c41 import delivery_boundary as delivery_boundary
from tests.unit.test_c15 import OWNER, STAMP

REWORK = b"""
[[edges]]
from = "review"
to = "dev"
kind = "rework"
guards = ["core.review.rework-authorized"]
operation = "core.attempt.resume-for-rework"
"""


def seed_consumed_expansion(repo, binding, policy):
    snapshot = repo.tip()
    graph = read_graph(repo, snapshot)
    context = EventContext(
        "c102-consumed-expansion", OWNER, STAMP, policy.source.digest
    )
    coords = dict(attempt=binding.attempt, generation=binding.generation)
    rows = [
        (
            "core.expansion.reserved",
            ExpansionReserved(
                **coords,
                reservation="consumed",
                intent="fixture-expansion",
                holder=binding.identity,
            ),
            "reserve",
        ),
        (
            "core.attempt.clock.changed",
            ClockChanged(
                **coords,
                cause_event_id=f"{context.operation}:reserve:16",
                **{"from": "active", "to": "expansion-paused"},
                observed_at=datetime.fromisoformat(STAMP),
                used_millis=0,
            ),
            "pause",
        ),
        (
            "core.expansion.reservation-resolved",
            ExpansionReservationResolved(
                **coords,
                reservation="consumed",
                disposition="no-child",
                proof_refs=("fixture-nonissuance",),
            ),
            "resolve",
        ),
        (
            "core.attempt.clock.changed",
            ClockChanged(
                **coords,
                cause_event_id=f"{context.operation}:resolve:16",
                **{"from": "expansion-paused", "to": "active"},
                observed_at=datetime.fromisoformat(STAMP),
                used_millis=0,
            ),
            "resume",
        ),
    ]
    publish_fixture(
        repo,
        snapshot,
        {story_event_path(16): append_fixture(context, graph, 16, rows)},
        context.operation,
    )


def test_installed_rework_restarts_effective_clock_and_retains_review_history(delivery):
    boundary = delivery(
        profile=PROFILE + REWORK,
        seed_attempt=seed_consumed_expansion,
        findings=(
            SourceFinding(
                finding_id="older-required", required=True, disposition="resolved"
            ),
        ),
    )
    authority = boundary.authority
    repository = boundary.repo
    coordinates = (
        "16",
        "--binding",
        authority.binding,
        "--generation",
        str(authority.generation),
        "--session",
        authority.session,
    )

    def state():
        return read_graph(repository, repository.tip()).states[16]

    before = state()
    old = current_attempt(before)
    consumed = _reservation(before, old)
    assert consumed.reservation == "consumed"
    path = capsule_path(16, "pass")
    retained_review = repository.read_blobs(repository.tip().tree, (path,))[path]
    capsule = ReviewCapsule.model_validate_json(retained_review)
    approved = SourceReviewRecord.model_validate_json(capsule.record)
    assert approved.findings == (
        SourceFinding(
            finding_id="older-required", required=True, disposition="resolved"
        ),
    )
    assert old.clock_mode == "review-stopped"
    assert before.domains["evidence"].effective_reviews
    held = handle(("demote",), coordinates, ports=ServicePorts())
    assert held.local == LocalOutcome.REFUSED
    assert state().prior_log_digest == before.prior_log_digest
    result = handle(
        ("demote",),
        (*coordinates, "--reason", "The review proof is stale."),
        ports=ServicePorts(),
    )
    assert (result.local, result.publication) == (
        LocalOutcome.COMPLETED,
        PublicationOutcome.VERIFIED,
    ), result
    resumed = state()
    assert resumed.domains["lifecycle"].workflow_state.state_id == "dev"
    now = current_attempt(resumed)
    assert (now.started, now.generation, now.used_millis, now.allowance_millis) == (
        old.started,
        old.generation,
        old.used_millis,
        old.allowance_millis,
    )
    assert now.clock_mode == "active"
    assert _reservation(resumed, now) == consumed
    assert (
        repository.read_blobs(repository.tip().tree, (path,))[path] == retained_review
    )
    evidence = resumed.domains["evidence"]
    assert not evidence.effective_reviews
    assert evidence.reviews == before.domains["evidence"].reviews
    assert len(evidence.facts["core.review.invalidated"]) == 1
    assert resumed.domains["lifecycle"].transitions[-1].attempt == old.started.attempt
    replay = handle(
        ("demote",),
        (*coordinates, "--reason", "Duplicate rework"),
        ports=ServicePorts(),
    )
    assert replay.local == LocalOutcome.REFUSED
    assert state().prior_log_digest == resumed.prior_log_digest
