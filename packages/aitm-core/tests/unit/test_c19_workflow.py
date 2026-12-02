"""Exercise C19 discard and publication against pinned, in-memory Git objects."""

from dataclasses import replace
from datetime import datetime
from hashlib import sha256
from json import dumps
from pathlib import PurePosixPath

import pytest

from aitm_core.cli import drafts as cli
from aitm_core.drafts import Intake, Tombstone
from aitm_core.models.binding import EntityRef
from aitm_core.models.common import LocalOutcome, RefObservation
from aitm_core.models.events import EventActor
from aitm_core.models.operations import OperationOwner
from aitm_core.services import preflight_policy
from aitm_core.store import fetch
from aitm_core.store.continuity import ContinuityStatus, SharedFrontier
from aitm_core.store.fetch import Freshness, RefreshedViews
from aitm_core.store.git_backend import _record_path
from aitm_core.store.publication import Publisher
from tests.support.c07 import (
    DEFAULT,
    PLANNING,
    installation,
)
from tests.support.planning_repository import REMOTE, DiscardRepository
from tests.unit.test_c19_intake import STAMP

DISCARDED = ".aitm/drafts/discarded/"
README = ".aitm/README.md"
OWNER = OperationOwner(actor=EventActor(kind="tool", harness="test"))


def draft(slug, identity, suffix=""):
    ref = EntityRef(
        identity=identity,
        document=f".aitm/drafts/2026-11/20261127-1455-{slug}{suffix}/draft.md",
    )
    metadata = {
        "schema": "aitm.intake/v1",
        "event": "core.draft.created",
        "identity": identity,
        "title": slug,
        "slug": slug,
        "created": STAMP.isoformat(),
        "tags": [],
    }
    return ref, f"---\n{dumps(metadata)}\n---\nDraft body\n".encode()


def tombstones(repository, snapshot):
    return {
        path: Tombstone.model_validate_json(raw)
        for path, raw in repository.trees[snapshot.tree].items()
        if path.startswith(DISCARDED)
    }


def attach(ref, name):
    return str(PurePosixPath(ref.document).parent / "attachments" / name)


def draft_tree(repository, snapshot, ref):
    return (
        repository._git(
            "rev-parse", f"{snapshot.tree}:{PurePosixPath(ref.document).parent}"
        )
        .strip()
        .decode()
    )


@pytest.fixture
def discard_boundary(tmp_path, monkeypatch):
    def install(repository):
        anchor = installation(repository, repository.genesis.revision)
        return replace(
            anchor, store=anchor.store.model_copy(update={"planning_remote": REMOTE})
        )

    def refresh(request):
        repo = request.installation.repository
        shared = RefObservation(
            ref=PLANNING, remote=REMOTE, observed_commit=repo.shared.revision
        )
        return RefreshedViews(
            local=RefObservation(ref=DEFAULT, observed_commit=repo.code.revision),
            planning=RefObservation(ref=PLANNING, observed_commit=repo.tip().revision),
            shared=SharedFrontier(
                ContinuityStatus.VERIFIED,
                repo.genesis.revision,
                repo.shared.revision,
                shared,
                False,
            ),
            code_freshness=Freshness.FRESH,
        )

    class FixtureClock(datetime):
        @classmethod
        def now(cls, tz=None):
            return STAMP.astimezone(tz)

    monkeypatch.setattr(fetch, "refresh_refs", refresh)
    monkeypatch.setattr(cli, "datetime", FixtureClock)

    def make(files):
        repository = DiscardRepository(tmp_path / "writer", files)

        def session(repo=repository):
            anchor = install(repo)
            prepared = preflight_policy(anchor)
            assert (
                prepared.outcome == LocalOutcome.COMPLETED
                and prepared.policy is not None
            )
            assert prepared.policy.routing == prepared.policy.proposed_routing
            return Intake(
                anchor, repo.tip(), prepared.policy.source.digest, OWNER, STAMP
            )

        def cli_discard(repo, ref, reason):
            anchor = install(repo)
            path = tmp_path / "anchor.json"
            path.write_text(anchor.store.model_dump_json())

            def select_repository(root, target):
                assert root == tmp_path and target == PLANNING
                return repo

            def load_repository(selected, store, descriptor):
                assert selected is repo and store == anchor.store and descriptor is None
                return anchor

            monkeypatch.setattr(cli, "Repository", select_repository)
            monkeypatch.setattr(cli, "load_installation", load_repository)
            return cli.handle(
                ("draft", "discard"),
                (
                    ref.identity,
                    "--reason",
                    reason,
                    "--anchor",
                    str(path),
                    "--repository",
                    str(tmp_path),
                ),
            )

        return repository, session, cli_discard

    return make


def test_discard_is_atomic_and_retries_without_outbound_state(discard_boundary):
    ref, raw = draft("atomic-discard", "seeded-draft")
    attachment = attach(ref, "notes.md")
    notes = b"Supporting notes\n"
    repo, _, discard = discard_boundary({ref.document: raw, attachment: notes})
    before = repo.tip()
    folder = draft_tree(repo, before, ref)

    command = discard(repo, ref, "Superseded")

    assert (command.local, command.publication) == ("completed", "verified")
    after = repo.tip()
    assert repo.parent(after) == before.revision and repo.shared == after
    assert repo.read_blobs(before.tree, (attachment,)) == {attachment: notes}
    assert repo.read_blobs(after.tree, (ref.document, attachment)) == {
        ref.document: None,
        attachment: None,
    }
    [(path, saved)] = tombstones(repo, after).items()
    assert path == f"{DISCARDED}20261127-1455-atomic-discard.json"
    assert saved.entity == ref and saved.operation_id == command.operation_id
    assert saved.prior_tree == before.tree and saved.draft_tree == folder
    assert saved.attachments == {attachment: sha256(notes).hexdigest()}
    assert repo._git("cat-file", "-t", folder).strip() == b"tree"
    assert repo.read_blobs(folder, ("draft.md", "attachments/notes.md")) == {
        "draft.md": raw,
        "attachments/notes.md": notes,
    }
    cold = repo.cold_reader(repo.directory.with_name("cold-reader"))
    commit_count = len(repo.commits)
    retry = discard(cold, ref, "Superseded")

    assert (retry.local, retry.publication, retry.operation_id) == (
        "completed",
        "verified",
        command.operation_id,
    )
    assert cold.tip() == cold.shared == repo.tip() == repo.shared == after
    assert len(repo.commits) == commit_count
    assert cold.outbound == {} and cold.lease_attempts == []


def test_same_name_tombstone_collision_retains_both_discards(discard_boundary):
    left, left_raw = draft("concurrent-tombstone", "left")
    right, right_raw = draft("concurrent-tombstone", "right", "-2")
    repo, session, _ = discard_boundary(
        {left.document: left_raw, right.document: right_raw}
    )
    before = repo.tip()
    first = f"{DISCARDED}20261127-1455-concurrent-tombstone.json"
    second = f"{DISCARDED}20261127-1455-concurrent-tombstone-2.json"
    winner = Tombstone(
        entity=right,
        title="concurrent-tombstone",
        reason="Competing discard",
        discarded_by=OWNER.actor,
        discarded_at=STAMP,
        operation_id="fixture-competing-discard",
        prior_tree=before.tree,
        draft_tree=draft_tree(repo, before, right),
        attachments={},
    )
    competing = repo.competing_commit(
        {right.document: None, first: winner.model_dump_json().encode()}
    )
    repo.shared_contender = competing

    pending = session().discard_draft(left.identity, "Competing discard")

    assert (pending.command.local, pending.command.publication) == (
        "completed",
        "pending",
    )
    assert pending.command.recovery and repo.shared == competing
    assert repo.outbound[pending.command.recovery] == pending.snapshot.revision

    resolved = session().discard_draft(left.identity, "Competing discard")

    assert (resolved.command.local, resolved.command.publication) == (
        "completed",
        "verified",
    )
    assert resolved.command.operation_id != pending.command.operation_id
    assert repo.outbound[pending.command.recovery] == pending.snapshot.revision
    assert (competing.revision, pending.snapshot.revision) in repo.cas_attempts
    assert repo.parent(repo.shared) == competing.revision
    assert {
        path: saved.entity for path, saved in tombstones(repo, repo.shared).items()
    } == {
        first: right,
        second: left,
    }


def test_lost_local_cas_keeps_request_without_receipt(discard_boundary):
    ref, raw = draft("lost-cas", "draft-before-cas")
    repo, session, _ = discard_boundary({ref.document: raw})
    intake = session()
    competitor = repo.competing_commit({README: b"Concurrent change\n"})
    repo.local_contender = competitor

    failed = intake.discard_draft(ref.identity, "Replaced")

    ((discard_revision, expected),) = repo.cas_attempts
    assert expected == intake.snapshot.revision
    assert repo._git("show", "-s", "--format=%s", discard_revision).startswith(
        b"AITM operation draft-discard-"
    )
    assert failed.command.local == "conflict" and repo.tip() == competitor
    request = Publisher(intake.installation).request(failed.command.operation_id)
    assert request.intent.kind == "core.draft.discarded"
    record = _record_path(failed.command.operation_id)
    assert repo.read_blobs(competitor.tree, (record,)) == {record: None}
    assert tombstones(repo, competitor) == {}

    retried = session().discard_draft(ref.identity, "Replaced")

    assert (retried.command.local, retried.command.publication) == (
        "completed",
        "verified",
    )
    assert retried.command.operation_id != failed.command.operation_id
    assert repo.shared == retried.snapshot
    assert repo.parent(repo.shared) == competitor.revision
    assert repo.read_blobs(repo.shared.tree, (README,)) == {
        README: b"Concurrent change\n"
    }


@pytest.mark.parametrize(
    "change_attachment", [False, True], ids=["disjoint", "attachment"]
)
def test_publication_replays_only_disjoint_changes(discard_boundary, change_attachment):
    ref, raw = draft("git-race", "racing-draft")
    repo, session, _ = discard_boundary({ref.document: raw})
    before = repo.tip()
    initial_folder = draft_tree(repo, before, ref)
    path = attach(ref, "new.md") if change_attachment else README
    payload = b"Concurrent planning write"
    previous_tombstones = tombstones(repo, repo.shared)
    competing = repo.competing_commit({path: payload})
    repo.shared_contender = competing

    result = session().discard_draft(ref.identity, "Race")

    assert result.command.local == "completed"
    assert repo.lease_attempts[0] == (result.snapshot.revision, before.revision)
    assert repo.read_blobs(repo.shared.tree, (path,)) == {path: payload}
    if change_attachment:
        assert result.command.publication == "pending" and result.command.recovery
        assert repo.outbound[result.command.recovery] == result.snapshot.revision
        assert repo.shared == competing
        assert (
            b"Draft body"
            in repo.read_blobs(repo.shared.tree, (ref.document,))[ref.document]
        )
        assert tombstones(repo, repo.shared) == previous_tombstones
        assert len(repo.lease_attempts) == 1
    else:
        assert result.command.publication == "verified"
        assert repo.parent(repo.shared) == competing.revision
        assert repo.lease_attempts[1:] == [(repo.shared.revision, competing.revision)]
        saved = tombstones(repo, repo.shared)[f"{DISCARDED}20261127-1455-git-race.json"]
        assert saved.entity == ref and saved.draft_tree == initial_folder
        assert repo._git("cat-file", "-t", saved.draft_tree).strip() == b"tree"


def test_discard_refuses_invalid_planning_history(discard_boundary):
    ref, raw = draft("invalid-history", "untrusted-parent")
    repo, session, _ = discard_boundary({ref.document: raw})
    repo.current = invalid = repo.competing_commit({"outside-planning.md": b"Invalid"})
    result = session().discard_draft(ref.identity, "Reject untrusted history")

    assert result.command.local == "integrity-error"
    assert "outside planning data paths" in result.reason
    assert repo.tip() == invalid and repo.lease_attempts == []
