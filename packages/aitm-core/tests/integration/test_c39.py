"""Ordinary Git delivery proves the actual checked-out target movement and tree."""

from datetime import datetime
from hashlib import sha256

from aitm_core.delivery.observe import (
    DeliveryInputs,
    DeliveryObservation,
    observe_delivery,
)
from aitm_core.delivery.proofs import DeliveryReview
from aitm_core.delivery.record import delivery_proof_path, read_delivery_proof
from aitm_core.models.attempts import ClockChanged, SourceSnapshot
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.evidence import ReviewActivated, ReviewRecorded
from aitm_core.models.lifecycle import StateChange, WorkflowEdge
from aitm_core.models.operations import story_event_path
from aitm_core.models.source_review import (
    CodeReviewSource,
    ReviewBundleFile,
    SourceReviewer,
    SourceReviewRecord,
)
from aitm_core.relationships import EventContext, read_graph
from aitm_core.reviews.source import ReviewCapsule, capsule_path
from aitm_core.reviews.topology import IdentityMapping, Participant
from aitm_core.rules.trips import _append
from aitm_core.services import preflight_policy
from aitm_core.store.objects import Repository
from tests.integration.test_c08 import (
    PLANNING,
    WORKFLOW,
    commit_file,
    empty_planning_root,
    git,
    identify,
)
from tests.integration.test_c16 import cli
from tests.integration.test_c22 import OWNER, STAMP
from tests.integration.test_c28 import PROFILE
from tests.integration.test_c32 import bind_attempt
from tests.support.c07 import installation, settings_at


def test_ordinary_git_delivery_refuses_wrong_target_updates(tmp_path):
    git(tmp_path, "init", "-q", "-b", "trunk")
    identify(tmp_path)
    genesis = empty_planning_root(tmp_path)
    git(tmp_path, "update-ref", PLANNING, genesis)
    commit_file(tmp_path, ".aitm.toml", settings_at(genesis).encode())
    base = commit_file(tmp_path, WORKFLOW, PROFILE)
    repo = Repository(tmp_path, PLANNING)
    anchor = installation(repo, genesis)
    target = DeliveryTarget(repository=anchor.code_repository, ref="refs/heads/trunk")

    def advance(path, raw):
        previous = repo.tip()
        next_ = repo.create_commit(previous, {path: raw}, "fixture-c39-planning")
        assert repo.compare_and_swap(next_.revision, previous.revision)
        return next_.revision

    _, binding = bind_attempt(
        anchor, base, advance, delivery_target=target.model_dump()
    )
    git(tmp_path, "switch", "-q", "verification")
    head = commit_file(tmp_path, "delivery.md", b"reviewed bytes\n")
    git(tmp_path, "switch", "-q", "trunk")
    previous = commit_file(tmp_path, "target.md", b"target bytes\n")
    source = SourceSnapshot(commit=head, tree=repo.read_tree(head).tree)

    def inputs(tip, method):
        return DeliveryInputs(
            target=target,
            previous_target=tip,
            merge_base=base,
            method=method,
            review=DeliveryReview(
                story=16,
                attempt="a1",
                generation=1,
                review_id="independent",
                activation_event="review-event",
                capsule_digest="d" * 64,
                policy_digest="e" * 64,
                activation_capture="c" * 64,
                reviewed=CodeReviewSource(
                    kind="code",
                    repository=target.repository,
                    scope=target.ref,
                    base=tip,
                    head=head,
                    tree=source.tree,
                    input_manifest="c" * 64,
                ),
                proof_refs=("planning:review-event",),
            ),
        )

    request = inputs(previous, "merge")
    git(tmp_path, "merge", "-q", "--no-edit", "-s", "ours", "verification")
    assert observe_delivery(repo, request).status == "refused"
    git(tmp_path, "reset", "-q", "--hard", previous)
    git(tmp_path, "merge", "-q", "--no-edit", "verification")
    exact = git(tmp_path, "rev-parse", "HEAD")
    unchanged_worktree = git(tmp_path, "status", "--porcelain")
    result = observe_delivery(repo, request)
    assert result.status == "verified", result
    assert result.proof.result.commit == exact
    assert result.proof.result.tree == repo.read_tree(exact).tree
    assert result.proof.ordered_parents == (previous, head)
    assert result.proof.digest == sha256(result.proof.content).hexdigest()
    assert (
        observe_delivery(repo, request, remote="unregistered").status == "unavailable"
    )
    assert git(tmp_path, "rev-parse", "HEAD") == exact
    assert git(tmp_path, "status", "--porcelain") == unchanged_worktree

    reviewed = request.review.reviewed.model_copy(
        update={"input_manifest": sha256(b"qualified capture").hexdigest()}
    )
    policy = preflight_policy(anchor).policy
    assert policy is not None
    retain_effective_fixture(repo, binding, reviewed, policy)
    coordinates = (
        "deliver",
        "--story",
        "16",
        "--review",
        "review",
        "--merge-base",
        base,
        "--method",
        "merge",
        "--binding",
        binding.identity,
        "--generation",
        str(binding.generation),
        "--session",
        binding.session,
    )
    published = cli(tmp_path, *coordinates)
    assert published["local"] == "completed", published
    landed = repo.tip()
    row = (
        read_graph(repo, landed)
        .states[16]
        .domains["evidence"]
        .facts["core.delivery.verified"][-1]
    )
    path = delivery_proof_path(16, row.payload.receipt_digest)
    retained = read_delivery_proof(
        repo.read_blobs(landed.tree, (path,))[path], row.payload
    )
    assert retained is not None and retained.result == result.proof.result
    assert retained.review.reviewed == reviewed
    assert cli(tmp_path, *coordinates)["local"] == "completed"
    assert repo.tip() == landed and git(tmp_path, "rev-parse", "HEAD") == exact

    forced = git(
        tmp_path,
        "commit-tree",
        result.proof.result.tree,
        "-p",
        previous,
        "-p",
        head,
        "-m",
        "forced equivalent object",
    )
    git(tmp_path, "update-ref", target.ref, forced, exact)
    assert observe_delivery(repo, request).status == "refused"
    git(tmp_path, "reset", "-q", "--hard", base)
    git(tmp_path, "merge", "-q", "--ff-only", "verification")
    forwarded = observe_delivery(repo, inputs(base, "fast-forward"))
    assert forwarded.status == "verified", forwarded
    assert forwarded.proof.result == source

    git(tmp_path, "reset", "-q", "--hard", base)
    divergent = commit_file(tmp_path, "delivery.md", b"target-only conflicting bytes\n")
    failed = repo._run("merge", "--no-edit", "verification")
    assert failed.returncode == 1
    (tmp_path / "delivery.md").write_bytes(b"resolution outside the reviewed input\n")
    git(tmp_path, "add", "delivery.md")
    git(tmp_path, "commit", "-qm", "Unreviewed manual conflict resolution")
    resolved = git(tmp_path, "rev-parse", "HEAD")
    remote_edge = DeliveryObservation(
        target=target,
        previous=divergent,
        result=resolved,
        method="merge",
        authority="fixture-remote",
        proof_refs=("observed-actual-git-edge",),
    )
    unreviewed = observe_delivery(
        repo,
        inputs(divergent, "merge"),
        remote="fixture-remote",
        observer=lambda *_: remote_edge,
    )
    assert (
        unreviewed.status == "refused" and "conflict resolution" in unreviewed.reason
    ), unreviewed


def retain_effective_fixture(repo, binding, reviewed, policy):
    """Seed only the earlier leaf's typed proof to isolate the installed observer."""
    before = repo.tip()
    path = story_event_path(16)
    view = read_graph(repo, before)
    state = view.states[16]
    original = view.stories[16].workflow_state
    capsule = ReviewCapsule(
        record=SourceReviewRecord(
            schema="aitm.source-review/v1",
            record_id="review",
            story=16,
            attempt=binding.attempt,
            generation=binding.generation,
            source=reviewed,
            implementations=(Participant("fixture", "writer", "author"),),
            reviewer=SourceReviewer(
                participant=Participant("fixture", "reviewer", "reviewer"),
                host="fixture",
                model="reviewer",
                effort="high",
                provenance="fixture-proof",
            ),
            reviewed_at=None,
            verdict="pass",
            findings=(),
            responses=(
                ReviewBundleFile(
                    path="answer.md", digest=sha256(b"answer").hexdigest()
                ),
            ),
            adapter_version="1",
            assurance="declared-manual",
        )
        .model_dump_json(by_alias=True)
        .encode(),
        files={"answer.md": b"answer"},
        source_bytes=b"qualified capture",
        identities=IdentityMapping("fixture-proof", ()),
        execution_id="fixture-run",
        execution_proof="fixture-run-proof",
        policy_digest=policy.source.digest,
    )
    relative = capsule_path(16, "review")
    source = SourceSnapshot(commit=reviewed.head, tree=reviewed.tree)
    stayed = StateChange(
        **{
            "from": original,
            "to": original.model_copy(update={"state_id": "review", "label": "Check"}),
        },
        edge=WorkflowEdge(
            id="dev:review",
            workflow_id=original.workflow_id,
            revision=original.revision,
            source="dev",
            target="review",
            kind="normal",
        ),
        mode="enforce",
        attempt=binding.attempt,
    )
    recorded = ReviewRecorded(
        attempt=binding.attempt,
        generation=binding.generation,
        source=source,
        review_id="review",
        verdict="pass",
        reviewer_ref="fixture-review",
        proof_refs=(relative, capsule.execution_proof),
        capsule_digest=capsule.digest,
    )
    active = ReviewActivated(
        attempt=binding.attempt,
        generation=binding.generation,
        source=source,
        review_id="review",
        policy_digest=policy.source.digest,
        proof_refs=recorded.proof_refs,
        reason="fixture proof",
        activation_capture=reviewed.input_manifest,
    )
    context = EventContext("fixture-c39-review", OWNER, STAMP, policy.source.digest)
    clock = ClockChanged(
        attempt=binding.attempt,
        generation=binding.generation,
        cause_event_id=f"{context.operation}:activated:16",
        **{"from": "active", "to": "review-stopped"},
        observed_at=datetime.fromisoformat(STAMP),
        used_millis=0,
    )
    rows = [
        ("core.state.changed", stayed, "review"),
        ("core.review.recorded", recorded, "recorded"),
        ("core.review.activated", active, "activated"),
        ("core.attempt.clock.changed", clock, "clock"),
    ]
    appended = _append(context, state, view.logs[path], rows)
    assert repo.compare_and_swap(
        repo.create_commit(
            before,
            {
                path: view.logs[path] + b"\n".join(appended.records) + b"\n",
                relative: capsule.content,
            },
            context.operation,
        ).revision,
        before.revision,
    )
