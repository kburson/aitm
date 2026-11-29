"""Reproduce approved transformation objects against actual Git histories."""

from datetime import UTC, datetime

from aitm_core.delivery.proofs import DeliveryReview
from aitm_core.delivery.transforms import (
    ApprovalAuthority,
    ApprovalObservation,
    CommitActor,
    TransformInputs,
    approve_transformation,
    materialize_transformation,
    plan_transformation,
)
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.source_review import CodeReviewSource
from aitm_core.reviews.topology import IdentityBinding, IdentityMapping, Participant
from aitm_core.store.objects import Repository
from tests.integration.test_c08 import commit_file, git, identify


def test_transform_mapping_reproduces_order_and_keeps_refs_unchanged(tmp_path):
    git(tmp_path, "init", "-q", "-b", "trunk")
    identify(tmp_path)
    base = commit_file(tmp_path, "base", b"base\n")
    git(tmp_path, "switch", "-q", "-c", "work")
    first = commit_file(tmp_path, "one", b"first delta\n")
    head = commit_file(tmp_path, "two", b"second delta\n")
    git(tmp_path, "switch", "-q", "trunk")
    previous = commit_file(tmp_path, "target", b"unrelated target delta\n")
    repo = Repository(tmp_path, "refs/heads/records")
    target = DeliveryTarget(repository="fixture", ref="refs/heads/trunk")
    review = DeliveryReview(
        story=16,
        attempt="attempt",
        generation=1,
        review_id="pass",
        activation_event="activation",
        capsule_digest="a" * 64,
        policy_digest="b" * 64,
        activation_capture="c" * 64,
        proof_refs=("review:pass",),
        reviewed=CodeReviewSource(
            kind="code",
            repository=target.repository,
            scope=target.ref,
            base=previous,
            head=head,
            tree=repo.read_tree(head).tree,
            input_manifest="c" * 64,
        ),
    )
    actor = CommitActor(
        name="Recorded Committer",
        email="recorded@example.invalid",
        when=datetime(2026, 1, 1, tzinfo=UTC),
    )
    implementer = Participant("fixture", "writer", "agent")
    reviewer = Participant("fixture", "reviewer", "peer")
    identity = IdentityMapping(
        "observed fixture identities",
        (
            IdentityBinding(implementer, "writer", "agent"),
            IdentityBinding(reviewer, "reviewer", "peer"),
        ),
    )
    authority = ApprovalAuthority((implementer,), identity, "distinct-provider")
    observed_refs = git(tmp_path, "show-ref")
    observed_status = git(tmp_path, "status", "--porcelain")
    for method in ("squash", "rebase"):
        inputs = TransformInputs(
            review=review,
            target=target,
            previous_target=previous,
            merge_base=base,
            method=method,
            committer=actor,
            squash_message="Reviewed squash\n" if method == "squash" else None,
        )
        plan = plan_transformation(repo, inputs)
        assert plan_transformation(repo, inputs) == plan
        assert [row.source.commit for row in plan.mapping] == [first, head]
        if method == "squash":
            assert len({row.result.commit for row in plan.mapping}) == 1
        else:
            assert len({row.result.commit for row in plan.mapping}) == 2
        assert repo._run("cat-file", "-e", plan.result.commit).returncode
        observed = ApprovalObservation(
            plan_digest=plan.digest,
            expected_result=plan.result,
            reviewer=reviewer,
            proof_refs=(f"external-review:{plan.digest}",),
        )
        approved = approve_transformation(
            repo, inputs, plan, authority, lambda _: observed
        )
        assert approved.plan == plan
        assert materialize_transformation(repo, inputs, approved) == plan.result
        assert git(tmp_path, "show", f"{plan.result.commit}:one") == "first delta"
        assert git(tmp_path, "show", f"{plan.result.commit}:two") == "second delta"
        assert (
            git(tmp_path, "show", f"{plan.result.commit}:target")
            == "unrelated target delta"
        )
        assert git(tmp_path, "show-ref") == observed_refs
        assert git(tmp_path, "status", "--porcelain") == observed_status
    commit_file(tmp_path, "later", b"target moved\n")
    import pytest

    from aitm_core.delivery.transforms import TransformationRefused

    with pytest.raises(TransformationRefused, match="target"):
        approve_transformation(repo, inputs, plan, authority, lambda _: observed)

    conflicting = commit_file(tmp_path, "one", b"conflicting target delta\n")
    conflict_review = review.model_copy(
        update={"reviewed": review.reviewed.model_copy(update={"base": conflicting})}
    )
    conflict = inputs.model_copy(
        update={"previous_target": conflicting, "review": conflict_review}
    )
    with pytest.raises(TransformationRefused, match="conflict resolution"):
        plan_transformation(repo, conflict)
    assert git(tmp_path, "rev-parse", "HEAD") == conflicting
