"""Evidence custody binds only its installed, published recovery subject."""

from unittest.mock import Mock

from aitm_core.cli import evidence
from aitm_core.models.common import CommandResult, LocalOutcome


def test_installed_reopen_dispatches_exact_attributable_request(monkeypatch):
    installation = object()
    result = CommandResult(
        operation_id="retained-operation", local=LocalOutcome.COMPLETED
    )
    opener = Mock(return_value=result)
    monkeypatch.setattr(evidence, "Repository", Mock())
    monkeypatch.setattr(
        evidence, "_active_installation", lambda _: (installation, None)
    )
    monkeypatch.setattr(evidence, "reopen_evidence", opener, raising=False)

    command = evidence.handle(
        ("reopen",),
        ("17", "--for", "evidence", "--reason", "Restore proof", "--session", "author"),
    )

    assert command == result
    opener.assert_called_once_with(
        installation, story=17, reason="Restore proof", session="author", ports=None
    )


def test_installed_bind_dispatches_only_derived_evidence_subject(monkeypatch):
    from aitm_core.cli import bind

    installation = object()
    result = CommandResult(
        operation_id="retained-consumption", local=LocalOutcome.COMPLETED
    )
    consumer = Mock(return_value=result)
    monkeypatch.setattr(bind, "Repository", Mock())
    monkeypatch.setattr(bind, "_active_installation", lambda _: (installation, None))
    monkeypatch.setattr(bind, "bind_evidence", consumer, raising=False)

    command = bind.handle(
        ("bind",),
        ("17", "--evidence", "--authority", "authority", "--session", "author"),
    )

    assert command == result
    consumer.assert_called_once_with(
        installation, story=17, identity="authority", session="author"
    )
    blocked = bind.handle(
        ("bind",),
        (
            "17",
            "--evidence",
            "--authority",
            "authority",
            "--session",
            "author",
            "--branch",
            "refs/heads/forged",
        ),
    )
    assert blocked.local != LocalOutcome.COMPLETED
    assert consumer.call_count == 1


def test_evidence_local_image_survives_digest_checked_json_roundtrip():
    from aitm_core.recovery_binding import LocalImage, _image

    image = _image(b"prior\n", b"candidate\n")
    assert LocalImage.model_validate_json(image.model_dump_json()) == image


def _staged_claim():
    from aitm_core.models.attempts import BindingPurpose, SourceSnapshot
    from aitm_core.models.binding import Binding, StoryRef
    from aitm_core.models.common import StoreAnchor
    from aitm_core.models.operations import (
        EventAppend,
        FinalizationIntent,
        Operation,
        OperationCategory,
        ReadExpectation,
        RelatedWriteSet,
    )
    from aitm_core.recovery import CONSUME, _owner
    from aitm_core.recovery_binding import (
        EvidenceClaim,
        _image,
        _observation_bytes,
        _receipt_bytes,
    )

    ref = SourceSnapshot(commit="1" * 40, tree="2" * 40)
    binding = Binding(
        identity="holder",
        purpose=BindingPurpose.EVIDENCE,
        anchor=StoreAnchor(
            store_uuid="3995bf83-d938-4f20-9b2b-b6929b7eb412",
            code_default_ref="refs/heads/trunk",
            planning_ref="refs/heads/planning",
            planning_remote=None,
            root_commit="4" * 40,
        ),
        generation=3,
        scope=StoryRef(story=17),
        session="author",
        worktree="/worktree",
        git_directory="/worktree/.git",
        planning=ref,
        paths=(),
        attempt="attempt",
        source=ref,
        recovery_authority="authority",
    )
    append = EventAppend(story=17, records=(b'{"event":true}',))
    reads = (ReadExpectation(path=append.path, digest="5" * 64),)
    operation = Operation(
        operation_id="holder",
        owner=_owner("author"),
        policy_digest="3" * 64,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind=CONSUME,
            version=1,
            payload=b'{"binding":"holder"}',
            related_preconditions=reads,
        ),
        change=RelatedWriteSet(read_set=reads, events=(append,)),
    )
    return EvidenceClaim(
        binding=binding,
        operation=operation,
        receipt=_image(b"original receipt", _receipt_bytes(binding)),
        observation=_image(None, _observation_bytes(binding)),
    )


def test_staged_claim_roundtrip_preserves_exact_request_and_both_images():
    from aitm_core.recovery_binding import _framed_claim

    claim = _staged_claim()
    restored = _framed_claim("pending.json", claim.bytes())
    assert restored == claim
    assert restored.operation.request_digest == claim.operation.request_digest
    assert restored.operation.change.events == claim.operation.change.events
