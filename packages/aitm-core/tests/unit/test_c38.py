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
