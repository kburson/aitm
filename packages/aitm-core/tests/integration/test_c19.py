"""Exercise pre-story intake through installed routes and real Git."""

from datetime import UTC, datetime
from hashlib import sha256
from json import dumps, loads
from pathlib import Path, PurePosixPath
from shutil import which
from subprocess import run

import pytest

from aitm_core.drafts import Intake, Tombstone
from aitm_core.models.binding import EntityRef
from aitm_core.models.events import EventActor
from aitm_core.models.operations import OperationOwner
from aitm_core.services import preflight_policy
from aitm_core.store.git_backend import _record_path
from aitm_core.store.objects import Repository
from aitm_core.store.publication import Publisher
from tests.integration.test_c08 import PLANNING, PLANNING_REMOTE, git
from tests.integration.test_c08 import topology as topology
from tests.integration.test_c09 import cloned, describe_args


def observed_policy_digest(anchor):
    preflight = preflight_policy(anchor)
    assert preflight.policy is not None
    return preflight.policy.source.digest


def draft_session(anchor, policy_digest):
    return Intake(
        anchor,
        anchor.repository.tip(),
        policy_digest,
        OperationOwner(actor=EventActor(kind="tool", harness="test")),
        datetime(2026, 11, 27, 14, 55, tzinfo=UTC),
    )


def seed_drafts(topology, slug, *identities, attachment=None):
    """Start the Git boundary with published drafts and one short history."""
    drafts = []
    for index, identity in enumerate(identities):
        stem = f"20261127-1455-{slug}" + (f"-{index + 1}" if index else "")
        document = f".aitm/drafts/2026-11/{stem}/draft.md"
        path = topology.planning / document
        path.parent.mkdir(parents=True, exist_ok=True)
        header = {
            "schema": "aitm.intake/v1",
            "event": "core.draft.created",
            "identity": identity,
            "title": slug,
            "slug": slug,
            "created": "2026-11-27T14:55:00+00:00",
            "tags": [],
        }
        path.write_text(f"---\n{dumps(header)}\n---\nDraft body\n", encoding="utf-8")
        drafts.append(EntityRef(identity=identity, document=document))
    paths = [draft.document for draft in drafts]
    if attachment is not None:
        name, raw = attachment
        path = topology.planning / PurePosixPath(drafts[0].document).parent / name
        path.parent.mkdir(parents=True)
        path.write_bytes(raw)
        paths.append(str(path.relative_to(topology.planning)))
    git(topology.planning, "add", "--", *paths)
    git(
        topology.planning,
        "commit",
        "-qm",
        "Seed drafts before the operation under test",
    )
    git(topology.planning, "push", "-q", "origin", f"HEAD:{PLANNING}")
    return drafts


def test_draft_identity(topology, tmp_path):
    """Publish through real Git, then verify the retained discard from a new clone."""
    installation = topology.policy.installation
    repo = installation.repository
    attached = b"Supporting notes\n"
    (draft,) = seed_drafts(
        topology,
        "atomic-discard",
        "seeded-draft",
        attachment=("attachments/notes.md", attached),
    )
    folder = PurePosixPath(draft.document).parent
    attachment = str(folder / "attachments/notes.md")
    before = git(topology.planning, "rev-parse", PLANNING)
    prior_tree = git(topology.planning, "rev-parse", f"{before}^{{tree}}")
    prior_draft_tree = git(topology.planning, "rev-parse", f"{before}:{folder}")
    config = describe_args(topology, tmp_path)[-4:]

    def discard(root):
        cli = which("aitm")
        assert cli is not None
        process = run(
            [
                cli,
                "--json",
                "draft",
                "discard",
                draft.identity,
                "--reason",
                "Superseded",
                *config,
            ],
            cwd=root,
            capture_output=True,
            text=True,
            check=True,
        )
        return loads(process.stdout)

    discarded = discard(topology.local)
    assert (discarded["local"], discarded["publication"]) == ("completed", "verified")
    after = repo.tip()
    assert repo.parent(after) == before
    assert repo.read_blobs(prior_tree, (attachment,)) == {attachment: attached}
    assert repo.read_blobs(after.tree, (draft.document, attachment)) == {
        draft.document: None,
        attachment: None,
    }
    (tombstone,) = git(
        topology.local,
        "ls-tree",
        "-r",
        "--name-only",
        after.tree,
        ".aitm/drafts/discarded",
    ).splitlines()
    assert tombstone.endswith("-atomic-discard.json")
    (saved_raw,) = repo.read_blobs(after.tree, (tombstone,)).values()
    saved = Tombstone.model_validate_json(saved_raw)
    assert saved.entity == draft
    assert saved.operation_id == discarded["operation_id"]
    assert saved.prior_tree == prior_tree and saved.draft_tree == prior_draft_tree
    assert saved.attachments == {attachment: sha256(attached).hexdigest()}

    other = cloned(topology, tmp_path)
    retry = discard(other.local)
    assert (retry["local"], retry["publication"], retry["operation_id"]) == (
        "completed",
        "verified",
        discarded["operation_id"],
    )
    remote = Path(git(topology.local, "remote", "get-url", PLANNING_REMOTE))
    recovered = other.policy.installation.repository.tip()
    assert (recovered.revision, recovered.tree) == (after.revision, after.tree)
    assert repo.tip() == after
    assert git(remote, "rev-parse", PLANNING) == after.revision
    assert git(remote, "cat-file", "-t", saved.draft_tree) == "tree"


def test_draft_tombstone_collision_retains_both_discards(topology, monkeypatch):
    """Force competing Git pushes against a short, isolated history."""
    installation = topology.policy.installation
    remote = Path(git(topology.local, "remote", "get-url", PLANNING_REMOTE))
    left, right = seed_drafts(topology, "concurrent-tombstone", "left", "right")
    policy_digest = observed_policy_digest(installation)
    push = Publisher._push
    competitor = Repository(topology.planning, PLANNING)
    before = competitor.tip()
    path = ".aitm/drafts/discarded/20261127-1455-concurrent-tombstone.json"
    folder = PurePosixPath(right.document).parent
    winner = Tombstone(
        entity=right,
        title="concurrent-tombstone",
        reason="Competing discard",
        discarded_by=EventActor(kind="tool", harness="test"),
        discarded_at=datetime(2026, 11, 27, 14, 55, tzinfo=UTC),
        operation_id="fixture-competing-discard",
        prior_tree=before.tree,
        draft_tree=git(topology.planning, "rev-parse", f"{before.tree}:{folder}"),
        attachments={},
    )
    winning_commit = competitor.create_commit(
        before,
        {right.document: None, path: winner.model_dump_json().encode()},
        "fixture-competing-discard",
    )

    def push_with_tombstone_collision(self, tip, expected_shared):
        monkeypatch.setattr(Publisher, "_push", push)
        assert expected_shared == before.revision
        git(
            topology.planning,
            "push",
            "-q",
            "origin",
            f"{winning_commit.revision}:{PLANNING}",
        )
        push(self, tip, expected_shared)

    monkeypatch.setattr(Publisher, "_push", push_with_tombstone_collision)
    pending = draft_session(installation, policy_digest).discard_draft(
        left.identity, "Competing discard"
    )
    assert pending.command.publication == "pending" and pending.command.recovery
    resolved = draft_session(installation, policy_digest).discard_draft(
        left.identity, "Competing discard"
    )
    assert resolved.command.publication == "verified"
    assert resolved.command.operation_id != pending.command.operation_id
    assert (
        git(topology.local, "rev-parse", pending.command.recovery)
        == pending.snapshot.revision
    )
    for suffix, ref in (("", right), ("-2", left)):
        path = f".aitm/drafts/discarded/20261127-1455-concurrent-tombstone{suffix}.json"
        assert (
            loads(git(remote, "show", f"{PLANNING}:{path}"))["entity"]["identity"]
            == ref.identity
        )


def test_lost_discard_cas_retains_request_and_publishes_retry(topology, monkeypatch):
    (draft,) = seed_drafts(topology, "lost-cas", "draft-before-cas")
    anchor = topology.policy.installation
    policy_digest = observed_policy_digest(anchor)
    compare_and_swap = Repository.compare_and_swap
    contender = None

    def lose_discard_cas(repo, target, expected):
        nonlocal contender
        assert git(repo.root, "show", "-s", "--format=%s", target).startswith(
            "AITM operation draft-discard-"
        )
        contender = repo.create_commit(
            repo.read_tree(expected),
            {".aitm/README.md": b"Concurrent change\n"},
            "contender",
        )
        assert compare_and_swap(repo, contender.revision, expected)
        return compare_and_swap(repo, target, expected)

    with monkeypatch.context() as race:
        race.setattr(Repository, "compare_and_swap", lose_discard_cas)
        failed = draft_session(anchor, policy_digest).discard_draft(
            draft.identity, "Replaced"
        )

    assert failed.command.local == "conflict"
    repo = anchor.repository
    assert contender is not None and repo.tip() == contender
    request = Publisher(anchor).request(failed.command.operation_id)
    assert request.intent.kind == "core.draft.discarded"
    receipt = _record_path(failed.command.operation_id)
    assert repo.read_blobs(contender.tree, (receipt,)) == {receipt: None}
    retried = draft_session(anchor, policy_digest).discard_draft(
        draft.identity, "Replaced"
    )
    assert retried.command.local == "completed"
    assert retried.command.publication == "verified"
    assert retried.command.operation_id != failed.command.operation_id
    remote = Path(git(topology.local, "remote", "get-url", PLANNING_REMOTE))
    assert git(remote, "rev-parse", PLANNING) == retried.snapshot.revision
    assert git(remote, "show", f"{PLANNING}:.aitm/README.md") == "Concurrent change"


@pytest.mark.parametrize(
    "competing_attachment", [False, True], ids=["disjoint", "attachment"]
)
def test_discard_publication_after_competing_push(
    topology, monkeypatch, competing_attachment
):
    (draft,) = seed_drafts(topology, "git-race", "racing-draft")
    anchor = topology.policy.installation
    policy_digest = observed_policy_digest(anchor)
    intake = draft_session(anchor, policy_digest)
    folder = PurePosixPath(draft.document).parent
    draft_tree = git(topology.local, "rev-parse", f"{intake.snapshot.tree}:{folder}")
    attachment = str(folder / "attachments/new.md")
    path = attachment if competing_attachment else ".aitm/README.md"
    payload = b"Concurrent planning write"
    remote = Path(git(topology.local, "remote", "get-url", PLANNING_REMOTE))
    tombstones = git(remote, "ls-tree", "-r", PLANNING, ".aitm/drafts/discarded")
    push = Publisher._push
    competing_commit = None

    def compete(publisher, tip, expected_shared):
        nonlocal competing_commit
        monkeypatch.setattr(Publisher, "_push", push)
        competing_commit = topology.advance_planning(path, payload)
        push(publisher, tip, expected_shared)

    monkeypatch.setattr(Publisher, "_push", compete)
    result = intake.discard_draft(draft.identity, "Race")
    assert competing_commit is not None
    remote_tip = git(remote, "rev-parse", PLANNING)
    assert result.command.local == "completed"
    assert git(remote, "show", f"{remote_tip}:{path}") == payload.decode()
    if competing_attachment:
        assert result.command.publication == "pending" and result.command.recovery
        assert (
            git(topology.local, "rev-parse", result.command.recovery)
            == result.snapshot.revision
        )
        assert remote_tip == competing_commit
        assert "Draft body" in git(remote, "show", f"{remote_tip}:{draft.document}")
        assert (
            git(remote, "ls-tree", "-r", PLANNING, ".aitm/drafts/discarded")
            == tombstones
        )
    else:
        assert result.command.publication == "verified"
        assert git(remote, "rev-parse", f"{remote_tip}^") == competing_commit
        tombstone = ".aitm/drafts/discarded/20261127-1455-git-race.json"
        saved = Tombstone.model_validate_json(
            git(remote, "show", f"{remote_tip}:{tombstone}")
        )
        assert saved.entity == draft
        assert saved.draft_tree == draft_tree
        assert git(remote, "cat-file", "-t", draft_tree) == "tree"
