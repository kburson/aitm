"""Reproduce approved transformation objects against seeded Git histories."""

from datetime import UTC, datetime

import pytest

from aitm_core.delivery import trees
from aitm_core.delivery.proofs import DeliveryReview
from aitm_core.delivery.transforms import (
    ApprovalAuthority,
    ApprovalObservation,
    CommitActor,
    TransformationRefused,
    TransformInputs,
    approve_transformation,
    materialize_transformation,
    plan_transformation,
)
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.source_review import CodeReviewSource
from aitm_core.reviews.topology import IdentityBinding, IdentityMapping, Participant
from aitm_core.store.bundle_filesystem import BUNDLE_FILESYSTEM
from aitm_core.store.objects import GitRuntimeProfile
from tests.support.c07 import DEFAULT
from tests.support.replay import VERIFICATION
from tests.support.replay import replay_commands as replay_commands
from tests.support.transformation_objects import AUTHOR, TransformationRepository


def test_isolated_object_setup_preserves_profile_and_cleans_up_on_failure(
    tmp_path, monkeypatch, replay_commands
):
    repo = TransformationRepository(tmp_path / "source with spaces")
    replay_commands.register(repo)
    profile = GitRuntimeProfile(
        executable=tmp_path / "selected git", environment={"DELIVERY": "fixture"}
    )
    repo.profile = profile
    expected = str(repo.common / "objects")
    events = []

    def write_alternate(root, objects):
        assert root in repo.scratch_roots and objects == expected
        events.append(("alternate", root))
        (root / "objects/info/alternates").write_text(objects + "\n")

    def open_scratch(root, ref, *, profile=None):
        assert profile is repo.profile
        assert (root / "objects/info/alternates").read_bytes() == (
            expected + "\n"
        ).encode()
        assert events == [("alternate", root)]
        return repo.at_ref(ref)

    monkeypatch.setattr(
        BUNDLE_FILESYSTEM, "write_delivery_alternate", write_alternate, raising=False
    )
    monkeypatch.setattr(trees, "Repository", open_scratch)

    with pytest.raises(RuntimeError, match="stop scratch"):
        with trees.isolated_objects(repo) as worker:
            assert worker.profile is profile
            raise RuntimeError("stop scratch")

    (root,) = repo.scratch_roots
    assert not root.exists()


def test_transform_mapping_reproduces_order_and_keeps_refs_unchanged(
    tmp_path, monkeypatch, replay_commands
):
    repo = TransformationRepository(tmp_path / "writer")
    replay_commands.register(repo)
    monkeypatch.setattr(trees, "Repository", repo.scratch)
    base_commit = repo.seed(repo.tip_at(DEFAULT), {"base": b"base\n"}, "base")
    first_commit = repo.seed(base_commit, {"one": b"first delta\n"}, "first delta")
    head_commit = repo.seed(first_commit, {"two": b"second delta\n"}, "second delta")
    prior_commit = repo.seed(
        base_commit, {"target": b"unrelated target delta\n"}, "prior target"
    )
    repo.refs[VERIFICATION] = repo.reviewed_head = head = head_commit.revision
    repo.refs[DEFAULT] = repo.target_before = previous = prior_commit.revision
    base, first = base_commit.revision, first_commit.revision
    workspace = repo.root / "existing"
    workspace.write_bytes(b"original worktree\n")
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
    observed_refs = dict(repo.refs)
    observed_worktree = workspace.read_bytes()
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
        original_objects = set(repo.available)
        original_trees = set(repo.trees)
        plan = plan_transformation(repo, inputs)
        assert plan_transformation(repo, inputs) == plan
        assert [row.source.commit for row in plan.mapping] == [first, head]
        if method == "squash":
            assert len({row.result.commit for row in plan.mapping}) == 1
            assert plan.construction[0].author == actor.header
            assert plan.construction[0].message == b"Reviewed squash\n"
        else:
            assert len({row.result.commit for row in plan.mapping}) == 2
            assert [row.author for row in plan.construction] == [AUTHOR, AUTHOR]
            assert [row.message for row in plan.construction] == [
                b"first delta\n",
                b"second delta\n",
            ]
        assert all(row.committer == actor.header for row in plan.construction)
        assert repo._run("cat-file", "-e", plan.result.commit).returncode
        assert set(repo.available) == original_objects
        assert set(repo.trees) == original_trees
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
        assert set(repo.available) == original_objects
        assert not repo.pending_packs
        assert materialize_transformation(repo, inputs, approved) == plan.result
        expected = {row.result.commit for row in plan.mapping}
        assert (
            repo.installed_packs[-1]
            == set(repo.available) - original_objects
            == expected
        )
        assert repo.pack_requests[-1] == (
            f"{plan.result.commit}\n^{previous}\n^{head}\n".encode()
        )
        tree = repo.read_tree(plan.result.commit).tree
        assert repo.read_blobs(tree, ("one", "two", "target")) == {
            "one": b"first delta\n",
            "two": b"second delta\n",
            "target": b"unrelated target delta\n",
        }
        assert repo.refs == observed_refs
        assert workspace.read_bytes() == observed_worktree

    later = repo.seed(prior_commit, {"later": b"target moved\n"}, "target moved")
    repo.refs[DEFAULT] = later.revision
    with pytest.raises(TransformationRefused, match="target"):
        approve_transformation(repo, inputs, plan, authority, lambda _: observed)
    conflicting = repo.seed(
        later, {"one": b"conflicting target delta\n"}, "conflict"
    ).revision
    repo.refs[DEFAULT] = conflicting
    conflict_review = review.model_copy(
        update={"reviewed": review.reviewed.model_copy(update={"base": conflicting})}
    )
    conflict = inputs.model_copy(
        update={"previous_target": conflicting, "review": conflict_review}
    )
    with pytest.raises(TransformationRefused, match="conflict resolution"):
        plan_transformation(repo, conflict)
    assert repo.refs[repo.head] == conflicting
