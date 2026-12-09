"""Recovery observes real delivery and preserves independently authenticated closes."""

from types import SimpleNamespace

import pytest

from aitm_core.delivery.proofs import DeliveryReview
from aitm_core.models.source_review import CodeReviewSource


def ordinary_review(**extra):
    return DeliveryReview(
        story=16,
        attempt="old-attempt",
        generation=3,
        review_id="review",
        activation_event="actual-activation",
        capsule_digest="a" * 64,
        policy_digest="b" * 64,
        activation_capture="c" * 64,
        reviewed=CodeReviewSource(
            kind="code",
            repository="repository",
            scope="refs/heads/trunk",
            base="a" * 40,
            head="b" * 40,
            tree="c" * 40,
            input_manifest="d" * 64,
        ),
        proof_refs=("manifest",),
        **extra,
    )


def test_recovery_delivery_wire_is_additive_and_keeps_original_activation():
    from aitm_core.delivery.proofs import RecoveryDeliveryReference

    assert "recovery" not in ordinary_review().model_dump()
    reference = RecoveryDeliveryReference(
        authority_id="authority",
        close_event="old-close",
        reopen_event="reopen",
        holder_event="holder",
        binding="binding",
        disposition_event="projection",
        mode="restored",
    )
    review = ordinary_review(recovery=reference)
    assert DeliveryReview.model_validate_json(review.model_dump_json()) == review
    assert review.activation_event != reference.disposition_event


@pytest.mark.parametrize(
    ("mode", "clock", "allowed"),
    [
        ("activated", "review-stopped", True),
        ("restored", "terminal-closed", True),
        ("activated", "terminal-closed", False),
        ("restored", "review-stopped", False),
        ("restored", "active", False),
    ],
)
def test_recovery_close_clock_requires_the_proven_mode(mode, clock, allowed):
    from aitm_core.delivery.recovery import recovery_clock_eligible

    assert recovery_clock_eligible(mode, clock) is allowed


def test_frozen_closeout_reader_rejects_an_invalid_exclusive_cutoff():
    from aitm_core.delivery.recovery import (
        RecoveryCloseoutHold,
        read_recovery_closeouts,
    )

    result = read_recovery_closeouts(
        object(),
        snapshot=object(),
        state=SimpleNamespace(next_sequence=7),
        subject=object(),
        before_sequence=8,
    )
    assert result == RecoveryCloseoutHold("proof-conflict")
