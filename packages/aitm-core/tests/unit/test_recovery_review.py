"""Recovery review preserves the original stopped clock and explicit proof scope."""

from aitm_core.models.common import LocalOutcome
from tests.unit.test_c73 import review as review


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


def test_reconstruction_batch_preserves_single_event_even_with_other_valid_fact():
    from types import SimpleNamespace

    import pytest

    from aitm_core.reducers.evidence import EvidenceIntegrityError, validate_core_batch
    from aitm_core.reviews.recovery import RECONSTRUCTED, RECORDED

    projection = SimpleNamespace(id="projection", type=RECONSTRUCTED, data={})
    other = SimpleNamespace(id="verdict", type=RECORDED, data={})
    validate_core_batch((projection,))
    with pytest.raises(EvidenceIntegrityError, match="standalone"):
        validate_core_batch((projection, other))


def test_current_and_frozen_readers_keep_missing_and_conflict_typed(monkeypatch):
    from unittest.mock import Mock

    from aitm_core.reviews import recovery

    original = Mock(side_effect=ValueError("contradictory immutable proof"))
    monkeypatch.setattr(recovery, "_historic", original)
    assert (
        recovery.read_recovery_review_basis(
            object(),
            snapshot=object(),
            state=object(),
            subject=object(),
            before_sequence=1,
        ).code
        == "proof-conflict"
    )
    monkeypatch.setattr(recovery, "_historic", Mock(side_effect=FileNotFoundError))
    assert (
        recovery.read_recovery_review_basis(
            object(),
            snapshot=object(),
            state=object(),
            subject=object(),
            before_sequence=1,
        ).code
        == "proof-unavailable"
    )
    live = Mock(side_effect=recovery.RecoveryReviewHold("live-authority-refused"))
    monkeypatch.setattr(recovery, "_current", live)
    assert (
        recovery.qualify_current_recovery_review_basis(
            object(),
            checked=object(),
            snapshot=object(),
            state=object(),
            binding=object(),
        ).code
        == "live-authority-refused"
    )
    live.side_effect = recovery.RecoveryReviewHold("publication-pending")
    assert (
        recovery.qualify_current_recovery_review_basis(
            object(),
            checked=object(),
            snapshot=object(),
            state=object(),
            binding=object(),
        ).code
        == "publication-pending"
    )


def test_later_same_generation_changes_only_supersede_within_cutoff():
    from types import SimpleNamespace

    from aitm_core.reviews import recovery

    subject = SimpleNamespace(generation=3)
    old = SimpleNamespace(
        sequence=12,
        type=recovery.RECORDED,
        data={"attempt": "accepted", "generation": 2, "verdict": "changes"},
    )
    passed = SimpleNamespace(
        sequence=13,
        type=recovery.RECORDED,
        data={"attempt": "accepted", "generation": 3, "verdict": "pass"},
    )
    changes = SimpleNamespace(
        sequence=15,
        type=recovery.RECORDED,
        data={"attempt": "accepted", "generation": 3, "verdict": "changes"},
    )
    assert not recovery._before_effect_superseded(
        (old, passed, changes), subject, "accepted", 15
    )
    assert recovery._before_effect_superseded(
        (old, passed, changes), subject, "accepted", 14
    )
    assert not recovery._before_effect_superseded(
        (old, passed), subject, "accepted", 10
    )


def test_fresh_activation_wire_excludes_ordinary_or_earlier_admission():
    from copy import deepcopy

    import pytest
    from pydantic import ValidationError

    from aitm_core.models.evidence import ReviewActivated

    payload = {
        "review_id": "fresh",
        "attempt": "existing",
        "generation": 3,
        "source": {"commit": "a" * 40, "tree": "b" * 40},
        "activation_capture": "c" * 64,
        "policy_digest": "d" * 64,
        "proof_refs": ["record"],
        "reason": "Independent pass",
        "recovery_admission": {
            "authority_id": "exact-authority",
            "close_event": "old-close",
            "reopen_event": "issued",
            "holder_event": "consumed",
            "binding": "new",
            "verification_event": "effective",
            "recorded_event": "pass",
            "capsule_digest": "e" * 64,
        },
    }
    from json import dumps

    assert (
        ReviewActivated.model_validate_json(dumps(payload)).recovery_admission.binding
        == "new"
    )
    earlier = deepcopy(payload) | {"reviewed_generation": 2}
    with pytest.raises(ValidationError, match="incompatible"):
        ReviewActivated.model_validate_json(dumps(earlier))
    stripped = {
        key: value for key, value in payload.items() if key != "recovery_admission"
    }
    assert (
        "recovery_admission"
        not in ReviewActivated.model_validate_json(dumps(stripped)).model_dump()
    )


def test_recovery_cli_returns_exact_pending_result(monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_core.cli import evidence
    from aitm_core.models.common import CommandResult, PublicationOutcome

    command = CommandResult(
        operation_id="same-projection",
        local=LocalOutcome.COMPLETED,
        publication=PublicationOutcome.PENDING,
        evidence=("publication-pending",),
    )
    monkeypatch.setattr(evidence, "Repository", Mock())
    monkeypatch.setattr(
        evidence, "_active_installation", Mock(return_value=(object(), None))
    )
    monkeypatch.setattr(evidence, "Workspace", Mock())
    monkeypatch.setattr(
        evidence,
        "reconcile_evidence",
        Mock(return_value=SimpleNamespace(recovery_command=command)),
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


def test_recovery_independence_and_response_integrity_reuse_c73(review, monkeypatch):
    from dataclasses import replace
    from json import dumps
    from types import SimpleNamespace
    from unittest.mock import Mock

    import pytest

    from aitm_core.reviews import recovery
    from aitm_core.reviews.source_record import SourceReviewRefusal
    from aitm_core.reviews.topology import IdentityBinding, Participant

    payload, responses, original, source_policy = review
    authority = SimpleNamespace(
        ended_generation=2,
        attempt=payload["attempt"],
        origin=SimpleNamespace(session="recovery-owner"),
    )
    subject = SimpleNamespace(
        story=payload["story"],
        generation=payload["generation"],
        work_pin=SimpleNamespace(authority_store="exact-installation"),
    )
    state, attempt = object(), object()
    holder_history = Mock(return_value=original.implementations)
    monkeypatch.setattr(recovery, "current_attempt", lambda _: attempt)
    monkeypatch.setattr(recovery, "implementation_participants", holder_history)
    policy = SimpleNamespace(
        config=SimpleNamespace(review=SimpleNamespace(source=source_policy))
    )

    def validate(files=responses, mapping=original.identities):
        return recovery._review_record(
            state,
            subject,
            authority,
            original.source,
            dumps(payload).encode(),
            files,
            mapping,
            original.source_bytes,
            policy,
            None,
        )

    assert validate().record.record_id == payload["record_id"]
    holder_history.assert_called_once_with(
        state, attempt, 2, authority_store="exact-installation"
    )
    with pytest.raises(SourceReviewRefusal, match="changed review bytes"):
        validate({next(iter(responses)): b"altered"})
    same_session = IdentityBinding(
        Participant("installed", authority.origin.session, "external"),
        "reviewer-1",
        "xai",
    )
    with pytest.raises(recovery.RecoveryReviewHold, match="proof-conflict"):
        validate(
            mapping=replace(
                original.identities,
                bindings=(*original.identities.bindings, same_session),
            )
        )
