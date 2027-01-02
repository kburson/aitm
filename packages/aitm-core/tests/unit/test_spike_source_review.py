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
from tests.support.findings import PROTOTYPE_DIGEST, findings
from tests.unit.test_spike_binding_workflow import ready_spike as ready_spike
from tests.unit.test_spike_binding_workflow import spike_workspace as spike_workspace
from tests.unit.test_spike_binding_workflow import (
    workspace_publication as workspace_publication,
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
    from dataclasses import replace
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_core.events import StoryState
    from aitm_core.models.evidence import DeliveryVerified, ReviewActivated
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
    archived = DeliveryVerified(
        attempt=q.attempt,
        generation=q.generation,
        source=None,
        deliverable_digest=q.source.digest,
        target=q.source.scope,
        result_ref=q.source.scope,
        result_digest=q.source.digest,
        method="archive",
        proof_refs=("archive:fixture",),
    )
    fenced = replace(
        evidence, facts={"core.delivery.verified": (SimpleNamespace(payload=archived),)}
    )
    unfenced = view.state
    view.state = replace(unfenced, domains={**unfenced.domains, "evidence": fenced})
    with pytest.raises(
        activation.ReviewUnavailable, match="rework-delivery-must-reconcile"
    ):
        deliverable.reconcile_deliverable(view, None)
    mutate.assert_not_called()

    view.state = unfenced
    deliverable.reconcile_deliverable(view, None)
    assert clock_rows.call_args.args[1].resumes_execution
    assert clock_rows.call_args.args[2] == "active"
    fence = mutate.call_args.kwargs["still_current"]
    assert fence()
    resolve.side_effect = activation.ReviewUnavailable("receipt unreadable")
    assert not fence()


@pytest.mark.parametrize("fault", ["git", "authority", "lease"])
def test_installed_deliverable_write_authorizer_denies_native_fence_failures(
    ready_spike,
    monkeypatch,
    fault,
):
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_core.cli import lifecycle
    from aitm_core.models.common import CommandResult, LocalOutcome
    from aitm_core.store.backend import OperationResult
    from aitm_core.store.objects import GitCommandError
    from aitm_core.store.workspace import AuthorityUnavailable, BindingConflict
    from tests.unit.test_spike_binding_workflow import _credentials, _jit

    fixture, holder, path, _ = ready_spike
    repo = fixture.repo
    assert _jit(fixture, holder, path)["local"] == "completed"
    before = repo.tip()
    error = {
        "git": GitCommandError("check-ref-format", b"cannot reobserve reference"),
        "authority": AuthorityUnavailable("cannot reobserve authority"),
        "lease": BindingConflict("cannot reobserve holder"),
    }[fault]
    check = Mock(side_effect=error)
    monkeypatch.setattr(lifecycle, "check_entry_fence", check)

    def transact(installation, operation, snapshot, *, ports):
        authorization = ports.write_authorization(operation.owner, operation.change)
        assert not authorization.allowed
        assert authorization.origin == "registered"
        assert authorization.reason == str(error)
        return OperationResult(
            CommandResult(operation_id="held", local=LocalOutcome.REFUSED), snapshot
        )

    def transition(request):
        operation = SimpleNamespace(owner=request.owner, change=object(), guards=())
        return request.transact(operation, before)

    monkeypatch.setattr(lifecycle, "mutate", transact)
    monkeypatch.setattr(lifecycle, "transition", transition)
    result = fixture.cli(repo.root, "promote", "16", *_credentials(holder))
    assert result["local"] == "refused"
    assert repo.tip() == before
    check.assert_called_once()


@pytest.fixture
def settled_validation(tmp_path, monkeypatch, proof):
    from json import dumps
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_core.documents import canonicalize
    from aitm_core.events import StoryState
    from aitm_core.models.common import LocalOutcome
    from aitm_core.models.deliverable_validation import DeliverableValidationCheck
    from aitm_core.models.documents import DocumentSchema
    from aitm_core.models.evidence import DeliverableValidated
    from aitm_core.models.lifecycle import Deliverable, DocumentAcceptance
    from aitm_core.models.operations import story_event_path
    from aitm_core.reducers.evidence import EvidenceState
    from aitm_core.reviews import deliverable
    from aitm_core.reviews.topology import Participant

    source = proof.research_snapshot
    worktree = tmp_path / "worker"
    artifact_file = worktree / proof.source.path
    artifact_file.parent.mkdir(parents=True)
    artifact = findings(source.commit)
    artifact_file.write_bytes(artifact)
    digest = sha256(artifact).hexdigest()
    header = {
        "schema": "aitm.doc/v1",
        "story": 16,
        "role": "plan",
        "deliverable-format": {
            "schema": "aitm.deliverable-format/v1",
            "kind": "utf8-text",
        },
        "deliverable-checks": {
            "schema": "aitm.deliverable-checks/v1",
            "checks": [
                {"check_id": "check-report", "command": "uv run python check.py"}
            ],
        },
    }
    plan_raw = b"---\n" + dumps(header).encode() + b"\n---\n# Research\n"
    plan_identity = canonicalize(plan_raw, DocumentSchema())
    plan = DocumentAcceptance(
        role="plan",
        path=".aitm/stories/000/16/plan/accepted.md",
        canonical_version=plan_identity.schema_version,
        canonical_digest=plan_identity.canonical_sha256,
        raw_digest=plan_identity.raw_sha256,
        review_refs=("fixture",),
        levels=("sar",),
        policy_digest=proof.policy_digest,
        source_planning_sha="c" * 40,
        plan_generation=1,
    )
    snapshot = SimpleNamespace(revision="c" * 40, tree="d" * 40)
    lease = SimpleNamespace(
        identity=proof.binding,
        generation=proof.generation,
        source=source,
        paths=(SimpleNamespace(path=proof.source.path),),
        worktree=str(worktree),
    )
    attempt = SimpleNamespace(
        started=SimpleNamespace(attempt=proof.attempt, provisional=False),
        generation=proof.generation,
        source=source,
        closed=False,
        plan_generation=1,
    )
    registration = Deliverable(
        prototype_sha256=PROTOTYPE_DIGEST,
        deliverable_id=proof.registration_id,
        path=proof.source.path,
        raw_digest=digest,
        canonical_digest="e" * 64,
        attempt=proof.attempt,
        source_snapshot=source.commit,
    )
    receipt = DeliverableValidationReceipt(
        story=16,
        attempt=proof.attempt,
        generation=proof.generation,
        binding=proof.binding,
        policy_digest=proof.policy_digest,
        plan_digest=plan.canonical_digest,
        registration_event_id=proof.registration_event_id,
        deliverable_id=proof.registration_id,
        research_snapshot=source,
        path=registration.path,
        raw_digest=digest,
        canonical_digest=registration.canonical_digest,
        format_kind="utf8-text",
        format_result="pass",
        checks=(
            DeliverableValidationCheck(
                check_id="check-report", proof="verification-receipt:" + "f" * 64
            ),
        ),
    )
    raw = b"exact settled log\n"
    files = {
        story_event_path(16): raw,
        registration.path: artifact,
        plan.path: plan_raw,
    }
    repo = Mock(ref="refs/heads/records")
    repo.has_regular_blob.side_effect = lambda tree, path: path in files
    repo.read_blobs.side_effect = lambda tree, paths: {p: files.get(p) for p in paths}
    installation = SimpleNamespace(
        repository=repo,
        store=SimpleNamespace(store_uuid="fixture", planning_remote=None),
        code_repository="fixture-code",
    )
    checked = SimpleNamespace(
        outcome=LocalOutcome.COMPLETED,
        policy=SimpleNamespace(source=SimpleNamespace(digest=proof.policy_digest)),
        views=SimpleNamespace(
            planning=SimpleNamespace(observed_commit=snapshot.revision), shared=None
        ),
    )
    monkeypatch.setattr(deliverable, "current_attempt", lambda state: attempt)
    monkeypatch.setattr(
        deliverable, "observe_deliverable_source", lambda *args, **kwargs: source
    )
    monkeypatch.setattr(
        deliverable, "qualify_deliverable_holder", Mock(return_value=True)
    )
    monkeypatch.setattr(
        deliverable,
        "deliverable_holder_lineage",
        Mock(
            return_value=(
                SimpleNamespace(
                    envelope=SimpleNamespace(id="author"),
                    payload=SimpleNamespace(
                        deliverable=SimpleNamespace(
                            participant=Participant("fixture", "author", "author"),
                        )
                    ),
                ),
            )
        ),
    )
    reader = Mock(return_value=object())
    monkeypatch.setattr(deliverable, "read_deliverable_verification_receipt", reader)

    def inputs(retained, wire=None, reference=None):
        reference = reference or retained.reference
        files[reference.path] = retained.content if wire is None else wire
        summary = DeliverableValidated(
            attempt=proof.attempt,
            generation=proof.generation,
            deliverable_id=registration.deliverable_id,
            deliverable_digest=registration.canonical_digest,
            input_baseline=source.commit,
            check_policy=proof.policy_digest,
            result="pass",
            proof_refs=("validation",),
            validation_receipt=reference,
        )
        life = SimpleNamespace(
            delivery_target=SimpleNamespace(
                ref=proof.source.scope, repository=installation.code_repository
            ),
            deliverables={registration.deliverable_id: registration},
            accepted_documents={"plan": plan},
        )
        evidence = EvidenceState(
            story_id=16,
            facts={
                "core.deliverable.validated": (
                    SimpleNamespace(
                        envelope=SimpleNamespace(
                            id=proof.validation_event_id,
                            policy_digest=proof.policy_digest,
                        ),
                        payload=summary,
                    ),
                )
            },
            deliverable_registration_events={
                registration.deliverable_id: (proof.registration_event_id,)
            },
        )
        state = StoryState(
            story_id=16, domains={"lifecycle": life, "evidence": evidence}
        )
        return installation, snapshot, state, lease, checked, raw

    return SimpleNamespace(
        receipt=receipt, inputs=inputs, artifact=artifact_file, reader=reader
    )


@pytest.mark.parametrize(
    ("field", "replacement"),
    [
        ("raw_digest", "1" * 64),
        ("canonical_digest", "2" * 64),
        ("research_snapshot", None),
    ],
)
def test_matching_reference_cannot_certify_substituted_subject(
    settled_validation, field, replacement
):
    from aitm_core.reviews.deliverable import (
        DeliverableReviewUnavailable,
        qualify_deliverable_review,
    )

    fixture = settled_validation
    exact = qualify_deliverable_review(*fixture.inputs(fixture.receipt))
    assert exact.qualification.source.digest == fixture.receipt.raw_digest
    fixture.reader.reset_mock()
    if field == "research_snapshot":
        replacement = fixture.receipt.research_snapshot.model_copy(
            update={"tree": "f" * 40}
        )
    forged = fixture.receipt.model_copy(update={field: replacement})
    with pytest.raises(
        DeliverableReviewUnavailable, match="exact attempt and artifact"
    ):
        qualify_deliverable_review(*fixture.inputs(forged))
    fixture.reader.assert_not_called()


@pytest.mark.parametrize("case", ["extra", "duplicate"])
def test_exact_check_set_cannot_authorize_extra_or_duplicate_proof(
    settled_validation, case
):
    from aitm_core.reviews.deliverable import qualify_deliverable_review

    fixture = settled_validation
    (first,) = fixture.receipt.checks
    extra = (
        first
        if case == "duplicate"
        else first.model_copy(update={"check_id": "unapproved"})
    )
    forged = fixture.receipt.model_copy(update={"checks": (first, extra)})
    with pytest.raises(ValueError, match="approved check set|repeats a check ID"):
        qualify_deliverable_review(*fixture.inputs(forged))
    fixture.reader.assert_not_called()


def test_registered_promotion_authorizer_rejects_real_pre_cas_byte_drift(
    ready_spike,
    settled_validation,
    monkeypatch,
):
    from types import SimpleNamespace

    from aitm_core.cli import lifecycle
    from aitm_core.models.common import CommandResult, LocalOutcome
    from aitm_core.reviews import deliverable
    from aitm_core.store.backend import OperationResult
    from tests.unit.test_spike_binding_workflow import _credentials, _jit

    fixture, holder, path, _ = ready_spike
    repo = fixture.repo
    assert _jit(fixture, holder, path)["local"] == "completed"
    before = repo.tip()
    validation = settled_validation
    installation, snapshot, state, lease, checked, raw = args = validation.inputs(
        validation.receipt
    )
    basis = deliverable.qualify_deliverable_review(*args)
    guards = (
        SimpleNamespace(
            ok=True,
            source_commits=None,
            candidate_admission=None,
            deliverable=basis.qualification,
        ),
    )
    monkeypatch.setattr(deliverable, "fold", lambda *args: state)
    monkeypatch.setattr(
        lifecycle,
        "check_entry_fence",
        lambda *args: deliverable.check_entry_fence(
            installation, snapshot, lease, checked, raw, guards
        ),
    )

    def transact(installation, operation, snapshot, *, ports):
        assert ports.write_authorization(operation.owner, operation.change).allowed
        validation.artifact.write_bytes(b"artifact changed at planning CAS")
        denial = ports.write_authorization(operation.owner, operation.change)
        assert not denial.allowed
        assert "workspace artifact changed" in denial.reason
        return OperationResult(
            CommandResult(operation_id="held", local=LocalOutcome.REFUSED), snapshot
        )

    def transition(request):
        operation = SimpleNamespace(owner=request.owner, change=object(), guards=guards)
        return request.transact(operation, before)

    monkeypatch.setattr(lifecycle, "mutate", transact)
    monkeypatch.setattr(lifecycle, "transition", transition)
    result = fixture.cli(repo.root, "promote", "16", *_credentials(holder))
    assert result["local"] == "refused"
    assert repo.tip() == before


def test_spike_reconciliation_reloads_pinned_input_on_planning_cas_conflict(
    monkeypatch,
):
    from contextlib import nullcontext
    from types import SimpleNamespace
    from unittest.mock import Mock, call

    from aitm_core.models.attempts import BindingPurpose
    from aitm_core.models.common import CommandResult, LocalOutcome
    from aitm_core.reviews import activation, deliverable
    from aitm_core.store.backend import OperationResult

    binding = SimpleNamespace(purpose=BindingPurpose.DELIVERABLE)
    first, second = (
        SimpleNamespace(binding=binding, snapshot=snapshot)
        for snapshot in ("before", "after concurrent publication")
    )
    lock = SimpleNamespace(lock=nullcontext)
    authority = SimpleNamespace(workspace=lock)
    conflict = OperationResult(
        CommandResult(operation_id="conflict", local=LocalOutcome.CONFLICT), None
    )
    activated = OperationResult(
        CommandResult(operation_id="effective", local=LocalOutcome.COMPLETED), None
    )
    load = Mock(side_effect=(first, second))
    reconcile = Mock(side_effect=(conflict, activated))
    monkeypatch.setattr(activation, "_load", load)
    monkeypatch.setattr(deliverable, "reconcile_deliverable", reconcile)
    assert activation.reconcile_review(authority, "review") == activated
    assert load.call_args_list == [call(authority), call(authority)]
    assert reconcile.call_args_list == [call(first, "review"), call(second, "review")]


def test_review_rechecks_disposal_even_after_validation(settled_validation):
    from pathlib import Path

    from aitm_core.reviews.deliverable import qualify_deliverable_review

    fixture = settled_validation
    args = fixture.inputs(fixture.receipt)
    assert qualify_deliverable_review(*args).content == fixture.artifact.read_bytes()
    root = Path(args[3].worktree)
    (root / ".aitm-prototype-16").mkdir()
    with pytest.raises(ValueError, match="cleanup is incomplete"):
        qualify_deliverable_review(*args)


def test_planning_archive_context_vector(proof):
    import json
    from types import SimpleNamespace as NS

    from aitm_core.delivery.planning import context_digest
    from aitm_core.models.lifecycle import Graduation
    from tests.unit.test_c15 import graduated

    installation = NS(
        store=NS(
            store_uuid="store",
            root_commit="1" * 40,
            planning_ref="refs/heads/records",
            code_default_ref="refs/heads/main",
            planning_remote="origin",
        ),
        planning_repository="org/records",
        code_repository="org/code",
        issuer=NS(
            backlog="hosted",
            backlog_repository="org/code",
            numbering_namespace="hosted:org/code",
        ),
    )
    event = NS(envelope=NS(id="activation"), payload=NS(deliverable=proof))
    graduation = Graduation.model_validate_json(
        json.dumps(json.loads(graduated())["data"])
    )

    def compute():
        return context_digest(installation, 16, graduation, event)

    expected = "3475cb80a8b4f73ab3a990c6f209e4b64afad2a7342ab360341dc5d3c1b93c81"
    assert compute() == expected
    installation.store.planning_remote = "another-clone"
    assert compute() == expected
    installation.store.store_uuid = "foreign"
    assert compute() != expected
