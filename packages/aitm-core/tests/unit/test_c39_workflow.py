"""Verify ordinary delivery against pinned ref, reflog, and tree facts."""

from datetime import datetime
from hashlib import sha256
from subprocess import CompletedProcess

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
from aitm_core.setup.init import _record_installation
from tests.integration.test_c22 import OWNER, STAMP
from tests.integration.test_c28 import PROFILE
from tests.support.c07 import DEFAULT, WORKFLOW, installation, settings_at
from tests.support.c41 import _seed_binding
from tests.support.replay import VERIFICATION, ReplayRepository
from tests.support.replay import replay_commands as replay_commands


class OrdinaryDeliveryRepository(ReplayRepository):
    def __init__(self, root):
        super().__init__(root)
        self.conflicting_heads = set()

    def _run(self, *args, data=None):
        if (
            args[:2] == ("merge-tree", "--write-tree")
            and args[2:] in self.conflicting_heads
        ):
            return CompletedProcess(args, 1, b"", b"content conflict")
        return super()._run(*args, data=data)


def test_ordinary_git_delivery_refuses_wrong_target_updates(tmp_path, replay_commands):
    repo = OrdinaryDeliveryRepository(tmp_path / "writer")
    replay_commands.register(repo)
    genesis = repo.genesis.revision
    policy_commit = repo.create_commit(
        repo.tip_at(DEFAULT),
        {".aitm.toml": settings_at(genesis).encode(), WORKFLOW: PROFILE},
        "Committed delivery policy",
    )
    repo.base = policy_commit
    repo.refs[DEFAULT] = base = policy_commit.revision
    anchor = installation(repo, genesis)
    target = DeliveryTarget(repository=anchor.code_repository, ref=DEFAULT)
    policy = preflight_policy(anchor).policy
    assert policy is not None
    _record_installation(anchor, policy.revision)
    binding = _seed_binding(repo, anchor, target, policy)

    candidate = repo.create_commit(
        policy_commit, {"delivery.md": b"reviewed bytes\n"}, "Verification"
    )
    repo.refs[VERIFICATION] = head = candidate.revision
    prior = repo.create_commit(
        policy_commit, {"target.md": b"target bytes\n"}, "Previous target"
    )
    previous = prior.revision
    source = SourceSnapshot(commit=head, tree=candidate.tree)
    (repo.root / "untouched.txt").write_bytes(b"original workspace bytes\n")

    def workspace_files():
        return {
            path.relative_to(repo.root): path.read_bytes()
            for path in repo.root.rglob("*")
            if path.is_file() and repo.common not in path.parents
        }

    def move(current, predecessor, action):
        assert current in repo.available and predecessor in repo.available
        repo.refs[DEFAULT] = current
        repo.reflog[:] = [(current, action), (predecessor, "commit: Prior target")]

    def merge(parent, writes, subject):
        commit = repo.create_commit(parent, writes, subject)
        repo.merge_parents[commit.revision] = head
        return commit.revision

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
    wrong = merge(prior, {}, "Merge with wrong tree")
    move(wrong, previous, "merge verification: Merge made by the ours strategy.")
    wrong_tree = observe_delivery(repo, request)
    assert wrong_tree.status == "refused" and "clean tree" in wrong_tree.reason
    exact = merge(prior, {"delivery.md": b"reviewed bytes\n"}, "Ordinary merge")
    move(exact, previous, "merge verification: Merge made by the ort strategy.")
    original_worktree = workspace_files()
    result = observe_delivery(repo, request)
    assert result.status == "verified", result
    assert result.proof.result.commit == exact
    assert result.proof.result.tree == repo.read_tree(exact).tree
    assert result.proof.ordered_parents == (previous, head)
    assert result.proof.digest == sha256(result.proof.content).hexdigest()
    assert (
        observe_delivery(repo, request, remote="unregistered").status == "unavailable"
    )
    assert repo.refs[repo.head] == exact
    assert workspace_files() == original_worktree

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
    published = replay_commands.cli(repo.root, *coordinates)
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
    assert replay_commands.cli(repo.root, *coordinates)["local"] == "completed"
    assert repo.tip() == landed and repo.refs[repo.head] == exact

    forced = merge(
        prior, {"delivery.md": b"reviewed bytes\n"}, "Forced equivalent object"
    )
    assert repo.read_tree(forced).tree == result.proof.result.tree
    move(forced, exact, "forced equivalent object")
    forced_edge = observe_delivery(repo, request)
    assert (
        forced_edge.status == "refused"
        and "ordinary merge method" in forced_edge.reason
    )

    move(head, base, "merge verification: Fast-forward")
    forwarded = observe_delivery(repo, inputs(base, "fast-forward"))
    assert forwarded.status == "verified", forwarded
    assert forwarded.proof.result == source

    divergent = repo.create_commit(
        policy_commit,
        {"delivery.md": b"target-only conflicting bytes\n"},
        "Conflicting target",
    )
    assert (
        repo.trees[divergent.tree]["delivery.md"]
        != repo.trees[candidate.tree]["delivery.md"]
    )
    repo.conflicting_heads.add((divergent.revision, head))
    resolved = merge(
        divergent,
        {"delivery.md": b"resolution outside the reviewed input\n"},
        "Unreviewed manual conflict resolution",
    )
    move(resolved, divergent.revision, "commit (merge): Manual conflict resolution")
    remote_edge = DeliveryObservation(
        target=target,
        previous=divergent.revision,
        result=resolved,
        method="merge",
        authority="fixture-remote",
        proof_refs=("observed-actual-git-edge",),
    )
    unreviewed = observe_delivery(
        repo,
        inputs(divergent.revision, "merge"),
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
