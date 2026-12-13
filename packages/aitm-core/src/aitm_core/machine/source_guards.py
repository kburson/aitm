"""Observe candidate source against the exact bound Git history."""

from __future__ import annotations

from typing import TYPE_CHECKING

from aitm_core.events import core_reducers, fold
from aitm_core.machine.guards import GuardCall, GuardDecision
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.binding import Binding
from aitm_core.models.evidence import SourceCommitEvidence
from aitm_core.models.operations import story_event_path
from aitm_core.rules.trips import current_attempt, expansion_child
from aitm_core.store.backend import Backend
from aitm_core.store.fetch import _direct_ref
from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.objects import GitCommandError, Repository, UnknownTree

if TYPE_CHECKING:
    from aitm_core.managed.composed_source import ComposedSourceObservation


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

        parent = baseline.commit
        parent_tree = baseline.tree
        commits = []
        for revision in repo.replay_revisions(parent, candidate.commit):
            parents = repo.commit_header_parents(revision)
            if not parents or parents[0] != parent:
                return GuardDecision("blocked", "candidate-source-lineage")
            tree = repo.read_tree(revision).tree
            if (
                len(parents) == 1
                and tree != parent_tree
                and _has_story_subject(repo.read_commit_message(revision), story)
            ):
                commits.append(revision)
            parent, parent_tree = revision, tree
    except (GitCommandError, UnknownTree, ValidationRejected):
        return GuardDecision("unavailable", "candidate-source-unavailable")

    if parent != candidate.commit:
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
    *,
    composed: ComposedSourceObservation | None = None,
    store: Backend | None = None,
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
    if composed is not None and store is not None:
        from aitm_core.managed.composed_source import observe_composed_source

        return observe_composed_source(
            call, repo, store, binding, active, candidate, composed
        )
    return capture_source_commits(
        repo,
        binding.branch,
        story=state.story_id,
        baseline=active.source,
        candidate=candidate,
    )
