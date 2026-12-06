"""Transformation approvals retain exact material and independent identities."""

from datetime import UTC, datetime

import pytest

from aitm_core.delivery.proofs import DeliveryReview, RevisionMapping
from aitm_core.delivery.transforms import (
    ApprovalAuthority,
    ApprovalObservation,
    ApprovedTransformation,
    CommitActor,
    CommitConstruction,
    TransformationPlan,
    TransformationRefused,
    TransformationUnavailable,
    TransformInputs,
    _independence,
)
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.source_review import CodeReviewSource
from aitm_core.reviews.topology import IdentityBinding, IdentityMapping, Participant


@pytest.fixture
def plan():
    target = DeliveryTarget(repository="example/project", ref="refs/heads/trunk")
    pre = "1" * 40
    source = SourceSnapshot(commit="2" * 40, tree="3" * 40)
    result = SourceSnapshot(commit="4" * 40, tree="5" * 40)
    reviewed = CodeReviewSource(
        kind="code",
        repository=target.repository,
        scope=target.ref,
        base=pre,
        head=source.commit,
        tree=source.tree,
        input_manifest="a" * 64,
    )
    review = DeliveryReview(
        story=47,
        attempt="test-attempt",
        generation=1,
        review_id="source-review",
        activation_event="activated",
        capsule_digest="b" * 64,
        policy_digest="c" * 64,
        activation_capture="a" * 64,
        reviewed=reviewed,
        proof_refs=("review:activation",),
    )
    actor = CommitActor(
        name="Planner",
        email="planner@example.invalid",
        when=datetime(2026, 1, 1, tzinfo=UTC),
    )
    inputs = TransformInputs(
        review=review,
        target=target,
        previous_target=pre,
        merge_base=pre,
        method="squash",
        committer=actor,
        squash_message="Review applied\n",
    )
    body = CommitConstruction(
        tree=result.tree,
        parent=pre,
        author=actor.header,
        committer=actor.header,
        message=b"Review applied\n",
    )
    return TransformationPlan(
        inputs=inputs,
        construction=(body,),
        mapping=(RevisionMapping(source=source, result=result),),
    )


def test_approved_transformation_round_trips_exact_construction_and_mapping(plan):
    observation = ApprovalObservation(
        plan_digest=plan.digest,
        expected_result=plan.result,
        reviewer=Participant("fixture", "peer", "provider"),
        proof_refs=("peer:approved",),
    )
    approved = ApprovedTransformation(plan=plan, approval=observation)
    retained = ApprovedTransformation.model_validate_json(approved.content)
    assert retained == approved and retained.digest == approved.digest
    assert retained.plan.construction[0].raw == plan.construction[0].raw


@pytest.mark.parametrize("mutation", ["changed-plan", "changed-result"])
def test_approval_does_not_transfer_to_changed_plan_or_result(plan, mutation):
    digest = "f" * 64 if mutation == "changed-plan" else plan.digest
    result = (
        plan.result.model_copy(update={"tree": "f" * 40})
        if mutation == "changed-result"
        else plan.result
    )
    observation = ApprovalObservation(
        plan_digest=digest,
        expected_result=result,
        reviewer=Participant("fixture", "peer", "provider"),
        proof_refs=("peer:changed",),
    )
    with pytest.raises(ValueError, match="exact transformation or expected result"):
        ApprovedTransformation(plan=plan, approval=observation)


@pytest.mark.parametrize(
    "defect", ["empty", "same-session", "unknown", "same-provider"]
)
def test_approval_requires_documented_independence_from_every_holder(plan, defect):
    writer = Participant("fixture", "writer", "agent")
    prior = Participant("fixture", "retired", "different-agent")
    peer = Participant("review", "peer", "provider")
    implementations = () if defect == "empty" else (writer, prior)
    entries = [
        IdentityBinding(writer, "writer", "writer-family"),
        IdentityBinding(prior, "retired", "retired-family"),
    ]
    if defect != "unknown":
        entries.append(
            IdentityBinding(
                peer,
                "retired" if defect == "same-session" else "reviewer",
                "retired-family"
                if defect in ("same-session", "same-provider")
                else "reviewer-family",
            )
        )
    authority = ApprovalAuthority(
        implementations,
        IdentityMapping("retained-identity", tuple(entries)),
        "distinct-provider",
    )
    approval = ApprovalObservation(
        plan_digest=plan.digest,
        expected_result=plan.result,
        reviewer=peer,
        proof_refs=("peer:approval",),
    )
    kind = TransformationUnavailable if defect == "empty" else TransformationRefused
    with pytest.raises(kind):
        _independence(authority, approval)


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ("actor", "reproducible Git identity"),
        ("strategy", "must bind a reviewed target"),
        ("literal message", "must bind a reviewed target"),
        ("author header", "headers are not reproducible"),
        ("message bytes", "cannot contain NUL"),
        ("source history", "mapping disagrees with reviewed source"),
        ("squash construction", "squash has one result"),
        ("ordered parents", "construction disagrees with ordered result"),
    ],
)
def test_transform_models_reject_inexact_commit_construction(plan, change, message):
    (body,) = plan.construction
    inputs = plan.inputs
    with pytest.raises(ValueError, match=message):
        if change == "actor":
            CommitActor(
                name="bad\nname",
                email=inputs.committer.email,
                when=inputs.committer.when,
            )
        elif change in ("strategy", "literal message"):
            TransformInputs.model_validate(
                inputs.model_dump()
                | (
                    {"method": "rebase"}
                    if change == "strategy"
                    else {"squash_message": "missing newline"}
                )
            )
        elif change == "author header":
            CommitConstruction.model_validate(
                body.model_dump() | {"author": b"bad-header"}
            )
        elif change == "message bytes":
            CommitConstruction.model_validate(
                body.model_dump() | {"message": b"bad\x00message"}
            )
        else:
            options = plan.model_dump(by_alias=True)
            if change == "source history":
                options["mapping"][0]["source"]["tree"] = "9" * 40
            elif change == "squash construction":
                options["construction"] = (body, body)
            else:
                options["construction"][0]["parent"] = "9" * 40
            TransformationPlan.model_validate(options)


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("same base and head", "No reviewed source commits"),
        ("nonlinear history", "must be a linear history"),
        ("changed base", "merge base differs"),
        ("changed tree", "reviewed source tree differs"),
        ("ambiguous author", "unsupported author or encoding"),
    ],
)
def test_plan_depends_on_literal_linear_history_and_original_author(
    plan, case, reason, monkeypatch
):
    from types import SimpleNamespace

    from aitm_core.delivery import transforms

    original = plan.mapping[-1].source
    base = plan.inputs.merge_base
    repo = SimpleNamespace(
        read_commit_object=lambda _: b"author two\nauthor one\n\nmessage"
    )
    parents = (base, "f" * 40) if case == "nonlinear history" else (base,)
    written = (
        original.model_copy(update={"tree": "f" * 40})
        if case == "changed tree"
        else original
    )
    monkeypatch.setattr(transforms, "commit_and_parents", lambda *_: (written, parents))
    monkeypatch.setattr(
        transforms,
        "exact_merge_base",
        lambda *_: "9" * 40 if case == "changed base" else base,
    )
    with pytest.raises(TransformationRefused, match=reason):
        if case in {"changed base", "changed tree"}:
            transforms._plan_in_objects(repo, plan.inputs)
        elif case == "ambiguous author":
            transforms._original_author(repo, original)
        else:
            transforms._linear_source(
                repo, base if case == "same base and head" else original.commit, base
            )


@pytest.mark.parametrize(
    ("case", "error", "reason"),
    [
        ("changed inputs", TransformationRefused, "strategy, target, base or source"),
        ("changed reproduction", TransformationRefused, "cannot be reproduced"),
        ("missing observer", TransformationUnavailable, "approval is unavailable"),
        ("different result", TransformationRefused, "does not cover the exact plan"),
        (
            "git unavailable",
            TransformationUnavailable,
            "scratch object store is unavailable",
        ),
    ],
)
def test_transformation_requires_a_fresh_exact_reproduction_and_observed_approval(
    plan, case, error, reason, monkeypatch
):
    from contextlib import contextmanager

    from aitm_core.delivery import transforms

    repo = object()
    current = plan.inputs
    if case == "changed inputs":
        current = current.model_copy(update={"squash_message": "different request\n"})

    def reproduce(repository, inputs):
        assert repository is repo and inputs is current
        return object() if case == "changed reproduction" else plan

    def observe(proposed):
        assert proposed is plan
        return ApprovalObservation(
            plan_digest=plan.digest,
            expected_result=plan.result.model_copy(update={"commit": "f" * 40}),
            reviewer=Participant("fixture", "peer", "provider"),
            proof_refs=("peer:approved",),
        )

    @contextmanager
    def unavailable_scratch(repository):
        assert repository is repo
        raise OSError("scratch object store is unavailable")
        yield

    with pytest.raises(error, match=reason):
        if case == "git unavailable":
            monkeypatch.setattr(transforms, "_current_target", lambda *_: None)
            monkeypatch.setattr(transforms, "isolated_objects", unavailable_scratch)
            transforms.plan_transformation(repo, current)
        else:
            monkeypatch.setattr(transforms, "plan_transformation", reproduce)
            transforms.approve_transformation(
                repo,
                current,
                plan,
                object(),
                None if case == "missing observer" else observe,
            )


@pytest.mark.parametrize(
    ("case", "error", "reason"),
    [
        ("changed request", TransformationRefused, "strategy, target, base or source"),
        ("unreproducible plan", TransformationRefused, "cannot be reproduced"),
        (
            "wrong imported tree",
            TransformationRefused,
            "disagrees with the approved object",
        ),
        ("invalid scratch tree", TransformationRefused, "scratch tree changed"),
        ("unable to import", TransformationUnavailable, "pack read failed"),
    ],
)
def test_materialization_refuses_unverified_changes_and_preserves_error_category(
    plan, case, error, reason, monkeypatch
):
    from contextlib import nullcontext
    from types import SimpleNamespace

    from aitm_core.delivery import transforms

    current = plan.inputs
    approval = ApprovalObservation(
        plan_digest=plan.digest,
        expected_result=plan.result,
        reviewer=Participant("fixture", "peer", "provider"),
        proof_refs=("peer:approved",),
    )
    approved = ApprovedTransformation(plan=plan, approval=approval)
    if case == "changed request":
        current = current.model_copy(update={"squash_message": "changed request\n"})
    imported = []

    def pack(revision, *, previous_target, reviewed_head):
        assert (revision, previous_target, reviewed_head) == (
            plan.result.commit,
            current.previous_target,
            current.review.reviewed.head,
        )
        if case == "invalid scratch tree":
            raise transforms.DeliveryTreeError("scratch tree changed")
        return b"verified pack"

    def import_pack(raw):
        if case == "unable to import":
            raise OSError("pack read failed")
        imported.append(raw)

    repo = SimpleNamespace(import_object_pack=import_pack)
    scratch = SimpleNamespace(pack_transformation_objects=pack)
    monkeypatch.setattr(transforms, "_current_target", lambda *_: None)
    monkeypatch.setattr(transforms, "isolated_objects", lambda _: nullcontext(scratch))
    monkeypatch.setattr(
        transforms,
        "_plan_in_objects",
        lambda *_: object() if case == "unreproducible plan" else plan,
    )
    monkeypatch.setattr(
        transforms,
        "commit_and_parents",
        lambda *_: (
            plan.result.model_copy(update={"tree": "9" * 40}),
            (current.previous_target,),
        ),
    )
    with pytest.raises(error, match=reason):
        transforms.materialize_transformation(repo, current, approved)
    assert imported == ([b"verified pack"] if case == "wrong imported tree" else [])
