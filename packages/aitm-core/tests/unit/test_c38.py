"""Source review activation uses durable capsule evidence and current authority."""

from dataclasses import replace
from hashlib import sha256
from json import dumps

import pytest

from aitm_core.models.source_review import SourceFinding
from aitm_core.reviews.source import ReviewCapsule, validate_outstanding
from aitm_core.reviews.source_record import SourceReviewRefusal
from tests.unit.test_c73 import review as review


def test_capsule_round_trips_exact_evidence(review):
    payload, responses, history, _ = review
    raw = dumps(payload, indent=1).encode()
    path, response = next(iter(responses.items()))
    capsule = ReviewCapsule(
        record=raw,
        files={path: response},
        source_bytes=history.source_bytes,
        identities=history.identities,
        execution_id="retained-managed-run",
        execution_proof="verification-receipt:exact",
        policy_digest=sha256(b"policy").hexdigest(),
    )
    assert ReviewCapsule.model_validate_json(capsule.model_dump_json()) == capsule
    assert capsule.record == raw
    assert (
        replace(history, source_bytes=b"altered").source_bytes != capsule.source_bytes
    )


@pytest.mark.parametrize(
    "findings",
    [
        (),
        (SourceFinding(finding_id="F1", required=False, disposition="resolved"),),
        (SourceFinding(finding_id="F1", required=True, disposition="open"),),
    ],
)
def test_pass_cannot_drop_an_outstanding_required_finding(findings):
    original = SourceFinding(finding_id="F1", required=True, disposition="open")
    with pytest.raises(SourceReviewRefusal, match="F1"):
        validate_outstanding((original,), findings)


def test_pass_can_dispose_an_outstanding_finding():
    original = SourceFinding(finding_id="F1", required=True, disposition="open")
    validate_outstanding(
        (original,), (original.model_copy(update={"disposition": "resolved"}),)
    )


def test_recovered_effective_review_pins_current_manifest(review):
    from aitm_core.models.attempts import SourceSnapshot
    from aitm_core.models.evidence import ReviewActivated
    from aitm_core.reviews.activation import _activation_source_matches

    _, _, history, _ = review
    original = history.source
    current = original.model_copy(update={"input_manifest": "a" * 64})
    active = ReviewActivated(
        review_id="earlier-pass",
        attempt="attempt-1",
        generation=4,
        reviewed_generation=3,
        activation_capture=current.input_manifest,
        source=SourceSnapshot(commit=original.head, tree=original.tree),
        policy_digest="b" * 64,
        proof_refs=("proof",),
        reason="qualified",
    )
    assert _activation_source_matches(active, original, current)
    assert not _activation_source_matches(active, original, original)
    assert not _activation_source_matches(
        active, original, current.model_copy(update={"input_manifest": "c" * 64})
    )
    assert not _activation_source_matches(
        active, original, current.model_copy(update={"base": "f" * 40})
    )


def test_implementation_handoff_refuses_an_effective_review_clock():
    from aitm_core.events import core_reducers, fold
    from aitm_core.reducers.attempts import AttemptIntegrityError, fold_attempt
    from aitm_core.reducers.evidence import fold_evidence
    from tests.unit.test_c55 import START, clock, records
    from tests.unit.test_c608_binding import replacement, started

    events = records(
        (started("first", 1),), (START, clock("e2", None, "active")), replacement()
    )
    state = fold(events[:-3], core_reducers())
    attempts = state.domains["attempts"]
    prior = attempts.attempts["a1"].model_copy(
        update={
            "clocks": (
                *attempts.attempts["a1"].clocks,
                attempts.attempts["a1"]
                .clocks[-1]
                .model_copy(update={"to_mode": "review-stopped"}),
            )
        }
    )
    state = replace(
        state,
        domains={
            **state.domains,
            "attempts": attempts.model_copy(update={"attempts": {"a1": prior}}),
        },
    )
    ended, successor, rebound = events[-3:]
    state = fold_evidence(fold_evidence(state, ended), successor)
    with pytest.raises(AttemptIntegrityError, match="exact active predecessor"):
        fold_attempt(state, rebound)


@pytest.mark.parametrize(
    "defect", ["retired-alias", "unmapped-reviewer", "incomplete-history"]
)
def test_c38_uses_authoritative_implementers_from_every_generation(review, defect):
    from dataclasses import asdict
    from types import SimpleNamespace

    from aitm_core.events import core_reducers, fold
    from aitm_core.reviews.activation import ReviewUnavailable, _validate
    from aitm_core.reviews.topology import IdentityBinding, IdentityMapping, Participant
    from tests.unit.test_c55 import START, clock, records
    from tests.unit.test_c608_binding import replacement, started

    payload, responses, history, policy = review
    ready = records(
        (started("first", 1),), (START, clock("e2", None, "active")), replacement()
    )
    state = fold(ready, core_reducers())
    attempt = state.domains["attempts"].attempts["a1"]
    first = Participant("declared", "first", "agent")
    second = Participant("declared", "second", "agent")
    reviewer = Participant("reviewed", "former-alias", "agent")
    identities = [
        IdentityBinding(first, "first", "writer"),
        IdentityBinding(second, "second", "writer"),
    ]
    if defect != "unmapped-reviewer":
        identities.append(
            IdentityBinding(
                reviewer, "first" if defect == "retired-alias" else "reviewer", "writer"
            )
        )
    if defect == "incomplete-history":
        attempt = attempt.model_copy(update={"initial_implementation_event": None})
    payload.update(
        story=7,
        attempt="a1",
        generation=2,
        implementations=[asdict(first), asdict(second)],
    )
    payload["reviewer"]["participant"] = asdict(reviewer)
    view = SimpleNamespace(
        story=7,
        state=state,
        attempt=attempt,
        policy=SimpleNamespace(
            config=SimpleNamespace(review=SimpleNamespace(source=policy))
        ),
        binding=SimpleNamespace(anchor=SimpleNamespace(store_uuid="store")),
        capsules={},
    )
    expected = {
        "retired-alias": (SourceReviewRefusal, "same"),
        "unmapped-reviewer": (SourceReviewRefusal, "unknown"),
        "incomplete-history": (ReviewUnavailable, "history"),
    }[defect]
    with pytest.raises(expected[0], match=expected[1]):
        _validate(
            view,
            history.source,
            dumps(payload).encode(),
            responses,
            IdentityMapping("observed identity", tuple(identities)),
            history.source_bytes,
        )
