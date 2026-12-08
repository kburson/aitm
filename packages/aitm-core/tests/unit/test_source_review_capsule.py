"""Reject incoherent autonomous source review evidence before intake."""

from hashlib import sha256
from json import dumps
from types import SimpleNamespace

import pytest

from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.evidence import ReviewRecorded
from aitm_core.models.source_review import SourceFinding, SourceReviewRecord
from aitm_core.reviews import source
from aitm_core.reviews.source_record import SourceReviewRefusal
from tests.unit.test_c73 import review as review


@pytest.fixture
def retained_review(review):
    payload, files, history, _ = review
    capsule = source.ReviewCapsule(
        record=dumps(payload).encode(),
        files=files,
        source_bytes=history.source_bytes,
        identities=history.identities,
        execution_id="independent-execution",
        execution_proof="execution:qualified",
        policy_digest="a" * 64,
    )
    fact = ReviewRecorded(
        attempt=history.attempt,
        generation=history.generation,
        source=SourceSnapshot(commit=history.source.head, tree=history.source.tree),
        verdict="pass",
        review_id=payload["record_id"],
        reviewer_ref="reviewer",
        proof_refs=(capsule.execution_proof,),
        capsule_digest=capsule.digest,
    )
    return capsule, fact


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("missing", "missing or changed"),
        ("verdict mismatch", "capsule disagrees with its event"),
        ("source mismatch", "capture or execution disagrees"),
        ("unbound execution", "capture or execution disagrees"),
    ],
)
def test_capsule_requires_exact_bytes_event_source_and_execution(
    retained_review, case, reason
):
    capsule, fact = retained_review
    assert source.read_capsule(capsule.content, fact) == capsule
    content = capsule.content
    if case == "missing":
        content = None
    elif case == "verdict mismatch":
        fact = fact.model_copy(update={"verdict": "changes"})
    elif case == "source mismatch":
        fact = fact.model_copy(
            update={"source": fact.source.model_copy(update={"commit": "5" * 40})}
        )
    else:
        fact = fact.model_copy(update={"proof_refs": ("execution:another",)})
    with pytest.raises(SourceReviewRefusal, match=reason):
        source.read_capsule(content, fact)


def test_review_ledger_keeps_only_required_findings_still_open(retained_review):
    capsule, _ = retained_review
    record = SourceReviewRecord.model_validate_json(capsule.record)
    first = SourceFinding(finding_id="first", required=True, disposition="open")
    second = SourceFinding(finding_id="second", required=True, disposition="open")
    advisory = SourceFinding(finding_id="advisory", required=False, disposition="open")
    previous = record.model_copy(update={"findings": (first, second, advisory)})
    later = record.model_copy(
        update={
            "findings": (
                first.model_copy(update={"disposition": "resolved"}),
                advisory.model_copy(update={"disposition": "accepted"}),
            )
        }
    )
    assert source.outstanding((previous, later)) == (second,)


@pytest.mark.parametrize(
    "case", ["guard", "extra write", "deleted capsule", "other event", "invalid event"]
)
def test_clock_neutral_review_intake_refuses_side_effects_and_non_verdict_events(
    case, monkeypatch
):
    write = SimpleNamespace(content=b"candidate")
    append = SimpleNamespace(records=(b"event",))
    operation = SimpleNamespace(
        change=SimpleNamespace(writes=(write,), events=(append,)),
        owner=SimpleNamespace(extension=None),
        guards=(),
        pending_actions=(),
    )
    if case == "guard":
        operation.guards = ("guard",)
    elif case == "extra write":
        operation.change.writes += (SimpleNamespace(content=b"unrelated"),)
    elif case == "deleted capsule":
        write.content = None

    def read_event(raw):
        assert raw == b"event"
        if case == "invalid event":
            raise ValueError("invalid event")
        assert case == "other event"
        return SimpleNamespace(type="core.review.activated")

    monkeypatch.setattr(source, "validate_envelope", read_event)
    assert not source.qualified_review_intake(operation)


def test_capsule_file_is_bound_to_story_and_hashed_review_id(retained_review):
    _, fact = retained_review
    digest = sha256(fact.review_id.encode()).hexdigest()
    assert source.capsule_path(77, fact.review_id).endswith(
        f"/source-review/{digest}.json"
    )
