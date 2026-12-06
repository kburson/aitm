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
from aitm_core.store.objects import Repository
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

    validate_ref_name = Repository.validate_ref_name
    common_directory = Repository.common_directory
    read_tree_entries = Repository.read_tree_entries
    subtree_oid = Repository.subtree_oid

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


def test_discard_proposes_one_tombstone_and_exact_attachment_deletions(intake_boundary):
    intake, objects = intake_boundary
    objects.include_draft(FIRST, "live-draft")
    attachment = FIRST.removesuffix("draft.md") + "attachments/note.md"
    objects.blobs[attachment] = b"retain this digest"

    result = intake.discard_draft("live-draft", "Superseded")

    (operation,) = objects.operations
    assert operation.operation_id == result.command.operation_id
    assert operation.intent.kind == "core.draft.discarded"
    tombstone = Tombstone.model_validate_json(operation.intent.payload)
    assert tombstone.entity == EntityRef(identity="live-draft", document=FIRST)
    assert tombstone.prior_tree == objects.snapshot.tree
    assert tombstone.draft_tree == DRAFT_TREE
    assert tombstone.attachments == {
        attachment: sha256(b"retain this digest").hexdigest()
    }
    assert {item.path: item.content for item in operation.change.writes} == {
        FIRST: None,
        attachment: None,
        RETAINED: operation.intent.payload,
    }


def test_idea_cli_forwards_tags_and_returns_the_unnumbered_entity(
    intake_boundary, tmp_path, monkeypatch
):
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_core.cli import drafts as intake_cli
    from aitm_core.drafts import CreatedEntity

    intake, objects = intake_boundary
    entity = EntityRef(identity="idea-1", document=".aitm/ideas/2026-11/idea.md")
    requests = []
    command = CommandResult(
        operation_id="idea-1",
        local=LocalOutcome.COMPLETED,
        publication=PublicationOutcome.VERIFIED,
    )
    anchor = tmp_path / "anchor.json"
    anchor.write_text(intake.installation.store.model_dump_json())
    prepared = SimpleNamespace(
        outcome=LocalOutcome.COMPLETED,
        views=SimpleNamespace(
            planning=SimpleNamespace(observed_commit=objects.snapshot.revision)
        ),
        policy=SimpleNamespace(source=SimpleNamespace(digest=intake.policy_digest)),
    )

    def create_idea(request):
        requests.append(request)
        return CreatedEntity(**entity.model_dump(), command=command)

    def list_entities(kind):
        assert kind == "idea"
        return (entity,)

    monkeypatch.setattr(
        intake_cli,
        "Repository",
        lambda *_args: SimpleNamespace(read_tree=lambda _: objects.snapshot),
    )
    monkeypatch.setattr(
        intake_cli, "load_installation", lambda *_args: intake.installation
    )
    monkeypatch.setattr(intake_cli, "preflight_policy", lambda _: prepared)
    monkeypatch.setattr(
        intake_cli,
        "Intake",
        lambda *_args: SimpleNamespace(
            create_idea=create_idea, list_entities=list_entities
        ),
    )
    body = tmp_path / "body.md"
    selected_read = Mock(return_value="café\nsecond\nthird\n")
    filesystem = SimpleNamespace(
        read=intake_cli.STATE_FILESYSTEM.read, read_utf8=selected_read
    )
    monkeypatch.setattr(intake_cli, "STATE_FILESYSTEM", filesystem)
    options = ("--anchor", str(anchor))
    added = intake_cli.handle(("idea", "add"), ("Sketch", "--tag", "intake", *options))
    selected_read.assert_not_called()
    with_body = intake_cli.handle(
        ("idea", "add"), ("With notes", "--body-file", str(body), *options)
    )
    listed = intake_cli.handle(("idea", "list"), options)
    selected_read.assert_called_once_with(body)
    assert requests == [
        CreateEntity("Sketch", tags=("intake",)),
        CreateEntity("With notes", "café\nsecond\nthird\n"),
    ]
    assert with_body.entity == entity
    assert (added.entity, added.publication) == (entity, PublicationOutcome.VERIFIED)
    assert listed.entities == (entity,)


@pytest.mark.parametrize(
    "request_data", [CreateEntity(" "), CreateEntity("Draft", tags=(" ",))]
)
def test_draft_create_refuses_blank_title_or_tag_before_writing(
    intake_boundary, request_data
):
    intake, objects = intake_boundary
    with pytest.raises(ValueError, match="title and nonempty tags"):
        intake.create_draft(request_data)
    assert not objects.operations


def test_draft_creation_exposes_the_exact_failed_mutation(intake_boundary, monkeypatch):
    from unittest.mock import Mock

    intake, objects = intake_boundary
    denied = CommandResult(operation_id="blocked", local=LocalOutcome.REFUSED)
    apply = Mock(return_value=OperationResult(denied, objects.snapshot))
    monkeypatch.setattr(drafts, "mutate", apply)
    with pytest.raises(drafts.CreationFailed) as caught:
        intake.create_draft(CreateEntity("One idea"))
    assert caught.value.command == denied


def test_live_draft_listing_ignores_foreign_documents_and_rejects_incomplete_intake(
    intake_boundary,
):
    intake, objects = intake_boundary
    objects.blobs[FIRST] = b"not an authored document"
    objects.blobs[SECOND] = b'---\n{"schema":"foreign/v1"}\n---\nForeign\n'
    objects.include_draft(REPLACEMENT, "available")
    assert [item.identity for item in intake.list_entities("draft")] == ["available"]
    assert intake.resolve_entity("draft", "available").document == REPLACEMENT
    with pytest.raises(drafts.BindingConflict, match="No live draft"):
        intake.resolve_entity("draft", "missing")
    objects.include_draft(FIRST, "another")
    with pytest.raises(drafts.BindingConflict, match="Ambiguous draft"):
        intake.resolve_entity("draft", "one-idea")
    objects.blobs[SECOND] = (
        b'---\n{"schema":"aitm.intake/v1","title":"Incomplete"}\n---\nDraft\n'
    )
    with pytest.raises(ValueError, match="Incomplete intake metadata"):
        intake.list_entities("draft")


def test_discard_rejects_an_empty_reason_without_mutating(intake_boundary):
    intake, objects = intake_boundary
    with pytest.raises(ValueError, match="nonempty reason"):
        intake.discard_draft("missing", " ")
    assert not objects.operations


@pytest.mark.parametrize("problem", ["different-commit", "wrong-operation"])
def test_discard_retry_refuses_inconsistent_retained_receipt(intake_boundary, problem):
    intake, objects = intake_boundary
    objects.include_receipt()
    record_path = _record_path("original-discard")
    if problem == "different-commit":
        objects.origins[record_path] = objects.snapshot
    else:
        record = loads(objects.blobs[record_path])
        record["command"]["operation_id"] = "unexpected"
        objects.blobs[record_path] = dumps(record).encode()
    with pytest.raises(ValueError, match="operation receipt"):
        intake.discard_draft("discarded-draft", "Superseded")
    assert not objects.operations
