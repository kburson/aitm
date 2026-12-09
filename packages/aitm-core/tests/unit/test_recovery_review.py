"""Recovery review preserves the original stopped clock and explicit proof scope."""

from aitm_core.models.common import LocalOutcome


def test_recovery_review_holds_have_exact_typed_outcomes():
    from aitm_core.reviews.recovery import RecoveryReviewHold

    assert RecoveryReviewHold("proof-unavailable").outcome == LocalOutcome.UNAVAILABLE
    assert RecoveryReviewHold("publication-pending").outcome == LocalOutcome.UNAVAILABLE
    assert RecoveryReviewHold("proof-conflict").outcome == LocalOutcome.REFUSED
    assert RecoveryReviewHold("live-authority-refused").outcome == LocalOutcome.REFUSED
    assert RecoveryReviewHold("review-superseded").outcome == LocalOutcome.REFUSED


def test_stopped_reconstruction_is_registered_as_separate_evidence():
    from aitm_core.reducers.evidence import evidence_schemas

    assert (
        evidence_schemas()["core.review.reconstructed"].__name__
        == "ReviewReconstructed"
    )


def test_cli_preserves_published_recovery_completion_identity(monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_core.cli import evidence
    from aitm_core.models.common import CommandResult, PublicationOutcome

    command = CommandResult(
        operation_id="retained-c38-projection",
        local=LocalOutcome.COMPLETED,
        publication=PublicationOutcome.VERIFIED,
        evidence=("projection-row",),
    )
    monkeypatch.setattr(evidence, "Repository", Mock())
    monkeypatch.setattr(
        evidence, "_active_installation", Mock(return_value=(object(), None))
    )
    monkeypatch.setattr(evidence, "Workspace", Mock())
    monkeypatch.setattr(
        evidence,
        "reconcile_evidence",
        Mock(
            return_value=SimpleNamespace(
                activation=None, recovery_command=command, spike=False, evidence=None
            )
        ),
    )

    assert (
        evidence.handle(
            ("evidence", "reconcile"),
            (
                "--story",
                "17",
                "--binding",
                "exact",
                "--generation",
                "3",
                "--session",
                "recover",
            ),
        )
        == command
    )
