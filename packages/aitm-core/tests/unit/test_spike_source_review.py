"""Assert the canonical typed validation boundary used by installed Spike review."""

from hashlib import sha256

import pytest

from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.deliverable_validation import DeliverableValidationReceipt
from aitm_core.models.source_review import (
    DeliverableReviewQualification,
    DeliverableReviewSource,
)
from aitm_core.verification.deliverable_validation import (
    decode_deliverable_validation_receipt,
)


def test_exact_receipt_bytes_and_story():
    receipt = DeliverableValidationReceipt(
        story=16,
        attempt="spike",
        generation=2,
        binding="lease",
        policy_digest="1" * 64,
        plan_digest="2" * 64,
        registration_event_id="registered",
        deliverable_id="artifact",
        research_snapshot=SourceSnapshot(commit="a" * 40, tree="b" * 40),
        path=".aitm/stories/000/16/attachments/research.txt",
        raw_digest=sha256(b"study").hexdigest(),
        canonical_digest=sha256(b"study").hexdigest(),
        format_kind="utf8-text",
        format_result="pass",
        checks=(),
    )
    reference = receipt.reference
    assert (
        decode_deliverable_validation_receipt(16, reference, receipt.content) == receipt
    )
    with pytest.raises(ValueError):
        decode_deliverable_validation_receipt(17, reference, receipt.content)
    with pytest.raises(ValueError):
        decode_deliverable_validation_receipt(16, reference, receipt.content + b"\n")

    fields = dict(
        source=DeliverableReviewSource(
            kind="deliverable",
            scope="refs/heads/archive",
            path=receipt.path,
            digest=receipt.raw_digest,
            baseline=f"{receipt.research_snapshot.commit}:{receipt.research_snapshot.tree}",
        ),
        research_snapshot=receipt.research_snapshot,
        registration_id=receipt.deliverable_id,
        registration_event_id=receipt.registration_event_id,
        validation_event_id="validated",
        validation_receipt=reference,
        plan_digest=receipt.plan_digest,
        binding=receipt.binding,
        attempt=receipt.attempt,
        generation=receipt.generation,
        policy_digest=receipt.policy_digest,
    )
    assert (
        DeliverableReviewQualification(**fields).research_snapshot
        == receipt.research_snapshot
    )
    with pytest.raises(ValueError):
        DeliverableReviewQualification(
            **(
                fields
                | {"research_snapshot": SourceSnapshot(commit="a" * 40, tree="c" * 40)}
            )
        )


def test_typed_review_rejects_different_event_snapshot():
    from aitm_core.models.evidence import ReviewRecorded

    snapshot = SourceSnapshot(commit="a" * 40, tree="b" * 40)
    qualification = DeliverableReviewQualification(
        source=DeliverableReviewSource(
            kind="deliverable",
            scope="refs/heads/archive",
            path=".aitm/stories/000/16/attachments/research.txt",
            digest="a" * 64,
            baseline=f"{snapshot.commit}:{snapshot.tree}",
        ),
        research_snapshot=snapshot,
        registration_id="registered-id",
        registration_event_id="registered",
        validation_event_id="validated",
        validation_receipt={
            "path": ".aitm/stories/000/16/evidence/held.json",
            "digest": "b" * 64,
        },
        plan_digest="c" * 64,
        binding="holder",
        attempt="attempt",
        generation=2,
        policy_digest="d" * 64,
    )
    fields = dict(
        attempt="attempt",
        generation=2,
        review_id="review",
        verdict="pass",
        reviewer_ref="independent",
        proof_refs=("proof",),
        deliverable=qualification,
    )
    assert ReviewRecorded(source=snapshot, **fields).deliverable == qualification
    with pytest.raises(ValueError, match="research snapshot"):
        ReviewRecorded(
            source=SourceSnapshot(commit=snapshot.commit, tree="c" * 40), **fields
        )


@pytest.fixture
def proof():
    from aitm_core.models.deliverable_validation import DeliverableValidationRef

    research = SourceSnapshot(commit="a" * 40, tree="b" * 40)
    return DeliverableReviewQualification(
        source=DeliverableReviewSource(
            kind="deliverable",
            scope="refs/heads/archive",
            path=".aitm/stories/000/16/attachments/research.txt",
            digest="a" * 64,
            baseline=f"{research.commit}:{research.tree}",
        ),
        research_snapshot=research,
        registration_id="registered",
        registration_event_id="registration-event",
        validation_event_id="validation-event",
        validation_receipt=DeliverableValidationRef(
            path=".aitm/stories/000/16/evidence/validation.json",
            digest="b" * 64,
        ),
        plan_digest="c" * 64,
        binding="holder",
        attempt="attempt",
        generation=2,
        policy_digest="d" * 64,
    )


def test_typed_guard_forbids_mixing_admission_and_stale_policy(proof):
    from aitm_core.models.evidence import GuardEvaluated
    from aitm_core.models.lifecycle import WorkflowObservation

    fields = dict(
        operation="guard",
        read_set_digest="f" * 64,
        policy_digest=proof.policy_digest,
        workflow=WorkflowObservation(
            workflow_id="fixture",
            revision="a" * 64,
            state_id="review",
            label="Review",
        ),
        slot="onEnter",
        guard="core.dev.review-candidate-current",
        guard_version="1",
        ok=True,
        code="qualified",
        mode="enforce",
        deliverable=proof,
    )
    assert GuardEvaluated(**fields).deliverable == proof
    for changes in ({"ok": False}, {"guard": "unrelated"}, {"policy_digest": "e" * 64}):
        with pytest.raises(ValueError, match="candidate guard has incompatible proof"):
            GuardEvaluated(**(fields | changes))


def test_typed_activation_requires_a_guard_and_excludes_code_claims(proof):
    from aitm_core.models.evidence import ReviewActivated

    fields = dict(
        attempt=proof.attempt,
        generation=proof.generation,
        source=proof.research_snapshot,
        review_id="review",
        policy_digest=proof.policy_digest,
        proof_refs=("proof",),
        reason="accepted",
        deliverable=proof,
        deliverable_guard_event_id="entry-guard",
    )
    assert ReviewActivated(**fields).deliverable_guard_event_id == "entry-guard"
    for changes in (
        {"deliverable": None},
        {"deliverable_guard_event_id": None},
        {"activation_capture": "e" * 64},
        {"reviewed_generation": 1},
        {"policy_digest": "e" * 64},
    ):
        with pytest.raises(ValueError, match="[Dd]eliverable"):
            ReviewActivated(**(fields | changes))
    old = ReviewActivated(
        **(fields | {"deliverable": None, "deliverable_guard_event_id": None})
    )
    assert "deliverable" not in old.model_dump()


def test_review_transaction_reads_match_one_authoritative_snapshot(monkeypatch, proof):
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_core.models.operations import ReadExpectation, story_event_path
    from aitm_core.reviews import activation
    from aitm_core.reviews.source_record import SourceReviewRefusal

    raw = b"story history"
    path = story_event_path(16)
    view = SimpleNamespace(
        story=16,
        raw=raw,
        capsules={},
        state=object(),
        authority=SimpleNamespace(owner=object()),
        policy=SimpleNamespace(source=SimpleNamespace(digest=proof.policy_digest)),
    )
    with pytest.raises(SourceReviewRefusal, match="read expectations"):
        activation._apply(
            view,
            lambda _: [],
            extra_reads=(ReadExpectation(path=path, digest="a" * 64),),
        )
    marker = RuntimeError("reached append")
    append = Mock(side_effect=marker)
    monkeypatch.setattr(activation, "_append", append)
    with pytest.raises(RuntimeError, match="reached append"):
        activation._apply(
            view,
            lambda _: [],
            extra_reads=(
                ReadExpectation(path=path, digest=sha256(raw).hexdigest()),
                ReadExpectation(path=proof.source.path, digest=proof.source.digest),
            ),
        )
    append.assert_called_once()


def test_spike_review_dispatch_uses_branchless_qualification(monkeypatch):
    from contextlib import nullcontext
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_core.models.attempts import BindingPurpose
    from aitm_core.models.common import CommandResult, LocalOutcome
    from aitm_core.reviews import activation, deliverable
    from aitm_core.store.backend import OperationResult

    view = SimpleNamespace(binding=SimpleNamespace(purpose=BindingPurpose.DELIVERABLE))
    authority = SimpleNamespace(workspace=SimpleNamespace(lock=nullcontext))
    result = OperationResult(
        CommandResult(operation_id="review", local=LocalOutcome.COMPLETED), None
    )
    monkeypatch.setattr(activation, "_load", Mock(return_value=view))
    record = Mock(return_value=result)
    reconcile = Mock(return_value=result)
    monkeypatch.setattr(deliverable, "record_deliverable_review", record)
    monkeypatch.setattr(deliverable, "reconcile_deliverable", reconcile)
    request = object()
    assert activation.record_source_review(authority, request) == result
    record.assert_called_once_with(view, request)
    assert activation.reconcile_review(authority, "review") == result
    reconcile.assert_called_once_with(view, "review")


@pytest.fixture
def retained_spike_capsule(proof):
    from dataclasses import asdict
    from json import dumps

    from aitm_core.models.evidence import ReviewRecorded
    from aitm_core.reviews.source import ReviewCapsule, deliverable_proof_refs
    from aitm_core.reviews.topology import IdentityMapping, Participant

    author = Participant("fixture", "author", "author-provider")
    reviewer = Participant("fixture", "reviewer", "reviewer-provider")
    content = b"retained deliverable"
    response = b"Independent retained review."
    proof = proof.model_copy(
        update={
            "source": proof.source.model_copy(
                update={"digest": sha256(content).hexdigest()}
            )
        }
    )
    record = dumps(
        {
            "schema": "aitm.source-review/v1",
            "record_id": "review",
            "story": 16,
            "attempt": proof.attempt,
            "generation": proof.generation,
            "source": proof.source.model_dump(),
            "implementations": [asdict(author)],
            "reviewer": {
                "participant": asdict(reviewer),
                "host": "fixture",
                "model": "fixture",
                "effort": "high",
                "provenance": "independent",
            },
            "reviewed_at": None,
            "verdict": "pass",
            "findings": [],
            "responses": [
                {"path": "response.md", "digest": sha256(response).hexdigest()}
            ],
            "adapter_version": "1",
            "assurance": "declared-manual",
        }
    ).encode()
    capsule = ReviewCapsule(
        record=record,
        files={"response.md": response},
        source_bytes=content,
        identities=IdentityMapping("documented author and reviewer", ()),
        policy_digest=proof.policy_digest,
        deliverable=proof,
        author_events=("author-event",),
    )
    fact = ReviewRecorded(
        attempt=proof.attempt,
        generation=proof.generation,
        source=proof.research_snapshot,
        review_id="review",
        verdict="pass",
        reviewer_ref="independent",
        proof_refs=deliverable_proof_refs(16, "review", proof),
        capsule_digest=capsule.digest,
        deliverable=proof,
    )
    return capsule, fact


def test_retained_capsule_checks_exact_bytes_story_and_discriminator(
    retained_spike_capsule,
):
    from aitm_core.reviews.source import read_capsule

    capsule, fact = retained_spike_capsule
    assert read_capsule(capsule.content, fact, story=16) == capsule
    with pytest.raises(ValueError, match="different story"):
        read_capsule(capsule.content, fact, story=17)
    with pytest.raises(ValueError, match="disagrees"):
        read_capsule(capsule.content, fact.model_copy(update={"deliverable": None}))
    for changes in (
        {"files": {"response.md": b"replaced"}},
        {"source_bytes": b"replaced"},
    ):
        altered = capsule.model_copy(update=changes)
        with pytest.raises(ValueError, match="disagrees"):
            read_capsule(
                altered.content,
                fact.model_copy(update={"capsule_digest": altered.digest}),
            )


def test_review_capsule_forms_require_their_own_evidence(retained_spike_capsule):
    from aitm_core.reviews.source import ReviewCapsule

    capsule, _ = retained_spike_capsule
    fields = dict(capsule)
    for changes in (
        {"execution_id": "mixed"},
        {"execution_proof": "mixed"},
        {"author_events": ()},
        {"author_events": ("duplicate", "duplicate")},
        {"deliverable": None},
    ):
        with pytest.raises(ValueError, match="requires|incompatible"):
            ReviewCapsule(**(fields | changes))


def test_unavailable_receipt_does_not_resume_clock_but_reobserved_drift_does(
    monkeypatch,
    retained_spike_capsule,
):
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_core.events import StoryState
    from aitm_core.models.evidence import ReviewActivated
    from aitm_core.reducers.evidence import EvidenceState
    from aitm_core.reviews import activation, deliverable

    capsule, fact = retained_spike_capsule
    q = fact.deliverable
    approval = ReviewActivated(
        review_id=fact.review_id,
        source=fact.source,
        attempt=fact.attempt,
        generation=fact.generation,
        deliverable=q,
        deliverable_guard_event_id="review-entry",
        policy_digest=q.policy_digest,
        proof_refs=fact.proof_refs,
        reason="effective",
    )
    evidence = EvidenceState(
        story_id=16,
        effective_reviews={fact.review_id: approval},
        deliverable_review_entry=SimpleNamespace(
            envelope=SimpleNamespace(id="review-entry")
        ),
    )
    view = SimpleNamespace(
        attempt=SimpleNamespace(
            started=SimpleNamespace(attempt=q.attempt),
            generation=q.generation,
            clock_mode="review-stopped",
            executions={},
        ),
        evidence=evidence,
        state=StoryState(
            story_id=16,
            domains={
                "evidence": evidence,
                "lifecycle": SimpleNamespace(
                    relationships=SimpleNamespace(blocked_by=())
                ),
            },
        ),
        policy=SimpleNamespace(source=SimpleNamespace(digest=capsule.policy_digest)),
    )
    monkeypatch.setattr(activation, "_in_review", Mock(return_value=True))
    clock_rows = Mock(return_value=object())
    mutate = Mock()
    monkeypatch.setattr(activation, "_clock_rows", clock_rows)
    monkeypatch.setattr(activation, "_apply", mutate)
    resolve = Mock(side_effect=activation.ReviewUnavailable("receipt unreadable"))
    monkeypatch.setattr(deliverable, "_deliverable_basis", resolve)
    with pytest.raises(activation.ReviewUnavailable, match="receipt unreadable"):
        deliverable.reconcile_deliverable(view, None)
    mutate.assert_not_called()

    drift = deliverable.DeliverableReviewDrift(
        "current bytes changed", "new bytes digest"
    )
    resolve.side_effect = drift
    deliverable.reconcile_deliverable(view, None)
    assert clock_rows.call_args.args[1].resumes_execution
    assert clock_rows.call_args.args[2] == "active"
    fence = mutate.call_args.kwargs["still_current"]
    assert fence()
    resolve.side_effect = activation.ReviewUnavailable("receipt unreadable")
    assert not fence()
