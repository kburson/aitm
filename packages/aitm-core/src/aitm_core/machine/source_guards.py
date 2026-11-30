"""Observe ordinary candidate source against the exact bound Git history."""

from aitm_core.events import core_reducers, fold
from aitm_core.machine.guards import GuardCall, GuardDecision
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import Binding
from aitm_core.models.evidence import SourceCommitEvidence
from aitm_core.models.operations import story_event_path
from aitm_core.rules.trips import current_attempt, expansion_child
from aitm_core.store.fetch import _direct_ref
from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.objects import GitCommandError, Repository, UnknownTree


def _has_story_subject(message: bytes, story: int) -> bool:
    return story > 0 and message.partition(b"\n")[0].startswith(
        f"[#{story}] ".encode("ascii")
    )


def capture_source_commits(
    repo: Repository,
    branch: str,
    *,
    story: int,
    baseline: SourceSnapshot,
    candidate: SourceSnapshot,
) -> GuardDecision:
    """Read immutable objects through the candidate branch's first-parent chain."""
    try:
        if (
            not branch.startswith("refs/heads/")
            or _direct_ref(repo, branch) != candidate.commit
            or repo.read_tree(candidate.commit).tree != candidate.tree
        ):
            return GuardDecision("blocked", "candidate-source-stale")
        if repo.read_tree(baseline.commit).tree != baseline.tree:
            return GuardDecision("blocked", "candidate-source-baseline-stale")
        if candidate.tree == baseline.tree:
            return GuardDecision("blocked", "candidate-source-empty")

        history_bytes = repo._git(
            "log",
            "--first-parent",
            "-z",
            "--format=%H%x00%T%x00%P%x00%B",
            f"{baseline.commit}..{candidate.commit}",
            "--",
        )
    except (GitCommandError, UnknownTree, ValidationRejected):
        return GuardDecision("unavailable", "candidate-source-unavailable")

    if not history_bytes:
        return GuardDecision("blocked", "candidate-source-lineage")
    rows = history_bytes.removesuffix(b"\0").split(b"\0")
    if len(rows) % 4:
        return GuardDecision("unavailable", "candidate-source-history-invalid")
    history = list(zip(rows[::4], rows[1::4], rows[2::4], rows[3::4], strict=True))
    parent, parent_tree = baseline.commit.encode("ascii"), baseline.tree.encode("ascii")
    commits = []
    for commit, tree, parents, message in reversed(history):
        first_parent, _, other_parents = parents.partition(b" ")
        if first_parent != parent:
            return GuardDecision("blocked", "candidate-source-lineage")
        if (
            not other_parents
            and tree != parent_tree
            and _has_story_subject(message, story)
        ):
            commits.append(commit.decode("ascii"))
        parent, parent_tree = commit, tree
    if parent != candidate.commit.encode("ascii"):
        return GuardDecision("blocked", "candidate-source-lineage")
    if not commits:
        return GuardDecision("blocked", "candidate-source-tag-missing")
    return GuardDecision(
        "pass",
        "candidate-source-tagged",
        source_commits=SourceCommitEvidence(
            baseline=baseline, candidate=candidate, commits=tuple(commits)
        ),
    )


def evaluate_source_exit(
    call: GuardCall,
    repo: Repository,
    binding: Binding,
    candidate: SourceSnapshot,
) -> GuardDecision:
    raw = call.blobs.get(story_event_path(call.story.story_id))
    if not raw:
        return GuardDecision("unavailable", "candidate-attempt-unavailable")
    state = fold(raw.splitlines(keepends=True), core_reducers())
    active = current_attempt(state)
    if (
        active is None
        or active.closed
        or active.source is None
        or binding.branch is None
    ):
        return GuardDecision("unavailable", "candidate-attempt-unavailable")
    if (
        state.story_id != call.story.story_id
        or active.started.attempt != binding.attempt
        or active.generation != binding.generation
        or active.binding != binding.identity
        or expansion_child(state, active.started.attempt) is not None
    ):
        return GuardDecision("blocked", "candidate-attempt-or-expansion-stale")
    return capture_source_commits(
        repo,
        binding.branch,
        story=state.story_id,
        baseline=active.source,
        candidate=candidate,
    )
