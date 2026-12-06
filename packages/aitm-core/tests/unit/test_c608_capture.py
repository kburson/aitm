"""Check that retained capture bytes qualify only under their exact execution."""

from unittest.mock import Mock, call

import pytest

from aitm_core.execution.admission import ExecutionRequest
from aitm_core.models.attempts import ExecutionCandidate, ExecutionRecorded
from aitm_core.verification import receipts
from tests.unit.test_c95 import fixture


@pytest.fixture
def evidence():
    _, selection = fixture()
    manifest = selection.manifest
    candidate = ExecutionCandidate(
        source=manifest.source, capture_manifest=manifest.digest
    )
    request = ExecutionRequest(
        story=manifest.story,
        attempt=manifest.attempt,
        generation=manifest.generation,
        binding=manifest.binding,
        session="session",
        request_id="request",
        action_key="core.verify.local-pre-push",
        executor="core.managed-verification/v1",
        candidate=candidate,
    )
    receipt = receipts.VerificationReceipt(
        request=request,
        admission_commit="1" * 40,
        source=manifest.source,
        capture_manifest=manifest.digest,
        policy_digest=manifest.policy_digest,
        environment_identity="a" * 64,
        environment_inventory="b" * 64,
        selected_assurance="captured-export",
        proven_assurance="captured-export",
        command=("uv", "run", "pytest"),
        result="passed",
        exit_code=0,
        stdout_sha256="c" * 64,
        stderr_sha256="d" * 64,
    )
    from hashlib import sha256

    import rfc8785

    digest = sha256(
        rfc8785.dumps(receipt.model_dump(mode="json", by_alias=True))
    ).hexdigest()
    execution = ExecutionRecorded(
        attempt=request.attempt,
        generation=request.generation,
        execution_id=request.execution_id,
        request_id=request.request_id,
        action_key=request.action_key,
        executor=request.executor,
        authority_store=manifest.authority_store,
        authority_ref="refs/heads/planning",
        expected_prior_version="2" * 40,
        source=selection.base,
        phase="finished",
        candidate=candidate,
        admission_commit=receipt.admission_commit,
        outcome="passed",
        proof=f"verification-receipt:{digest}",
    )
    return receipt, manifest.content, execution


def qualify(evidence, *, story=42, policy=None):
    receipt, content, execution = evidence
    validate = getattr(receipts, "qualified_capture_bytes", None)
    assert callable(validate), "verification must qualify retained capture bytes"
    return validate(
        receipt, content, execution, story=story, policy=policy or receipt.policy_digest
    )


def test_accepts_the_original_manifest(evidence):
    assert qualify(evidence) == evidence[1]


def test_retention_checks_digest_before_manifest_and_atomic_receipt(
    evidence, tmp_path, monkeypatch
):
    receipt, content, _ = evidence
    target = tmp_path / "receipt.json"
    selected = Mock()
    publish = Mock()
    ordering = Mock()
    ordering.attach_mock(selected, "filesystem")
    ordering.attach_mock(publish, "atomic_receipt")
    monkeypatch.setattr(receipts, "RUN_FILESYSTEM", selected)
    monkeypatch.setattr(receipts, "_atomic_write", publish)

    manifest = receipts.CaptureManifest.model_validate_json(content)
    wrong = receipt.model_copy(update={"capture_manifest": "0" * 64})
    with pytest.raises(ValueError, match="retained capture differs"):
        wrong.retain(target, manifest)
    assert not ordering.mock_calls

    assert receipt.retain(target, manifest) == receipt.proof
    assert ordering.mock_calls == [
        call.filesystem.retain_manifest(target.with_name("manifest.json"), content),
        call.atomic_receipt(target, receipt.model_dump(mode="json", by_alias=True)),
    ]


@pytest.mark.parametrize(
    "changes",
    [
        {"phase": "uncertain"},
        {"generation": 7},
        {"admission_commit": "9" * 40},
        {"authority_store": "other"},
        {"proof": "verification-receipt:" + "0" * 64},
        {"outcome": "failed"},
    ],
)
def test_rejects_untrusted_execution_coordinates(evidence, changes):
    receipt, content, execution = evidence
    assert qualify((receipt, content, execution.model_copy(update=changes))) is None


def test_missing_changed_or_wrong_context_cannot_supply_manifest(evidence):
    receipt, content, execution = evidence
    assert qualify((receipt, b"", execution)) is None
    assert qualify((receipt, content + b" ", execution)) is None
    assert qualify(evidence, story=43) is None
    assert qualify(evidence, policy="0" * 64) is None


def test_retained_capture_does_not_read_without_a_canonical_execution_identity(
    evidence, monkeypatch
):
    receipt, _, execution = evidence
    storage = Mock()
    monkeypatch.setattr(receipts, "state_directory", storage)
    invalid = execution.model_copy(update={"execution_id": "noncanonical-id"})
    assert (
        receipts.read_retained_capture(
            object(), invalid, story=42, policy=receipt.policy_digest
        )
        is None
    )
    storage.assert_not_called()


@pytest.mark.parametrize("unreadable", [False, True])
def test_retained_capture_is_unknown_when_custody_cannot_supply_both_files(
    evidence, unreadable, monkeypatch
):
    from pathlib import Path

    receipt, _, execution = evidence
    monkeypatch.setattr(receipts, "state_directory", lambda _: Path("/fake/state"))
    content = (
        Mock(side_effect=OSError("unreadable"))
        if unreadable
        else Mock(side_effect=[receipt.model_dump_json().encode(), None])
    )
    monkeypatch.setattr(receipts, "read_workspace", content)
    assert (
        receipts.read_retained_capture(
            object(), execution, story=42, policy=receipt.policy_digest
        )
        is None
    )
    assert content.call_count == (1 if unreadable else 2)


def test_receipt_rejects_selection_qualified_against_another_capture(evidence):
    from aitm_core.models.selection import SelectionDecision

    receipt, _, _ = evidence
    selection = SelectionDecision(
        mode="selected",
        command="uv run pytest",
        base=receipt.source,
        request_digest="1" * 64,
        capture_manifest="2" * 64,
        policy_digest=receipt.policy_digest,
        strategy="selected",
        provider="fixture",
        provider_version="1",
        obligations=("tests/unit",),
        fallback=False,
        reason="qualified selector",
    )
    with pytest.raises(ValueError, match="selection proof disagree"):
        receipts.VerificationReceipt.model_validate(
            receipt.model_dump(by_alias=True) | {"selection": selection}
        )
