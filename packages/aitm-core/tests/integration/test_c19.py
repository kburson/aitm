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
from aitm_core.store.objects import Repository
from aitm_core.store.publication import Publisher
from tests.integration.test_c08 import PLANNING, PLANNING_REMOTE, git
from tests.integration.test_c08 import topology as topology
from tests.integration.test_c09 import cloned, describe_args


def test_draft_identity(topology, tmp_path, monkeypatch):
    installation = topology.policy.installation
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

    def session(anchor=installation):
        preflight = preflight_policy(anchor)
        assert preflight.policy is not None
        snapshot = anchor.repository.tip()
        return Intake(
            anchor,
            snapshot,
            preflight.policy.source.digest,
            OperationOwner(actor=EventActor(kind="tool", harness="test")),
            datetime(2026, 11, 27, 14, 55, tzinfo=UTC),
        )

    recoverable = session().create_draft(CreateEntity("Retry after losing CAS"))
    compare_and_swap = Repository.compare_and_swap

    def lose_discard_cas(repo, new, expected):
        assert "AITM operation draft-discard-" in git(
            repo.root, "show", "-s", "--format=%s", new
        )
        monkeypatch.setattr(Repository, "compare_and_swap", compare_and_swap)
        contender = repo.create_commit(
            repo.read_tree(expected),
            {".aitm/README.md": b"Concurrent change\n"},
            "contender",
        )
        assert compare_and_swap(repo, contender.revision, expected)
        return False

    monkeypatch.setattr(Repository, "compare_and_swap", lose_discard_cas)
    failed = session().discard_draft(recoverable.identity, "Replaced")
    assert failed.command.local == "conflict"
    contender = installation.repository.tip()
    assert (
        installation.repository.read_blobs(contender.tree, (".aitm/README.md",))[
            ".aitm/README.md"
        ]
        == b"Concurrent change\n"
    )
    restarted = session().discard_draft(recoverable.identity, "Replaced")
    assert restarted.command.local == "completed"
    assert restarted.command.publication == "verified"
    assert restarted.command.operation_id != failed.command.operation_id

    idea = invoke("idea", "add", "Sketch", "--tag", "intake")
    assert idea["publication"] == "verified"
    entity = idea["entity"]
    assert invoke("idea", "list")["entities"] == [entity]

    def advance(path, contents):
        git(topology.planning, "pull", "--ff-only", "-q")
        return topology.advance_planning(path, contents)

    draft = session().create_draft(CreateEntity("Atomic discard", "Draft body\n"))
    folder = PurePosixPath(draft.document).parent
    attachment = str(folder / "attachments/notes.md")
    attached = b"Supporting notes\n"
    advance(attachment, attached)
    before = session().snapshot
    prior_draft_tree = git(topology.local, "rev-parse", f"{before.tree}:{folder}")
    discarded = session().discard_draft(draft.identity, "Superseded")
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

    push = Publisher._push

    def push_with_unrelated_commit(content):
        def compete(publisher, tip, expected_shared):
            monkeypatch.setattr(Publisher, "_push", push)
            advance(".aitm/README.md", content)
            push(publisher, tip, expected_shared)

        monkeypatch.setattr(Publisher, "_push", compete)

    unrelated = session().create_draft(CreateEntity("Unrelated race"))
    assert unrelated.command.publication == "verified"
    draft_folder = PurePosixPath(unrelated.document).parent
    draft_tree = git(remote, "rev-parse", f"{PLANNING}:{draft_folder}")
    push_with_unrelated_commit(b"An independent planning commit\n")
    replayed = session().discard_draft(unrelated.identity, "Unrelated change")
    assert replayed.command.publication == "verified"
    replayed_tombstone = ".aitm/drafts/discarded/20261127-1455-unrelated-race.json"
    assert (
        loads(git(remote, "show", f"{PLANNING}:{replayed_tombstone}"))["draft_tree"]
        == draft_tree
    )
    assert git(remote, "cat-file", "-t", draft_tree) == "tree"
    assert (
        git(remote, "show", f"{PLANNING}:.aitm/README.md")
        == "An independent planning commit"
    )

    left = session().create_draft(CreateEntity("Concurrent tombstone"))
    right = session().create_draft(CreateEntity("Concurrent tombstone"))
    twins = tmp_path / "collision"
    twins.mkdir()
    competitor = cloned(topology, twins).policy.installation

    def push_with_tombstone_collision(self, tip, expected_shared):
        monkeypatch.setattr(Publisher, "_push", push)
        winner = session(competitor).discard_draft(right.identity, "Competing discard")
        assert winner.command.publication == "verified"
        push(self, tip, expected_shared)

    monkeypatch.setattr(Publisher, "_push", push_with_tombstone_collision)
    pending = session().discard_draft(left.identity, "Competing discard")
    assert pending.command.publication == "pending" and pending.command.recovery
    resolved = session().discard_draft(left.identity, "Competing discard")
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

    raced = session().create_draft(CreateEntity("Attachment race"))
    raced_attachment = str(
        PurePosixPath(raced.document).parent / "attachments/raced.txt"
    )
    tombstones_before = git(remote, "ls-tree", "-r", PLANNING, ".aitm/drafts/discarded")

    def competing_push(self, tip, expected_shared):
        monkeypatch.setattr(Publisher, "_push", push)
        advance(raced_attachment, b"concurrent attachment")
        push(self, tip, expected_shared)

    monkeypatch.setattr(Publisher, "_push", competing_push)
    result = session().discard_draft(raced.identity, "Race")
    assert result.command.local == "completed"
    assert result.command.publication == "pending"
    assert result.command.recovery
    remote_tip = git(remote, "rev-parse", PLANNING)
    assert (
        git(remote, "show", f"{remote_tip}:{raced_attachment}")
        == "concurrent attachment"
    )
    assert git(remote, "show", f"{remote_tip}:{raced.document}")
    assert (
        git(remote, "ls-tree", "-r", remote_tip, ".aitm/drafts/discarded")
        == tombstones_before
    )
