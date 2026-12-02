import hashlib
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path
from threading import Barrier
from uuid import UUID

import pytest
from pinned_evidence_fixture import pinned_evidence as pinned_evidence
from publication_git_fixture import publication_git as publication_git

from aitm_usage.effort import session_publication as publication
from aitm_usage.effort.receipts import Outcome, Role, TimeBasis, UsageScope
from aitm_usage.effort.session import PublicReceipt
from aitm_usage.effort.session_publication import PublicationEntry, publish_receipts
from aitm_usage.types import Availability, TokenCounts, _encode

PROJECT = UUID("526d9fbd-6e2d-4535-8dd1-2a5daa6d60e7")
STORY = ".aitm/stories/004/457"
PLANNING = "refs/heads/planning"


def git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", "-C", str(repo), *args], text=True).strip()


@pytest.fixture
def repo_pair(publication_git):
    git = publication_git
    checkout = git.checkout("checkout")
    for story in (457, 458):
        path = checkout.root / f".aitm/stories/004/{story}"
        path.mkdir(parents=True)
        (path / "story.md").write_text(f'---\nid: {story}\ntitle: "test"\n---\n')
    git.commit(checkout, "planning fixture")
    git.push(checkout)
    return checkout, git


def receipt(identity="a" * 64, *, revision=1, story=457, marker="one", previous=None):
    payload = PublicReceipt(
        schema="aitm.session-turn/v1",
        project=PROJECT,
        story=story,
        identity=identity,
        revision=revision,
        attempt="5" * 64,
        role=Role.WORKER,
        provider="codex",
        version="0.171.0-alpha.13.2",
        surface="desktop",
        observed_at=datetime(2026, 11, 25, tzinfo=UTC),
        started_at=None,
        ended_at=None,
        time_basis=TimeBasis.UNKNOWN,
        coverage=Availability.UNKNOWN,
        outcome=Outcome.UNKNOWN,
        usage_scope=UsageScope.BOUNDED,
        tokens=TokenCounts(),
        evidence_sha256=hashlib.sha256(marker.encode()).hexdigest(),
        previous_receipt_sha256=previous,
        model=None,
        rate_inputs=None,
        reported_grok_usd_ticks=None,
        grok_cache_creation_tokens=None,
    )
    return PublicationEntry(
        story, identity, revision, _encode(payload, PublicReceipt).encode()
    )


def test_publishes_once_without_touching_worktree(repo_pair):
    work, git = repo_pair
    checkout, remote = work.root, git.remote
    (checkout / STORY / "story.md").write_text("uncommitted local edit\n")
    before = work.caller_state()
    item = receipt()
    tip = publish_receipts(checkout, str(remote), PROJECT, [item])
    assert git.tip == tip
    assert git.read(tip, item.path) == item.data
    assert publish_receipts(checkout, str(remote), PROJECT, [item]) == tip
    assert work.caller_state() == before
    assert work.branch == "work"
    assert not work.refs

    second = receipt(revision=2, previous=hashlib.sha256(item.data).hexdigest())
    tip = publish_receipts(checkout, str(remote), PROJECT, [second])
    for landed in (item, second):
        assert git.read(tip, landed.path) == landed.data

    with pytest.raises(ValueError, match="conflicting immutable"):
        publish_receipts(
            checkout,
            str(remote),
            PROJECT,
            [receipt("b" * 64), receipt(marker="conflict")],
        )
    assert git.tip == tip

    work.push_url = str(remote.parent / "other.git")
    with pytest.raises(ValueError, match="remote"):
        publish_receipts(checkout, str(remote), PROJECT, [item])
    assert git.tip == tip


def test_conflict_does_not_push_new_files_in_same_batch(planning_tree):
    first = receipt()
    planning_tree.write(first.path, first.data)
    tip = planning_tree.pin()
    tree = publication._PlanningTree(planning_tree, tip)
    with pytest.raises(ValueError, match="conflicting immutable"):
        tree.missing(
            publication._validated_batch(
                PROJECT, [receipt("b" * 64), receipt(marker="conflict")]
            )
        )


def test_refuses_mismatched_identity_project_and_remote(monkeypatch):
    from unittest.mock import Mock, call

    item = receipt()
    wrong_fields = PublicationEntry(457, "b" * 64, 1, item.data)
    repo = Path("/fixture/checkout")
    remote = "https://example.invalid/approved/planning.git"
    read = Mock(side_effect=[remote.encode() + b"\n", b"other.git\n"])
    monkeypatch.setattr(publication, "_read", read)
    with pytest.raises(ValueError, match="scope"):
        publication._validated_batch(PROJECT, [wrong_fields])
    with pytest.raises(ValueError, match="scope"):
        publication._validated_batch(UUID(int=1), [item])
    read.assert_not_called()
    with pytest.raises(ValueError, match="remote"):
        publication._require_remote(repo, remote)
    assert read.call_args_list == [
        call(repo, "remote", "get-url", "--all", "origin"),
        call(repo, "remote", "get-url", "--push", "--all", "origin"),
    ]


def test_refuses_missing_story_and_symlinked_tree(repo_pair):
    work, git = repo_pair
    checkout, remote = work.root, git.remote
    with pytest.raises(ValueError, match="story"):
        publish_receipts(checkout, str(remote), PROJECT, [receipt(story=459)])
    tip = git.commit(
        work, "conflicting entry type", symlink=(f"{STORY}/attachments", "elsewhere")
    )
    git.push(work)
    with pytest.raises(ValueError, match="tree"):
        publish_receipts(checkout, str(remote), PROJECT, [receipt()])
    assert git.tip == tip


def test_recovers_remote_acceptance_after_lost_push_ack(repo_pair, monkeypatch):
    work, git = repo_pair
    checkout, remote = work.root, git.remote
    real_run = publication._git

    def lose_ack(repo, *args, **kwargs):
        result = real_run(repo, *args, **kwargs)
        if args[0] == "push" and result.returncode == 0:
            return subprocess.CompletedProcess(result.args, 1, b"", b"lost ack")
        return result

    monkeypatch.setattr(publication, "_git", lose_ack)
    item = receipt()
    tip = publish_receipts(checkout, str(remote), PROJECT, [item])
    assert git.tip == tip
    assert git.read(tip, item.path) == item.data

    # Verify the publisher rereads the unchanged tip after every refusal.
    pushes = []

    def refuse(repo, *args, **kwargs):
        if args[0] == "push":
            pushes.append(args)
            return subprocess.CompletedProcess(args, 1, b"", b"policy refused")
        return real_run(repo, *args, **kwargs)

    monkeypatch.setattr(publication, "_git", refuse)
    with pytest.raises(publication.PublicationHold, match="unverified"):
        publish_receipts(checkout, str(remote), PROJECT, [receipt("b" * 64)])
    assert len(pushes) == 3
    assert git.tip == tip


def test_concurrent_writers_keep_both_disjoint_receipts(repo_pair, monkeypatch):
    work, git = repo_pair
    checkout, remote = work.root, git.remote
    first_push = Barrier(2, timeout=15)
    real_run = publication._git
    tries = set()

    def overlap_pushes(repo, *args, **kwargs):
        if args[0] == "push" and args[-1] not in tries and len(tries) < 2:
            tries.add(args[-1])
            first_push.wait()
        return real_run(repo, *args, **kwargs)

    monkeypatch.setattr(publication, "_git", overlap_pushes)
    items = [receipt(), receipt("b" * 64)]
    with ThreadPoolExecutor(max_workers=2) as pool:
        sends = [
            pool.submit(publish_receipts, checkout, str(remote), PROJECT, [item])
            for item in items
        ]
        for future in sends:
            future.result()
    tip = git.tip
    for item in items:
        assert git.read(tip, item.path) == item.data


@pytest.fixture
def planning_tree(pinned_evidence, monkeypatch):
    from types import SimpleNamespace

    evidence = pinned_evidence(STORY, 457)

    def read(repo, *args):
        return evidence.response(
            SimpleNamespace(repository=repo, commit=next(reversed(evidence.commits))),
            *args,
            limit=2 * 1024 * 1024,
        )

    monkeypatch.setattr(publication, "_read", read)
    return evidence


def test_observation_cannot_move_to_another_story_in_later_revision(planning_tree):
    first = receipt()
    planning_tree.write(first.path, first.data)
    tip = planning_tree.pin()
    tree = publication._PlanningTree(planning_tree, tip)
    predecessor = hashlib.sha256(first.data).hexdigest()
    moved = receipt(story=458, revision=2, previous=predecessor)
    with pytest.raises(ValueError, match="another story"):
        tree.missing(publication._validated_batch(PROJECT, [moved]))


def test_revision_requires_its_exact_public_predecessor(planning_tree):
    first = receipt()
    second = receipt(revision=2, previous=hashlib.sha256(first.data).hexdigest())
    wrong_root = receipt(marker="wrong")
    tip = planning_tree.pin()
    tree = publication._PlanningTree(planning_tree, tip)
    with pytest.raises(ValueError, match="predecessor"):
        tree.missing(publication._validated_batch(PROJECT, [second]))
    with pytest.raises(ValueError, match="predecessor"):
        tree.missing(publication._validated_batch(PROJECT, [wrong_root, second]))
    assert tree.missing(publication._validated_batch(PROJECT, [second, first])) == [
        second,
        first,
    ]


def test_policy_refusal_retains_remote_and_bounds_pushes(planning_tree, monkeypatch):
    from contextlib import nullcontext

    tip = planning_tree.pin()
    item = receipt()
    remote = "https://example.invalid/approved/planning.git"
    fetches = []
    pushes = []
    cleanup = []
    real_read = publication._read

    def read(repo, *args):
        if args[0] == "remote":
            assert args in {
                ("remote", "get-url", "--all", "origin"),
                ("remote", "get-url", "--push", "--all", "origin"),
            }
            return remote.encode() + b"\n"
        if args[0] == "rev-parse":
            assert args == ("rev-parse", "--verify", f"{fetches[-1]}^{{commit}}")
            return tip.encode() + b"\n"
        return real_read(repo, *args)

    def git_transport(repo, *args):
        assert repo is planning_tree
        match args[0]:
            case "fetch":
                source, destination = args[-1].split(":")
                assert source == PLANNING
                fetches.append(destination)
                return subprocess.CompletedProcess(args, 0, b"", b"")
            case "push":
                pushes.append(args[-1])
                return subprocess.CompletedProcess(args, 1, b"", b"policy refused")
            case "update-ref":
                assert args[1] == "-d"
                cleanup.append(args[-1])
                return subprocess.CompletedProcess(args, 0, b"", b"")
            case _:
                pytest.fail(f"Unexpected Git transport operation: {args!r}")

    def candidate(repo, index, base, missing):
        assert (repo, index, base, missing) == (
            planning_tree,
            Path("/fixture/stage/index"),
            tip,
            [item],
        )
        return "c" * 40

    monkeypatch.setattr(
        publication.tempfile,
        "TemporaryDirectory",
        lambda **_: nullcontext("/fixture/stage"),
    )
    monkeypatch.setattr(publication, "_read", read)
    monkeypatch.setattr(publication, "_git", git_transport)
    monkeypatch.setattr(publication, "_commit", candidate)
    with pytest.raises(publication.PublicationHold, match="unverified"):
        publish_receipts(planning_tree, remote, PROJECT, [item])
    assert pushes == [f"{'c' * 40}:{PLANNING}"] * 3
    assert fetches and fetches == cleanup * 4
    assert item.path not in planning_tree.commits[tip]
