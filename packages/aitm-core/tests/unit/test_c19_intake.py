"""Exercise draft selection and replay with pinned repository inputs."""

from contextlib import nullcontext
from datetime import UTC, datetime
from hashlib import sha256
from json import dumps, loads

import pytest

from aitm_core import drafts
from aitm_core.drafts import CreateEntity, Intake, Tombstone, draft_replay_conflict
from aitm_core.models.binding import EntityRef
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.events import EventActor
from aitm_core.models.operations import OperationOwner, story_event_path
from aitm_core.store.backend import OperationResult, Snapshot
from aitm_core.store.git_backend import _Record, _record_path
from aitm_core.store.workspace import Workspace
from tests.support.c07 import PLANNING, installation
from tests.unit.test_c15 import graduated

STAMP = datetime(2026, 11, 27, 14, 55, tzinfo=UTC)
FIRST = ".aitm/drafts/2026-11/20261127-1455-one-idea/draft.md"
SECOND = ".aitm/drafts/2026-11/20261127-1455-one-idea-2/draft.md"
REPLACEMENT = ".aitm/drafts/2026-11/20261127-1455-one-idea-3/draft.md"
RETAINED = ".aitm/drafts/discarded/20261127-1455-one-idea.json"
DRAFT_TREE = "d" * 40


class DraftObjects:
    """Pin a Git tree, its documents, and the origins of retained receipts."""

    ref = PLANNING
    snapshot = Snapshot("fixture-store", "1" * 40, "2" * 40)

    def __init__(self):
        self.blobs = {}
        self.origins = {}
        self.operations = []

    def _oid(self, oid):
        assert oid == self.snapshot.revision

    def _git(self, *args):
        match args:
            case ("check-ref-format", "refs/heads/trunk"):
                return b""
            case ("rev-parse", "--path-format=absolute", "--git-common-dir"):
                return b"/fixture/git\n"
            case ("ls-tree", "-r", "-z", "--full-tree", tree):
                assert tree == self.snapshot.tree
                return b"".join(
                    f"100644 blob {sha256(raw).hexdigest()[:40]}\t{path}\0".encode()
                    for path, raw in self.blobs.items()
                )
            case ("rev-parse", revision):
                prefix, folder = revision.split(":", 1)
                assert prefix == self.snapshot.tree
                assert f"{folder}/draft.md" in self.blobs
                return DRAFT_TREE.encode()
            case _:
                raise AssertionError(args)

    def tip(self):
        return self.snapshot

    def read_blobs(self, tree, paths):
        assert tree == self.snapshot.tree
        return {path: self.blobs.get(path) for path in paths}

    def record_origin(self, snapshot, path):
        assert snapshot == self.snapshot
        return self.origins[path]

    def mutate(self, anchor, operation, snapshot, *, ports):
        assert anchor.repository is self and snapshot == self.snapshot
        assert ports.write_authorization(operation.owner, operation.change).allowed
        self.operations.append(operation)
        return OperationResult(
            CommandResult(
                operation_id=operation.operation_id,
                local=LocalOutcome.COMPLETED,
                publication=PublicationOutcome.NOT_APPLICABLE,
            ),
            snapshot,
        )

    def include_draft(self, path, identity, slug="one-idea"):
        header = {
            "schema": "aitm.intake/v1",
            "identity": identity,
            "title": "One idea",
            "slug": slug,
        }
        self.blobs[path] = f"---\n{dumps(header)}\n---\nDraft body\n".encode()

    def include_graduation(self, identity):
        event = loads(graduated())
        event["data"]["source_id"] = identity
        earlier = {
            **event,
            "id": "idea-before-graduation",
            "type": "core.idea.created",
            "operation_id": "idea-before-graduation",
            "data": {"path": ".aitm/ideas/2026-11/20261127-1455-one-idea.md"},
        }
        first = dumps(earlier).encode() + b"\n"
        event["sequence"] = 2
        event["prior_log_digest"] = sha256(first).hexdigest()
        self.blobs[story_event_path(event["story"])] = (
            first + dumps(event).encode() + b"\n"
        )

    def include_receipt(self):
        actor = EventActor(kind="tool", harness="test")
        origin = Snapshot(self.snapshot.store, "3" * 40, "4" * 40)
        tombstone = Tombstone(
            entity=EntityRef(identity="discarded-draft", document=FIRST),
            title="One idea",
            reason="Superseded",
            discarded_by=actor,
            discarded_at=STAMP,
            operation_id="original-discard",
            prior_tree="5" * 40,
            draft_tree=DRAFT_TREE,
            attachments={},
        )
        record = _Record(
            request_digest="d" * 64,
            base="6" * 40,
            command=CommandResult(
                operation_id="original-discard",
                local=LocalOutcome.COMPLETED,
                publication=PublicationOutcome.NOT_APPLICABLE,
            ),
            reason=None,
            guards=(),
            preflight=None,
            authorization=None,
        )
        path = _record_path(tombstone.operation_id)
        self.blobs[RETAINED] = tombstone.model_dump_json().encode()
        self.blobs[path] = record.model_dump_json().encode()
        self.origins.update({RETAINED: origin, path: origin})
        return origin


@pytest.fixture
def intake_boundary(monkeypatch):
    objects = DraftObjects()
    anchor = installation(objects, objects.snapshot.revision)
    owner = OperationOwner(actor=EventActor(kind="tool", harness="test"))
    monkeypatch.setattr(drafts, "mutate", objects.mutate)
    monkeypatch.setattr(Workspace, "lock", lambda workspace: nullcontext())
    monkeypatch.setattr(Workspace, "lookup", lambda workspace, scope: None)
    return Intake(anchor, objects.snapshot, "c" * 64, owner, STAMP), objects


def test_duplicate_and_retired_draft_paths_are_reserved(intake_boundary):
    intake, objects = intake_boundary
    objects.include_draft(FIRST, "live-draft")
    duplicate = intake.create_draft(CreateEntity("One idea"))
    assert duplicate.document == SECOND and duplicate.identity != "live-draft"

    del objects.blobs[FIRST]
    objects.include_receipt()
    objects.include_draft(SECOND, duplicate.identity)
    replacement = intake.create_draft(CreateEntity("One idea"))
    assert replacement.document == REPLACEMENT
    assert replacement.identity not in (duplicate.identity, "discarded-draft")


def test_identity_and_document_take_precedence_over_slugs(intake_boundary):
    intake, objects = intake_boundary
    objects.include_draft(FIRST, "one-idea")
    objects.include_draft(SECOND, "another-identity")
    assert intake.resolve_entity("draft", "one-idea").document == FIRST
    assert intake.resolve_entity("draft", SECOND).identity == "another-identity"
    assert objects.operations == []


def test_ambiguous_and_unresolved_slugs_cannot_discard(intake_boundary):
    intake, objects = intake_boundary
    objects.include_draft(FIRST, "first-draft")
    objects.include_draft(SECOND, "second-draft")
    ambiguous = intake.discard_draft("one-idea", "Superseded")
    assert ambiguous.command.local == LocalOutcome.CONFLICT
    assert "first-draft" in ambiguous.reason and "second-draft" in ambiguous.reason

    del objects.blobs[FIRST]
    del objects.blobs[SECOND]
    missing = intake.discard_draft("one-idea", "Superseded")
    assert missing.command.local == LocalOutcome.REFUSED
    assert "No live draft" in missing.reason
    assert objects.operations == []


def test_graduated_draft_cannot_be_discarded(intake_boundary):
    intake, objects = intake_boundary
    objects.include_draft(FIRST, "graduated-draft")
    objects.include_graduation("graduated-draft")
    result = intake.discard_draft("one-idea", "Too late")
    assert result.command.local == LocalOutcome.REFUSED
    assert "graduated" in result.reason
    assert result.snapshot == objects.snapshot and objects.operations == []


@pytest.mark.parametrize("handle", ["discarded-draft", FIRST, "original-discard"])
def test_retained_discard_precedes_graduation_and_rejects_changed_reason(
    intake_boundary, handle
):
    intake, objects = intake_boundary
    origin = objects.include_receipt()
    objects.include_graduation("discarded-draft")
    objects.include_draft(SECOND, "replacement-draft")

    replayed = intake.discard_draft(handle, "Superseded")
    assert replayed.command.local == LocalOutcome.COMPLETED
    assert replayed.command.operation_id == "original-discard"
    assert replayed.snapshot == origin

    changed = intake.discard_draft(handle, "Changed")
    assert changed.command.local == LocalOutcome.CONFLICT
    assert changed.command.operation_id == "original-discard"
    assert changed.snapshot == objects.snapshot and objects.operations == []


def test_creation_replay_accepts_only_a_vacant_unretired_folder(intake_boundary):
    intake, objects = intake_boundary
    intake.create_draft(CreateEntity("One idea"))
    (operation,) = objects.operations
    assert draft_replay_conflict(objects, objects.snapshot, operation) is None

    unrelated = ".aitm/README.md"
    objects.blobs[unrelated] = b"Unrelated planning advance"
    assert draft_replay_conflict(objects, objects.snapshot, operation) is None

    attachment = FIRST.removesuffix("/draft.md") + "/attachments/notes.md"
    objects.blobs[attachment] = b"Competing draft folder"
    assert draft_replay_conflict(objects, objects.snapshot, operation) == (
        "the draft creation folder is occupied"
    )
    del objects.blobs[attachment]
    objects.include_receipt()
    assert draft_replay_conflict(objects, objects.snapshot, operation) == (
        "the draft document path has been retired"
    )


def test_discard_replay_accepts_unrelated_advance_and_refuses_new_attachment(
    intake_boundary,
):
    intake, objects = intake_boundary
    objects.include_draft(FIRST, "live-draft")
    assert intake.discard_draft("live-draft", "Superseded").command.local == (
        LocalOutcome.COMPLETED
    )
    (operation,) = objects.operations
    objects.blobs[".aitm/README.md"] = b"Unrelated planning advance"
    assert draft_replay_conflict(objects, objects.snapshot, operation) is None

    attachment = FIRST.removesuffix("/draft.md") + "/attachments/notes.md"
    objects.blobs[attachment] = b"Competing attachment"
    assert draft_replay_conflict(objects, objects.snapshot, operation) == (
        "the draft folder manifest changed"
    )
    del objects.blobs[attachment]
    objects.include_graduation("live-draft")
    assert draft_replay_conflict(objects, objects.snapshot, operation) == (
        "the draft has graduated"
    )


def test_retry_after_lost_cas_chooses_a_new_operation_id(intake_boundary, monkeypatch):
    intake, objects = intake_boundary
    objects.include_draft(FIRST, "live-draft")

    def lose_cas(anchor, operation, snapshot, *, ports):
        attempted = objects.mutate(anchor, operation, snapshot, ports=ports)
        return OperationResult(
            attempted.command.model_copy(update={"local": LocalOutcome.CONFLICT}),
            snapshot,
        )

    with monkeypatch.context() as failed_cas:
        failed_cas.setattr(drafts, "mutate", lose_cas)
        failed = intake.discard_draft("live-draft", "Superseded")

    assert failed.command.local == LocalOutcome.CONFLICT
    assert failed.snapshot == objects.snapshot
    retried = intake.discard_draft("live-draft", "Superseded")
    assert retried.command.local == LocalOutcome.COMPLETED
    assert retried.command.operation_id != failed.command.operation_id
    assert len(objects.operations) == 2
