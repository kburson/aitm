"""Versioned delivery evidence refuses unqualified archive and Git coordinates."""

from hashlib import sha256

import pytest

from aitm_core.delivery.observe import ArchiveObservation, observe_archive
from aitm_core.delivery.proofs import DeliveryReview
from aitm_core.delivery.record import _verified_fact, read_delivery_proof
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.source_review import DeliverableReviewSource


@pytest.fixture
def archive():
    target = DeliveryTarget(repository="fixture", ref="refs/heads/trunk")
    data = b"retained research bytes"
    digest = sha256(data).hexdigest()
    review = DeliveryReview(
        story=16,
        attempt="attempt-1",
        generation=2,
        review_id="archive-review",
        activation_event="activated",
        capsule_digest="a" * 64,
        policy_digest="b" * 64,
        activation_capture=None,
        reviewed=DeliverableReviewSource(
            kind="deliverable",
            scope="archive",
            path="research/report.md",
            digest=digest,
            baseline="pinned-baseline",
        ),
        proof_refs=("planning:review",),
    )
    observation = ArchiveObservation(
        target=target,
        digest=digest,
        content=data,
        authority="fixture-archive",
        proof_refs=("archive:bytes",),
    )
    return target, review, observation


def test_archive_receipt_round_trips_exact_bytes_and_event(archive):
    target, review, observation = archive
    result = observe_archive(review, target, lambda *_: observation)
    assert (
        result.status == "verified"
        and result.proof.archive_digest == review.reviewed.digest
    )
    proof = result.proof
    event = _verified_fact(proof)
    assert read_delivery_proof(proof.content, event) == proof
    assert read_delivery_proof(proof.content + b"\n", event) is None
    assert (
        read_delivery_proof(proof.content, event.model_copy(update={"generation": 3}))
        is None
    )


@pytest.mark.parametrize("changed", ["digest", "target", "content"])
def test_archive_requires_the_exact_approved_acceptance(archive, changed):
    target, review, observation = archive
    values = {
        "digest": "f" * 64,
        "content": b"changed archived bytes",
        "target": target.model_copy(update={"ref": "refs/heads/other"}),
    }
    wrong = observation.model_copy(update={changed: values[changed]})
    assert observe_archive(review, target, lambda *_: wrong).status == "refused"


def test_archive_is_unavailable_without_registered_observation(archive):
    target, review, _ = archive
    assert observe_archive(review, target, None).status == "unavailable"


def test_archive_proof_refuses_git_authority(archive):
    target, review, observation = archive
    result = observe_archive(review, target, lambda *_: observation)
    wire = result.proof.model_dump(by_alias=True)
    with pytest.raises(ValueError, match="disagrees with reviewed deliverable"):
        type(result.proof).model_validate(wire | {"authority": "ordinary-git"})
