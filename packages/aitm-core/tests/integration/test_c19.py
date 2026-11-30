"""Exercise pre-story intake through installed routes and real Git."""

from datetime import UTC, datetime
from hashlib import sha256
from json import loads
from pathlib import Path, PurePosixPath
from shutil import which
from subprocess import run

from aitm_core.drafts import CreateEntity, Intake, Tombstone
from aitm_core.models.events import EventActor
from aitm_core.models.operations import OperationOwner
from aitm_core.services import preflight_policy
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
    policy_digest = observed_policy_digest(installation)
    push = Publisher._push
    left = draft_session(installation, policy_digest).create_draft(
        CreateEntity("Concurrent tombstone")
    )
    right = draft_session(installation, policy_digest).create_draft(
        CreateEntity("Concurrent tombstone")
    )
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
