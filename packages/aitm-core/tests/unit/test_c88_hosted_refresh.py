"""Hosted delivery retains original XPR while using the refreshed candidate."""

from unittest.mock import Mock

import pytest

from aitm_core.delivery import observe
from aitm_core.delivery.intent import (
    DeliveryClaim,
    DeliveryIntent,
    HostedMergeReservation,
    TargetMutationGrant,
)
from aitm_core.delivery.observe import DeliveryInputs, DeliveryObservation
from aitm_core.delivery.proofs import (
    DeliveryReview,
    RecoveryDeliveryReference,
    RevisionMapping,
    VerifiedDeliveryProof,
)
from aitm_core.delivery.record import _verified_fact, read_delivery_proof
from aitm_core.delivery.refresh import HostedCheckReceipt, RefreshedDeliveryApplication
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.operations import ReadExpectation
from aitm_core.verification.review_equivalence import compare_review_scope
from tests.unit.test_c99_review_equivalence import scopes


def delivery_material():
    previous, current = scopes()
    prior = previous.activation.candidate_admission
    app = RefreshedDeliveryApplication(
        equivalence=compare_review_scope(previous, current),
        admission=prior.model_copy(
            update={
                "base": current.scope.source.base,
                "hosted_tested": current.scope.tested,
            }
        ),
        ci=HostedCheckReceipt(
            candidate=current.scope.hosted,
            outcome="passed",
            proof_ref="authenticated-ci:run:attempt",
        ),
    )
    review = DeliveryReview(
        story=511,
        attempt="attempt-1",
        generation=1,
        review_id=previous.activation.review_id,
        activation_event=previous.activation_event,
        capsule_digest="8" * 64,
        policy_digest="3" * 64,
        activation_capture="d" * 64,
        reviewed=previous.scope.source,
        proof_refs=previous.activation.proof_refs,
    )
    target = DeliveryTarget(
        repository=previous.scope.source.repository, ref=previous.scope.source.scope
    )
    return app, review, target, SourceSnapshot(commit="9" * 40, tree="0" * 40)


def intent_for(material, refreshed):
    app, review, target, result = material
    return DeliveryIntent(
        review=review,
        target=target,
        previous_target=("4" if refreshed else "a") * 40,
        merge_base="a" * 40,
        method="merge",
        result=result,
        application=app if refreshed else None,
    )


def test_application_binds_original_xpr_and_current_hosted_candidate():
    material = delivery_material()
    old, fresh = (intent_for(material, refreshed) for refreshed in (False, True))
    assert fresh.review == old.review
    assert fresh.review.reviewed.base == "a" * 40
    assert fresh.application.ci.candidate.base == "4" * 40
    assert fresh.digest != old.digest
    assert DeliveryIntent.model_validate_json(fresh.content) == fresh
    old_grant = TargetMutationGrant(
        intent=old.digest, authorization="old", proof_refs=("old",)
    )
    with pytest.raises(ValueError, match="does not authorize"):
        DeliveryClaim(
            intent=fresh, grant=old_grant, binding="lease", code_revision="a" * 40
        )


@pytest.mark.parametrize(
    "mismatch", ["story", "activation", "diff", "test-tree", "incarnation", "ci-base"]
)
def test_mixed_hosted_refresh_evidence_is_refused(mismatch):
    app, review, target, result = delivery_material()
    if mismatch == "story":
        review = review.model_copy(update={"story": 999})
    elif mismatch == "activation":
        review = review.model_copy(update={"activation_event": "foreign"})
    elif mismatch in {"diff", "incarnation"}:
        change = (
            {"diff_digest": "7" * 64}
            if mismatch == "diff"
            else {"incarnation": "foreign"}
        )
        current = app.equivalence.candidate.model_copy(update=change)
        app = app.model_copy(
            update={
                "equivalence": app.equivalence.model_copy(update={"candidate": current})
            }
        )
    elif mismatch == "test-tree":
        tested = SourceSnapshot(commit="5" * 40, tree="7" * 40)
        app = app.model_copy(
            update={
                "admission": app.admission.model_copy(update={"hosted_tested": tested})
            }
        )
    else:
        app = app.model_copy(
            update={
                "ci": app.ci.model_copy(
                    update={"candidate": app.equivalence.previous.hosted}
                )
            }
        )
    with pytest.raises(ValueError):
        intent_for((app, review, target, result), True)


def test_verified_hosted_application_round_trips_and_preserves_closeout_origin(
    monkeypatch,
):
    app, review, target, result = delivery_material()
    source = SourceSnapshot(commit="b" * 40, tree="c" * 40)
    parents = ("4" * 40, source.commit)
    objects = {source.commit: (source, ()), result.commit: (result, parents)}
    monkeypatch.setattr(
        observe, "commit_and_parents", lambda _, commit: objects[commit]
    )
    monkeypatch.setattr(observe, "exact_merge_base", lambda *_: "a" * 40)
    monkeypatch.setattr(observe, "clean_integration_tree", lambda *_: result.tree)
    inputs = DeliveryInputs(
        target=target,
        previous_target=parents[0],
        merge_base="a" * 40,
        method="merge",
        review=review,
        application=app,
    )
    receipt = DeliveryObservation(
        target=target,
        previous=parents[0],
        result=result.commit,
        method="merge",
        authority="fixture",
        proof_refs=("delivery-claim:fixture", "host-effect:fixture"),
    )
    assert observe.verify_integration(Mock(), inputs, receipt).status == "refused"
    verified = observe.verify_integration(
        Mock(), inputs, receipt, authority="managed-git"
    )
    assert verified.status == "verified"
    proof = verified.proof
    assert proof.review == review and proof.application == app
    assert proof.ordered_parents == parents
    assert proof.previous_target != proof.review.reviewed.base
    assert read_delivery_proof(proof.content, _verified_fact(proof)) == proof
    wrong = proof.model_copy(update={"application": None})
    assert read_delivery_proof(wrong.content, _verified_fact(wrong)) is None
    objects[result.commit] = (result, parents[::-1])
    assert (
        observe.verify_integration(
            Mock(), inputs, receipt, authority="managed-git"
        ).status
        == "refused"
    )


def test_ordinary_c41_intent_and_claim_keep_canonical_v1_bytes():
    material = delivery_material()
    _, review, target, result = material
    intent = intent_for(material, False)
    claim = DeliveryClaim(
        intent=intent,
        grant=TargetMutationGrant(
            intent=intent.digest, authorization="ordinary", proof_refs=("grant",)
        ),
        binding="binding",
        code_revision="a" * 40,
    )
    proof = VerifiedDeliveryProof(
        review=review,
        target=target,
        authority="managed-git",
        method="merge",
        previous_target="a" * 40,
        merge_base="a" * 40,
        result=result,
        ordered_parents=("a" * 40, "b" * 40),
        mapping=(
            RevisionMapping(
                source=SourceSnapshot(commit="b" * 40, tree="c" * 40), result=result
            ),
        ),
        proof_refs=("ordinary:proof",),
    )
    assert (
        intent.digest
        == "c879bac59fffc03b5cacf19ec84e0ec23cc97766e373f8cbe118a79a59a4cd3b"
    )
    assert (
        claim.digest
        == "92c13fd5abffc2c6132f8350eca17af22894f0a0f0df5ab6f0e5a32afa218573"
    )
    assert (
        proof.digest
        == "d62ee8862f6e30d98be71599cf52fc6d6f6e22ca26650112293c257f8f287bd9"
    )
    assert read_delivery_proof(proof.content, _verified_fact(proof)) == proof


def test_unresolved_c103_claim_cannot_be_replaced_by_equivalent_advance(monkeypatch):
    from contextlib import nullcontext
    from types import SimpleNamespace

    from aitm_core.delivery import hosted
    from aitm_core.delivery.reconcile import claim_fact
    from aitm_core.models.operations import ReadExpectation

    material = delivery_material()
    old, fresh = (intent_for(material, refreshed) for refreshed in (False, True))
    reservation = hosted.HostedMergeReservation(
        repository=fresh.target.repository,
        pull_request=17,
        incarnation="implementation-1",
        dispatch="send-current",
        read=ReadExpectation(path=".aitm/managed/revision-1.json", digest="7" * 64),
    )
    old_claim = DeliveryClaim(
        intent=old,
        grant=TargetMutationGrant(
            intent=old.digest, authorization="old", proof_refs=("grant",)
        ),
        binding="binding",
        code_revision="a" * 40,
    )
    existing = SimpleNamespace(payload=claim_fact(old_claim))
    view = SimpleNamespace(
        evidence=SimpleNamespace(facts={"core.delivery.admitted": (existing,)})
    )
    authority = SimpleNamespace(
        story=fresh.review.story, workspace=SimpleNamespace(lock=nullcontext)
    )
    monkeypatch.setattr(hosted, "_load", lambda *a, **kw: view)
    unauthorized_publication = Mock()
    monkeypatch.setattr(hosted, "_admit", unauthorized_publication)

    result = hosted.publish_hosted_claim(authority, fresh, reservation=reservation)
    assert result.status == "pending"
    assert result.claim is None
    assert "unresolved" in result.reason
    unauthorized_publication.assert_not_called()
    assert view.evidence.facts["core.delivery.admitted"] == (existing,)


def test_hosted_closeout_uses_exact_admitted_manifest():
    from types import SimpleNamespace

    from aitm_core.delivery.hosted import (
        HostedMergeReservation,
        hosted_closeout_claim,
        hosted_dispatch_reference,
    )
    from aitm_core.delivery.reconcile import claim_fact
    from aitm_core.models.operations import ReadExpectation
    from aitm_core.reducers.evidence import ObservedFact

    material = delivery_material()
    app, _, _, result = material
    intent = intent_for(material, True)
    reservation = HostedMergeReservation(
        repository=intent.target.repository,
        pull_request=17,
        incarnation="implementation-1",
        dispatch="send-current",
        read=ReadExpectation(path=".aitm/managed/revision-1.json", digest="7" * 64),
    )
    claim = DeliveryClaim(
        intent=intent,
        hosted=reservation,
        publication_attempt="1" * 32,
        binding="binding",
        code_revision="a" * 40,
        grant=TargetMutationGrant(
            intent=intent.digest, authorization="new", proof_refs=("grant",)
        ),
    )
    row = ObservedFact(
        envelope=SimpleNamespace(
            sequence=10,
            operation_id=claim.operation,
            policy_digest=intent.review.policy_digest,
        ),
        payload=claim_fact(claim),
    )
    proof = VerifiedDeliveryProof(
        review=intent.review,
        target=intent.target,
        authority="managed-git",
        method=intent.method,
        previous_target=intent.previous_target,
        merge_base=intent.merge_base,
        result=result,
        ordered_parents=(intent.previous_target, app.ci.candidate.source.commit),
        mapping=(RevisionMapping(source=app.ci.candidate.source, result=result),),
        proof_refs=(f"delivery-claim:{claim.digest}", hosted_dispatch_reference(claim)),
        application=app,
    )
    repo = Mock()
    repo.read_blobs.return_value = {intent.manifest_path: claim.content}
    view = SimpleNamespace(
        repo=repo,
        snapshot=SimpleNamespace(tree="planning"),
        evidence=SimpleNamespace(facts={"core.delivery.admitted": (row,)}),
    )
    assert hosted_closeout_claim(view, proof, before_sequence=11) == ReadExpectation(
        path=intent.manifest_path,
        digest=claim.digest,
    )
    assert hosted_closeout_claim(view, proof, before_sequence=10) is None
    forged = proof.model_copy(
        update={
            "proof_refs": (
                f"delivery-claim:{claim.digest}",
                "host-effect:wrong-dispatch",
            )
        }
    )
    assert hosted_closeout_claim(view, forged, before_sequence=11) is None
    repo.read_blobs.return_value = {intent.manifest_path: None}
    assert hosted_closeout_claim(view, proof, before_sequence=11) is None


def test_hosted_claim_cannot_use_xpr_superseded_by_new_changes(monkeypatch):
    from types import SimpleNamespace

    from aitm_core.delivery import hosted

    material = delivery_material()
    intent = intent_for(material, True)
    previous, _ = scopes()
    activation = SimpleNamespace(
        envelope=SimpleNamespace(id=intent.review.activation_event, sequence=5)
    )
    revised = SimpleNamespace(
        envelope=SimpleNamespace(sequence=7),
        payload=SimpleNamespace(attempt=intent.review.attempt, verdict="changes"),
    )
    effective = {intent.review.review_id: previous.activation}
    facts = {"core.review.activated": (activation,)}
    view = SimpleNamespace(
        evidence=SimpleNamespace(effective_reviews=effective, facts=facts)
    )
    monkeypatch.setattr(hosted, "_effective", lambda *_: intent.review)
    assert hosted._review_current(view, intent)
    facts["core.review.recorded"] = (revised,)
    assert not hosted._review_current(view, intent)
    assert hosted._review_current(view, intent, before_send=False)


def test_hosted_publication_replay_cannot_authorize_a_second_send(monkeypatch):
    from contextlib import nullcontext
    from types import SimpleNamespace

    from aitm_core.delivery import hosted
    from aitm_core.models.common import LocalOutcome, PublicationOutcome
    from aitm_core.models.operations import ReadExpectation

    intent = intent_for(delivery_material(), True)
    reservation = hosted.HostedMergeReservation(
        repository=intent.target.repository,
        pull_request=17,
        incarnation="implementation-1",
        dispatch="send-current",
        read=ReadExpectation(path=".aitm/managed/revision-1.json", digest="7" * 64),
    )
    grant = TargetMutationGrant(
        intent=intent.digest, authorization="new", proof_refs=("grant",)
    )
    authority = SimpleNamespace(
        story=intent.review.story,
        workspace=SimpleNamespace(lock=nullcontext),
        ports=SimpleNamespace(delivery_mutation_authority=lambda _: grant),
    )
    view = SimpleNamespace(
        story=intent.review.story,
        raw=b"journal",
        snapshot=object(),
        binding=SimpleNamespace(identity="binding"),
        policy=SimpleNamespace(revision="a" * 40),
        evidence=SimpleNamespace(facts={}),
        publication=PublicationOutcome.VERIFIED,
    )
    monkeypatch.setattr(hosted, "_load", lambda *a, **kw: view)
    monkeypatch.setattr(hosted, "_review_current", lambda *_: True)
    monkeypatch.setattr(
        hosted, "_reservation_reads", lambda *a, **kw: (reservation.read,)
    )
    monkeypatch.setattr(hosted, "_validate_expected", lambda *_: None)
    claims = []

    def admit(_, claim, **__):
        claims.append(claim)
        publication = (
            PublicationOutcome.PENDING
            if len(claims) == 1
            else PublicationOutcome.VERIFIED
        )
        return SimpleNamespace(
            command=SimpleNamespace(
                local=LocalOutcome.COMPLETED, publication=publication
            ),
            reason=None,
            snapshot=view.snapshot,
        )

    monkeypatch.setattr(hosted, "_admit", admit)
    monkeypatch.setattr(hosted, "read_claim", lambda *_: claims[0])
    first = hosted.publish_hosted_claim(authority, intent, reservation=reservation)
    second = hosted.publish_hosted_claim(authority, intent, reservation=reservation)

    assert first.status == "pending" and first.claim is None
    assert second.status == "conflict" and second.claim is None
    assert claims[0].digest != claims[1].digest
    assert claims[0].operation != claims[1].operation
    assert claims[0].intent.manifest_path == claims[1].intent.manifest_path


@pytest.mark.parametrize(
    ("condition", "message"),
    [
        ("unpublished", "published reservation"),
        ("missing-attempt", "fresh publication identity"),
        ("foreign-repository", "different repository"),
        ("foreign-incarnation", "differs from the hosted reservation"),
        ("exact", None),
    ],
)
def test_refreshed_claim_requires_exact_published_reservation(condition, message):
    intent = intent_for(delivery_material(), True)
    candidate = intent.application.equivalence.candidate
    reservation_fields = {
        "repository": (
            "alternate/repository"
            if condition == "foreign-repository"
            else intent.target.repository
        ),
        "pull_request": candidate.pull_request,
        "incarnation": (
            "alternate-incarnation"
            if condition == "foreign-incarnation"
            else candidate.incarnation
        ),
        "dispatch": "send-current",
        "read": ReadExpectation(
            path=".aitm/managed/revision-1.json",
            digest=None if condition == "unpublished" else "7" * 64,
        ),
    }
    if condition == "unpublished":
        with pytest.raises(ValueError, match=message):
            HostedMergeReservation(**reservation_fields)
        return

    reservation = HostedMergeReservation(**reservation_fields)
    claim_fields = {
        "intent": intent,
        "grant": TargetMutationGrant(
            intent=intent.digest, authorization="exact-grant", proof_refs=("grant",)
        ),
        "binding": "binding",
        "code_revision": "a" * 40,
        "hosted": reservation,
        "publication_attempt": None if condition == "missing-attempt" else "1" * 32,
    }
    if message is not None:
        with pytest.raises(ValueError, match=message):
            DeliveryClaim(**claim_fields)
        return

    claim = DeliveryClaim(**claim_fields)
    assert claim.hosted == reservation
    assert DeliveryClaim.model_validate_json(claim.content) == claim
    assert claim.operation == f"{intent.operation}-{claim.publication_attempt}"


def test_refreshed_proof_rejects_ordinary_git_authority():
    application, review, target, result = delivery_material()
    source = application.ci.candidate.source
    previous = application.ci.candidate.base
    with pytest.raises(ValueError, match="requires managed hosted authority"):
        VerifiedDeliveryProof(
            review=review,
            target=target,
            authority="ordinary-git",
            method="merge",
            previous_target=previous,
            merge_base=review.reviewed.base,
            result=result,
            ordered_parents=(previous, source.commit),
            mapping=(RevisionMapping(source=source, result=result),),
            application=application,
            proof_refs=("observation",),
        )


def test_recovery_proof_rejects_managed_git_authority():
    _, review, target, result = delivery_material()
    recovery = RecoveryDeliveryReference(
        authority_id="recovery-authority",
        close_event="close",
        reopen_event="reopen",
        holder_event="holder",
        binding="recovered-binding",
        disposition_event="restore",
        mode="restored",
    )
    source = SourceSnapshot(commit=review.reviewed.head, tree=review.reviewed.tree)
    with pytest.raises(ValueError, match="requires ordinary Git observation"):
        VerifiedDeliveryProof(
            review=review.model_copy(update={"recovery": recovery}),
            target=target,
            authority="managed-git",
            method="merge",
            previous_target=review.reviewed.base,
            merge_base=review.reviewed.base,
            result=result,
            ordered_parents=(review.reviewed.base, source.commit),
            mapping=(RevisionMapping(source=source, result=result),),
            proof_refs=("observation",),
        )
