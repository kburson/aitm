"""Classify original managed output without granting reconstructed authority."""

from datetime import datetime
from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core import recovery_proof as recovery
from aitm_core.models.common import LocalOutcome
from aitm_core.recovery import RecoveryHold


@pytest.fixture
def private_artifacts(tmp_path, monkeypatch):
    root = tmp_path / "verification" / "runs" / ("1" * 64)
    root.mkdir(parents=True)
    for name, raw in (
        ("manifest.json", b"durable historical manifest"),
        ("stdout.log", b"previous managed output"),
        ("stderr.log", b""),
    ):
        (root / name).write_bytes(raw)
    monkeypatch.setattr(recovery, "state_directory", lambda _: tmp_path)
    return root


def test_missing_private_receipt_pins_the_current_regular_companion_images(
    private_artifacts,
):
    result = recovery._private_artifacts(
        SimpleNamespace(repository=object()), private_artifacts.name
    )

    assert result.receipt is None
    assert result.manifest == b"durable historical manifest"
    assert result.observed_digests == (
        None,
        sha256(result.manifest).hexdigest(),
        sha256(b"previous managed output").hexdigest(),
        sha256(b"").hexdigest(),
    )
    (private_artifacts / "stdout.log").write_bytes(b"changed since observation")
    fresh = recovery._private_artifacts(
        SimpleNamespace(repository=object()), private_artifacts.name
    )
    assert fresh.observed_digests != result.observed_digests


@pytest.mark.parametrize("kind", ["symlink", "directory", "executable"])
def test_missing_private_receipt_holds_unsafe_present_companion(
    private_artifacts, kind
):
    companion = private_artifacts / "stderr.log"
    companion.unlink()
    if kind == "symlink":
        companion.symlink_to(private_artifacts / "stdout.log")
    elif kind == "directory":
        companion.mkdir()
    else:
        companion.write_bytes(b"unsafe executable output")
        companion.chmod(0o700)

    with pytest.raises((OSError, RecoveryHold)) as held:
        recovery._private_artifacts(
            SimpleNamespace(repository=object()), private_artifacts.name
        )
    if kind == "executable":
        assert held.value.outcome == LocalOutcome.REFUSED
        assert str(held.value) == "recovery-original-private-companion-executable"


def test_no_original_positive_effect_admits_rerun_from_complete_prefix(monkeypatch):
    attempt = SimpleNamespace(
        started=SimpleNamespace(attempt="original"),
        generation=2,
        clock_mode="active",
    )
    verified_prefix = SimpleNamespace(
        attempt=attempt,
        evidence=SimpleNamespace(facts={}, effective_reviews={}),
    )
    checkpoint, installation, view = object(), object(), object()
    original = Mock(return_value=verified_prefix)
    monkeypatch.setattr(recovery, "_original_view", original)
    monkeypatch.setattr(recovery, "latest_managed_pre_push", Mock(return_value=None))
    evidence = recovery.classify_recovery_proof(
        installation, view, SimpleNamespace(pin=checkpoint)
    )

    assert evidence == recovery.RecoveryMode("rerun")
    original.assert_called_once()
    attempt.clock_mode = "review-stopped"
    with pytest.raises(RecoveryHold, match="recovery-original-stop-unavailable"):
        recovery.classify_recovery_proof(
            installation, view, SimpleNamespace(pin=checkpoint)
        )


@pytest.fixture
def original_verified_basis(private_artifacts, monkeypatch):
    from aitm_core.models.attempts import ClockChanged
    from aitm_core.models.operations import ReadExpectation

    checked_clock = ClockChanged.model_validate(
        {
            "attempt": "original",
            "generation": 2,
            "cause_event_id": "activation",
            "from": "active",
            "to": "review-stopped",
            "observed_at": datetime.fromisoformat("2026-12-09T10:07:00Z"),
            "used_millis": 71,
        }
    )
    target = SimpleNamespace(ref="refs/heads/trunk")
    pin = SimpleNamespace(
        work=object(), baseline=object(), binding="prior", target=target
    )
    admitted = SimpleNamespace(
        candidate=SimpleNamespace(source=pin.work),
        execution_id=private_artifacts.name,
        binding=pin.binding,
        generation=2,
        policy_digest="1" * 64,
        workflow_digest="2" * 64,
        target=target.ref,
        target_base=pin.baseline,
    )
    checkpoint = SimpleNamespace(
        pin=pin,
        receipt=SimpleNamespace(
            policy=admitted.policy_digest,
            workflow=SimpleNamespace(revision=admitted.workflow_digest),
        ),
    )
    activation = SimpleNamespace(
        attempt="original",
        generation=2,
        review_id="approved",
        local_candidate_admission=admitted,
    )
    activation_row = SimpleNamespace(
        id="activation", operation_id="reconciliation", sequence=9
    )
    stop = SimpleNamespace(
        type="core.attempt.clock.changed",
        id="original-stop",
        operation_id=activation_row.operation_id,
        sequence=10,
        data=checked_clock.model_dump(mode="json", by_alias=True),
    )
    original_scope = SimpleNamespace(
        started=SimpleNamespace(attempt="original"),
        generation=2,
        clock_mode="review-stopped",
        clocks=(checked_clock,),
    )
    old = SimpleNamespace(
        raw=b"original history",
        state=object(),
        attempt=original_scope,
        evidence=SimpleNamespace(
            facts={
                recovery.LOCAL_EFFECTIVE: (
                    SimpleNamespace(
                        payload=SimpleNamespace(attempt="original", generation=2)
                    ),
                ),
                "core.review.activated": (
                    SimpleNamespace(payload=activation, envelope=activation_row),
                ),
            },
            effective_reviews={"approved": activation},
        ),
    )
    entry = SimpleNamespace(
        envelope=SimpleNamespace(id="review-on-enter", sequence=8),
        payload=SimpleNamespace(
            slot="onEnter",
            local_candidate_admission=admitted,
            source_commits=SimpleNamespace(baseline=pin.baseline, candidate=pin.work),
        ),
    )
    marker = SimpleNamespace(id="managed-effective")
    execution = SimpleNamespace(execution_id=admitted.execution_id)
    manifest = b"durable historical manifest"
    read = ReadExpectation(path=".aitm/historical-entry", digest="3" * 64)
    reconcile = Mock(return_value=SimpleNamespace(raw_manifest=manifest))
    monkeypatch.setattr(recovery, "_original_view", Mock(return_value=old))
    monkeypatch.setattr(recovery, "_events", Mock(return_value=(stop,)))
    monkeypatch.setattr(
        recovery, "latest_managed_pre_push", Mock(return_value=execution)
    )
    monkeypatch.setattr(recovery, "prior_review_entry", Mock(return_value=entry))
    monkeypatch.setattr(
        recovery,
        "_original_custody",
        Mock(return_value=(SimpleNamespace(source_bytes=manifest), read)),
    )
    monkeypatch.setattr(
        recovery,
        "read_durable_local_effectiveness",
        Mock(return_value=(execution, marker, read)),
    )
    monkeypatch.setattr(recovery, "read_local_effectiveness", reconcile)
    return SimpleNamespace(
        checkpoint=checkpoint,
        installation=SimpleNamespace(repository=object()),
        view=SimpleNamespace(snapshot=object()),
        reconcile=reconcile,
        read=read,
        old=old,
        entry=entry,
        admitted=admitted,
    )


@pytest.mark.parametrize(
    ("changed", "mode", "refusal"),
    [
        ("receipt-absent", "rerun", None),
        ("receipt-current", "restore-stopped", None),
        ("receipt-altered", None, "recovery-original-private-receipt-mismatch"),
        ("manifest-altered", None, "recovery-original-private-manifest-mismatch"),
    ],
)
def test_original_verified_effect_classifies_exact_private_custody(
    private_artifacts, original_verified_basis, changed, mode, refusal
):
    fixture = original_verified_basis
    if changed.startswith("receipt-") and changed != "receipt-absent":
        (private_artifacts / "receipt.json").write_bytes(b"canonical receipt fixture")
    if changed == "receipt-altered":
        fixture.reconcile.return_value = None
    if changed == "manifest-altered":
        (private_artifacts / "manifest.json").write_bytes(
            b"unrelated historical material"
        )

    def classify():
        return recovery.classify_recovery_proof(
            fixture.installation, fixture.view, fixture.checkpoint
        )

    if refusal is not None:
        with pytest.raises(RecoveryHold, match=refusal):
            classify()
    else:
        proof = classify()
        assert proof.mode == mode
        assert proof.proof_refs == (
            "review-on-enter",
            "managed-effective",
            "activation",
            "original-stop",
            "approved",
        )
        assert proof.reads == (fixture.read, fixture.read)
        assert len(proof.private_observations) == 4
    if changed in {"receipt-current", "receipt-altered"}:
        fixture.reconcile.assert_called_once_with(
            fixture.installation,
            snapshot=fixture.view.snapshot,
            state=fixture.old.state,
            admitted=fixture.admitted,
            before_sequence=fixture.entry.envelope.sequence,
        )
    else:
        fixture.reconcile.assert_not_called()
