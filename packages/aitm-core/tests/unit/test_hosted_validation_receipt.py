"""Prove that native delivery binds the exact enrolled authenticated run."""

from hashlib import sha256
from json import dumps

import pytest

from aitm_core.delivery.dispatch_ledger import DispatchClaim, DispatchScope
from aitm_core.delivery.hosted_dispatch import DispatchRecord
from aitm_core.delivery.proofs import RevisionMapping, VerifiedDeliveryProof
from aitm_core.delivery.record import _verified_fact, read_delivery_proof
from aitm_core.models.attempts import SourceSnapshot
from tests.support.planning_repository import DiscardRepository
from tests.unit.test_c39 import archive as archive
from tests.unit.test_c39 import git_delivery as git_delivery
from tests.unit.test_close_evidence_authority import (
    retained_closeout as retained_closeout,
)
from tests.unit.test_managed_delivery_authority import delivery_claim as delivery_claim


@pytest.fixture
def native_proof(delivery_claim):
    intent = delivery_claim.intent
    return VerifiedDeliveryProof(
        review=intent.review,
        target=intent.target,
        authority="ordinary-git",
        method=intent.method,
        previous_target=intent.previous_target,
        merge_base=intent.merge_base,
        result=intent.result,
        mapping=(
            RevisionMapping(
                source=SourceSnapshot(
                    commit=intent.review.reviewed.head, tree=intent.review.reviewed.tree
                ),
                result=intent.result,
            ),
        ),
        proof_refs=("remote:ordinary-update",),
    )


@pytest.fixture
def sent_record(native_proof):
    review = native_proof.review
    scope = DispatchScope(
        store="verified-store",
        project="aitm",
        story=review.story,
        cycle="pilot",
        policy=review.policy_digest,
        core_workflow="e" * 64,
        attempt=review.attempt,
        generation=review.generation,
        assignment="implementation-lease",
        repository_id=11,
        workflow_id=12,
        workflow_path=".github/workflows/delivery-pilot.yml",
        workflow_blob="a" * 40,
        workflow_sha256="b" * 64,
        actor_id=13,
        ref="refs/heads/candidate",
        commit=review.reviewed.head,
        tree=review.reviewed.tree,
    )
    return DispatchRecord(
        claim=DispatchClaim(scope=scope, commitment="f" * 64),
        sent_at="2026-12-11T17:45:01.721+00:00",
        send_id="exclusive-sender",
    )


@pytest.fixture
def provider_metadata():
    url = "https://github.com/fixture/repo/actions/runs/14"
    return {
        "run_id": 14,
        "run_attempt": 1,
        "check_suite_id": 15,
        "artifact_id": 16,
        "archive_sha256": "a" * 64,
        "subject_sha256": "b" * 64,
        "bundle_sha256": "c" * 64,
        "invocation": f"{url}/attempts/1",
        "run_url": url,
        "attempt_record_sha256": "d" * 64,
        "started_at": "2026-12-11T17:45:01+00:00",
        "job": {
            "job": 17,
            "name": "pilot",
            "started_at": "2026-12-11T17:45:02+00:00",
            "completed_at": "2026-12-11T17:46:02+00:00",
            "jobs_endpoint": "actions/runs/14/attempts/1/jobs?per_page=100",
            "check_endpoint": "check-runs/17",
            "jobs_record_sha256": "e" * 64,
            "check_record_sha256": "f" * 64,
        },
    }


def test_delivery_receipt_binds_hosted_validation_bytes(
    native_proof, sent_record, provider_metadata
):
    from aitm_core.delivery import hosted_receipt

    evidence = hosted_receipt.HostedRunEvidence.model_validate(provider_metadata)
    receipt = hosted_receipt.HostedValidationReceipt(
        sent=sent_record, evidence=evidence
    )
    proof = native_proof.with_hosted_validation(receipt)
    assert read_delivery_proof(proof.content, _verified_fact(proof)) == proof
    assert proof.hosted_validation.receipt == receipt
    assert proof.hosted_validation.digest == sha256(receipt.content).hexdigest()
    assert proof.digest != native_proof.digest
    assert b"hosted_validation" not in native_proof.content

    wire = proof.model_dump(by_alias=True)
    wire["hosted_validation"]["digest"] = "d" * 64
    with pytest.raises(ValueError, match="receipt digest"):
        type(proof).model_validate(wire)


@pytest.mark.parametrize(
    ("coordinate", "wrong"),
    [
        ("story", 1148),
        ("policy", "9" * 64),
        ("attempt", "earlier-attempt"),
        ("generation", 1),
        ("commit", "4" * 40),
        ("tree", "5" * 40),
    ],
)
def test_hosted_validation_rejects_rebinding_to_another_delivery(
    native_proof, sent_record, provider_metadata, coordinate, wrong
):
    from aitm_core.delivery import hosted_receipt

    claim = sent_record.claim
    sent_record = sent_record.model_copy(
        update={
            "claim": claim.model_copy(
                update={"scope": claim.scope.model_copy(update={coordinate: wrong})}
            )
        }
    )
    evidence = hosted_receipt.HostedRunEvidence.model_validate(provider_metadata)
    receipt = hosted_receipt.HostedValidationReceipt(
        sent=sent_record, evidence=evidence
    )
    with pytest.raises(ValueError, match="hosted validation"):
        native_proof.with_hosted_validation(receipt)


@pytest.mark.parametrize(
    ("field", "wrong"),
    [
        ("run_attempt", 2),
        ("invocation", "https://github.com/fixture/repo/actions/runs/14/attempts/2"),
        ("started_at", "2026-12-11T17:45:03+00:00"),
    ],
)
def test_hosted_validation_refuses_inconsistent_provider_metadata(
    provider_metadata, field, wrong
):
    from aitm_core.delivery import hosted_receipt

    with pytest.raises(ValueError):
        hosted_receipt.HostedRunEvidence.model_validate(
            provider_metadata | {field: wrong}
        )


@pytest.mark.parametrize("case", ["current", "wrong run", "untyped"])
def test_only_an_exact_registered_provider_observation_can_bind_validation(
    native_proof, sent_record, provider_metadata, monkeypatch, case
):
    from types import SimpleNamespace

    from aitm_core.delivery import hosted_receipt
    from aitm_core.models.operations import ReadExpectation

    claim = sent_record.claim
    assert sent_record.send_id is not None
    pins = (ReadExpectation(path="verified/sent.json", digest="1" * 64),)
    evidence = hosted_receipt.HostedRunEvidence.model_validate(provider_metadata)
    monkeypatch.setattr(
        hosted_receipt,
        "_read_sent",
        lambda *_: (sent_record, pins),
        raising=False,
    )

    def observe(scope, preimage, sent_at, run):
        if (scope, preimage, sent_at, run) != (
            claim.scope,
            "8" * 64,
            sent_record.sent_at,
            14,
        ):
            return None
        return evidence if case != "untyped" else provider_metadata

    ledger = SimpleNamespace(
        recover=lambda expected: "8" * 64 if expected == claim else None,
        acknowledged=lambda expected, sender: (
            (15 if case == "wrong run" else 14)
            if (expected, sender) == (claim, sent_record.send_id)
            else None
        ),
    )
    view = SimpleNamespace(
        authority=SimpleNamespace(
            ports=SimpleNamespace(hosted_validation_observation=observe),
            workspace=SimpleNamespace(installation=SimpleNamespace(repository=None)),
        )
    )
    monkeypatch.setattr(
        hosted_receipt, "_installed_ledger", lambda _: ledger, raising=False
    )

    if case == "current":
        proof, reads = hosted_receipt.observe_hosted_validation(view, native_proof)
        assert reads == pins
        assert proof.hosted_validation.receipt.evidence == evidence
        assert hosted_receipt.read_hosted_validation(view, proof) == pins
        with pytest.raises(ValueError):
            hosted_receipt.read_hosted_validation(view, native_proof)
    else:
        with pytest.raises(ValueError):
            hosted_receipt.observe_hosted_validation(view, native_proof)


def test_unenrolled_native_delivery_retains_ordinary_proof(native_proof, monkeypatch):
    from aitm_core.delivery import hosted_receipt

    monkeypatch.setattr(hosted_receipt, "_read_sent", lambda *_: None, raising=False)
    assert hosted_receipt.observe_hosted_validation(None, native_proof) == (
        native_proof,
        (),
    )


def test_enrolled_native_story_cannot_sign_off_with_advisory_unverified(
    monkeypatch,
):
    from types import SimpleNamespace as NS

    from aitm_core import signoff
    from aitm_core.evidence import CloseEvidence, EvidenceRequirement

    view = NS(
        story=16,
        attempt=None,
        life=NS(kind="story", workflow_state=NS(terminal=False)),
        state=object(),
        snapshot=NS(tree="verified", revision="published"),
        publication="verified",
        repo=NS(scoped_tree_path_names=lambda *_: ("enrolled.json",)),
        policy=NS(config=NS(enforcement=NS(mode="advisory"))),
    )
    monkeypatch.setattr(signoff, "_pending_authority", lambda *_: False)
    monkeypatch.setattr(
        signoff, "hosted_enrollment_paths", lambda *_: ("enrolled.json",)
    )
    monkeypatch.setattr(signoff, "_workflow", lambda *_: (None, None, None))
    monkeypatch.setattr(
        signoff,
        "inspect_close_evidence",
        lambda *_: CloseEvidence(requirement=EvidenceRequirement.DELIVERY),
    )
    monkeypatch.setattr(
        signoff,
        "_guards",
        lambda *_, **__: pytest.fail("Advisory signoff reached the write gate"),
    )
    result, retry = signoff._sign(
        view, NS(advisory_unverified=True), "enrolled-story-signoff"
    )
    assert (result.command.local, retry) == ("unavailable", False)


@pytest.mark.parametrize("changed", [False, True])
def test_native_delivery_retention_pins_hosted_dependencies_and_rechecks_observer(
    native_proof, sent_record, provider_metadata, monkeypatch, changed
):
    from types import SimpleNamespace as NS

    from aitm_core.delivery import hosted_receipt, record
    from aitm_core.events import StoryState
    from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
    from aitm_core.models.events import EventActor, validate_envelope
    from aitm_core.models.operations import OperationOwner, ReadExpectation
    from aitm_core.services import ServicePorts
    from aitm_core.store.backend import OperationResult, Snapshot

    hosted_pins = (
        ReadExpectation(path="registered/enrollment.json", digest="1" * 64),
        ReadExpectation(path="registered/sent.json", digest="2" * 64),
    )
    evidence = hosted_receipt.HostedRunEvidence.model_validate(provider_metadata)
    observed = hosted_receipt.HostedValidationReceipt(
        sent=sent_record, evidence=evidence
    )
    altered = observed.model_copy(
        update={"evidence": evidence.model_copy(update={"artifact_id": 999})}
    )
    native_authority = NS(
        owner=OperationOwner(
            actor=EventActor(kind="tool", harness="aitm-cli", session="pilot"),
            binding="implementation-lease",
            generation=native_proof.review.generation,
        ),
        workspace=NS(installation=object()),
        ports=ServicePorts(),
        require=lambda: "implementation-lease",
    )
    snapshot = Snapshot("verified", "1" * 40, "2" * 40)
    view = NS(
        story=native_proof.review.story,
        authority=native_authority,
        binding=native_authority.owner.binding,
        snapshot=snapshot,
        repo=NS(read_blobs=lambda _, paths: dict.fromkeys(paths)),
        evidence=NS(facts={}),
        state=StoryState(story_id=native_proof.review.story),
        policy=NS(source=NS(digest=native_proof.review.policy_digest)),
        raw=b"",
        capsules={native_proof.review.review_id: (b"retained capsule", None)},
        publication=PublicationOutcome.VERIFIED,
    )
    receipts = iter((observed, altered if changed else observed))

    def observe(selected, proof):
        if (selected, proof) == (view, native_proof):
            return proof.with_hosted_validation(next(receipts)), hosted_pins
        raise AssertionError("Native delivery changed before provider observation")

    def mutate(installation, operation, expected, *, ports):
        assert expected == snapshot
        assert set(hosted_pins).issubset(operation.change.read_set)
        (write,) = operation.change.writes
        (append,) = operation.change.events
        (event,) = append.records
        verified = validate_envelope(event)
        fact = record.DeliveryVerified.model_validate_json(dumps(verified.data))
        retained = record.read_delivery_proof(write.content, fact)
        assert retained.hosted_validation.digest == observed.digest
        authorization = ports.write_authorization(operation.owner, operation.change)
        return OperationResult(
            CommandResult(
                operation_id=operation.operation_id,
                local=LocalOutcome.COMPLETED
                if authorization.allowed
                else LocalOutcome.REFUSED,
                publication=PublicationOutcome.VERIFIED,
            ),
            expected,
        )

    monkeypatch.setattr(record, "observe_hosted_validation", observe)
    monkeypatch.setattr(record, "mutate", mutate)
    result, proof = record._retain_with_proof(view, native_proof, lambda: native_proof)
    assert result.command.local == ("refused" if changed else "completed")
    assert proof.hosted_validation.receipt == observed


@pytest.mark.parametrize(
    "defect",
    [
        None,
        "missing hosted binding",
        "missing native record",
        "missing native blob bytes",
        "symbolic native record",
        "wrong native operation",
        "unregistered native write",
        "wrong original journal",
        "changed original enrollment",
        "missing original sent claim",
    ],
)
def test_hosted_close_requires_the_exact_registered_native_write(
    tmp_path, monkeypatch, retained_closeout, sent_record, provider_metadata, defect
):
    from aitm_core import evidence
    from aitm_core.delivery import hosted_receipt
    from aitm_core.delivery.record import delivery_proof_path
    from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
    from aitm_core.models.operations import (
        AuthorityOrigin,
        ReadExpectation,
        WriteAuthorization,
        story_event_path,
    )
    from aitm_core.store.git_backend import _Record, _record_path

    view, _, _, plain = retained_closeout
    (row,) = view.evidence.facts["core.delivery.verified"]
    row.envelope.operation_id = "native-delivery"
    row.envelope.raw_record = b"verified delivery event bytes"
    receipt = hosted_receipt.HostedValidationReceipt(
        sent=sent_record,
        evidence=hosted_receipt.HostedRunEvidence.model_validate(provider_metadata),
    )
    proof = (
        plain
        if defect == "missing hosted binding"
        else plain.with_hosted_validation(receipt)
    )
    row.payload = _verified_fact(proof)

    journal_path = story_event_path(view.story)
    proof_path = delivery_proof_path(view.story, proof.digest)
    operation_path = _record_path(row.envelope.operation_id)
    inputs = {
        "hosted-enrollment.json": b"verified enrolled scope",
        "hosted-dispatch.json": b"verified sent claim",
    }
    reads = tuple(
        ReadExpectation(path=path, digest=sha256(raw).hexdigest())
        for path, raw in inputs.items()
    )
    # The finalizer consumes independent enrollment/claim adjudication. Supply its
    # positive result and vary only what the native write actually consumed.
    monkeypatch.setattr(hosted_receipt, "_read_sent", lambda _: (sent_record, reads))
    original = dict(inputs)
    if defect == "changed original enrollment":
        original["hosted-enrollment.json"] = b"another enrollment"
    if defect == "missing original sent claim":
        original.pop("hosted-dispatch.json")
    repo = DiscardRepository(tmp_path, {journal_path: view.raw, **original})
    repo.ref = view.repo.ref
    base = repo.tip()
    record = _Record(
        request_digest="0" * 64,
        base=base.revision,
        command=CommandResult(
            operation_id=(
                "independent-write"
                if defect == "wrong native operation"
                else row.envelope.operation_id
            ),
            local=LocalOutcome.COMPLETED,
            publication=PublicationOutcome.VERIFIED,
        ),
        reason=None,
        guards=(),
        preflight=None,
        authorization=WriteAuthorization(
            allowed=True,
            origin=(
                AuthorityOrigin.FIXTURE
                if defect == "unregistered native write"
                else AuthorityOrigin.REGISTERED
            ),
        ),
    )
    native_writes = {
        journal_path: view.raw + row.envelope.raw_record + b"\n",
        proof_path: proof.content,
        operation_path: record.model_dump_json().encode(),
    }
    if defect == "wrong original journal":
        native_writes[journal_path] = (
            b"another event\n" + row.envelope.raw_record + b"\n"
        )
    if defect == "missing native record":
        native_writes.pop(operation_path)
    if defect == "symbolic native record":
        has_regular_blob = repo.has_regular_blob
        monkeypatch.setattr(
            repo,
            "has_regular_blob",
            lambda tree, path: path != operation_path and has_regular_blob(tree, path),
        )
    native_origin = repo.create_commit(base, native_writes, row.envelope.operation_id)
    view.repo = repo
    view.snapshot = repo.create_commit(native_origin, inputs, "later-planning")
    if defect == "missing native blob bytes":
        read_blobs = repo.read_blobs

        def missing_record_bytes(tree, paths):
            found = read_blobs(tree, paths)
            if tree == view.snapshot.tree and operation_path in found:
                found[operation_path] = None
            return found

        monkeypatch.setattr(repo, "read_blobs", missing_record_bytes)
    basis = evidence.inspect_close_evidence(view)

    if defect is not None:
        assert basis == evidence.CloseEvidence(
            requirement=evidence.EvidenceRequirement.DELIVERY
        )
    else:
        assert basis.proof == proof
        assert f"hosted-validation:{receipt.digest}" in basis.proof_refs
        assert {pin.path: pin.digest for pin in basis.reads} == {
            **{pin.path: pin.digest for pin in reads},
            operation_path: sha256(native_writes[operation_path]).hexdigest(),
            proof_path: proof.digest,
            evidence.capsule_path(view.story, proof.review.review_id): sha256(
                b"capsule"
            ).hexdigest(),
        }


@pytest.mark.parametrize("enrolled", [False, True])
def test_recovery_closeout_cannot_substitute_for_enrolled_hosted_validation(
    monkeypatch, retained_closeout, sent_record, enrolled
):
    from aitm_core import evidence
    from aitm_core.delivery import hosted_receipt, recovery

    view, _, _, proof = retained_closeout
    recovered = recovery.RecoveryDeliveryView(
        authority=None,
        policy=view.policy,
        snapshot=view.snapshot,
        binding=view.binding,
        state=view.state,
        life=view.life,
        attempt=view.attempt,
        evidence=view.evidence,
        raw=view.raw,
        capsules=view.capsules,
        publication=None,
        checked=None,
        holder=None,
        recovery=None,
        reads=(),
    )
    previously_verified = evidence.CloseEvidence(proof=proof)
    monkeypatch.setattr(
        recovery, "inspect_recovery_close_evidence", lambda _: previously_verified
    )
    monkeypatch.setattr(
        hosted_receipt,
        "_read_sent",
        lambda _: (sent_record, ()) if enrolled else None,
    )
    expected = (
        evidence.CloseEvidence(requirement=evidence.EvidenceRequirement.DELIVERY)
        if enrolled
        else previously_verified
    )
    assert evidence.inspect_close_evidence(recovered) == expected
