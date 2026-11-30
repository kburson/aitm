"""Exercise pre-story intake through installed routes and real Git."""

from datetime import UTC, datetime
from hashlib import sha256
from json import dumps, loads
from pathlib import Path, PurePosixPath
from shutil import which
from subprocess import run

import pytest

from aitm_core.drafts import CreateEntity, Intake, Tombstone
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


def seed_drafts(topology, slug, *identities):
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
    git(topology.planning, "add", "--", *(draft.document for draft in drafts))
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
    policy_digest = observed_policy_digest(installation)
    config = describe_args(topology, tmp_path)[-4:]

    def invoke(group, action, *args, root=topology.local):
        cli = which("aitm")
        assert cli is not None
        process = run(
            [cli, "--json", group, action, *args, *config],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        assert process.stdout, process.stderr
        return loads(process.stdout)

    idea = invoke("idea", "add", "Sketch", "--tag", "intake")
    assert idea["publication"] == "verified"
    entity = idea["entity"]
    assert invoke("idea", "list")["entities"] == [entity]

    def advance(path, contents):
        git(topology.planning, "pull", "--ff-only", "-q")
        return topology.advance_planning(path, contents)

    draft = draft_session(installation, policy_digest).create_draft(
        CreateEntity("Atomic discard", "Draft body\n")
    )
    folder = PurePosixPath(draft.document).parent
    attachment = str(folder / "attachments/notes.md")
    attached = b"Supporting notes\n"
    advance(attachment, attached)
    assert observed_policy_digest(installation) == policy_digest
    intake = draft_session(installation, policy_digest)
    before = intake.snapshot
    prior_draft_tree = git(topology.local, "rev-parse", f"{before.tree}:{folder}")
    discarded = intake.discard_draft(draft.identity, "Superseded")
    assert discarded.command.publication == "verified"
    after = discarded.snapshot
    assert installation.repository.parent(after) == before.revision
    assert installation.repository.read_blobs(before.tree, (attachment,)) == {
        attachment: attached
    }
    assert installation.repository.read_blobs(
        after.tree, (draft.document, attachment)
    ) == {
        draft.document: None,
        attachment: None,
    }
    tombstone = ".aitm/drafts/discarded/20261127-1455-atomic-discard.json"
    saved = Tombstone.model_validate_json(
        installation.repository.read_blobs(after.tree, (tombstone,))[tombstone]
    )
    assert (
        saved.entity.identity == draft.identity
        and saved.entity.document == draft.document
    )
    assert saved.operation_id == discarded.command.operation_id
    assert saved.prior_tree == before.tree and saved.draft_tree == prior_draft_tree
    assert saved.attachments == {attachment: sha256(attached).hexdigest()}

    other = cloned(topology, tmp_path)
    retry = invoke(
        "draft", "discard", draft.identity, "--reason", "Superseded", root=other.local
    )
    assert (retry["local"], retry["publication"], retry["operation_id"]) == (
        "completed",
        "verified",
        discarded.command.operation_id,
    )
    remote = Path(git(topology.local, "remote", "get-url", PLANNING_REMOTE))
    recovered = other.policy.installation.repository.tip()
    assert (recovered.revision, recovered.tree) == (after.revision, after.tree)
    assert installation.repository.tip() == after
    assert git(remote, "rev-parse", PLANNING) == after.revision
    assert git(remote, "cat-file", "-t", saved.draft_tree) == "tree"


def test_draft_tombstone_collision_retains_both_discards(
    topology, tmp_path, monkeypatch
):
    """Force competing Git pushes against a short, isolated history."""
    installation = topology.policy.installation
    remote = Path(git(topology.local, "remote", "get-url", PLANNING_REMOTE))
    left, right = seed_drafts(topology, "concurrent-tombstone", "left", "right")
    policy_digest = observed_policy_digest(installation)
    push = Publisher._push
    competitor = cloned(topology, tmp_path).policy.installation

    def push_with_tombstone_collision(self, tip, expected_shared):
        monkeypatch.setattr(Publisher, "_push", push)
        winner = draft_session(competitor, policy_digest).discard_draft(
            right.identity, "Competing discard"
        )
        assert winner.command.publication == "verified"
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
        return False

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
