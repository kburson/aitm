"""Exercise review import against isolated planning, workspace, and replay ports."""

from contextlib import nullcontext
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.events import EventActor
from aitm_core.models.operations import (
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.reviews import importer
from aitm_core.reviews.anchors import SourceReference
from aitm_core.reviews.native import ValidatedBundle
from aitm_core.reviews.portable import Original, ReconstructedReview, ReviewError
from aitm_core.store.backend import OperationResult, Snapshot

STORY = 36
PATH = ".aitm/stories/000/36/design/design.md"
RECORD = "review-36-" + "f" * 24
OTHER = "review-36-" + "c" * 24
BASE = b"---\nschema: aitm.doc/v1\nstory: 36\nrole: design\n---\n# Base\n"
FINAL = BASE.replace(b"# Base", b"# Final")
MANIFEST = b"---\nschema: aitm.review-manifest/v0\n---\n"
AT = "2026-12-06T10:01:00Z"
SNAPSHOT = Snapshot("planning", "a" * 40, "b" * 40)


def replay(*, outcome="exhausted"):
    reviewer = SimpleNamespace(submitted_at=AT)
    author = SimpleNamespace(submitted_at=None)
    return ReconstructedReview(
        manifest=SimpleNamespace(
            story=STORY,
            artifact_path=PATH,
            level="xpr",
            rounds=1,
            outcome=outcome,
            verified_at=AT,
        ),
        base_bytes=BASE,
        final_bytes=FINAL,
        rounds=(SimpleNamespace(reviewer=reviewer, author=author),),
        originals=tuple(
            Original(name, raw)
            for name, raw in {
                "review-manifest.md": MANIFEST,
                "patch-000.diff": b"base patch",
                "patch-001.diff": b"final patch",
                "reviewer-response-1.md": b"reviewer response",
                "author-response-1.md": b"author response",
            }.items()
        ),
    )


def qualified(record, native=None):
    return ValidatedBundle(record, "xpr", "verified", native)


@pytest.fixture
def import_ports(monkeypatch):
    backend = Mock()
    backend.read.side_effect = lambda _snapshot, paths: {
        path: BASE if path == PATH else None for path in paths
    }
    owner = OperationOwner(
        actor=EventActor(kind="agent", session="session"),
        binding="binding",
        generation=1,
    )
    publish = Mock()
    publish.return_value = OperationResult(
        CommandResult(operation_id="import", local=LocalOutcome.COMPLETED), SNAPSHOT
    )
    context = importer.ReviewContext(
        backend=backend,
        snapshot=SNAPSHOT,
        owner=owner,
        operation_id="import",
        policy_digest="c" * 64,
        publish=publish,
        at=AT,
    )
    workspace = Mock()
    workspace.lock.side_effect = nullcontext
    workspace.repo.tip.return_value = SNAPSHOT
    workspace.installation.store.planning_remote = None
    held = SimpleNamespace(
        paths=[SimpleNamespace(path=PATH, digest=importer.digest(BASE), revision=None)],
        worktree="/work",
        purpose=BindingPurpose.PLANNING,
        identity="binding",
        generation=1,
        session="session",
    )
    workspace.require.return_value = held
    reader = Mock(return_value=BASE)
    monkeypatch.setattr(importer, "read_workspace", reader)
    request = importer.ReviewImport(
        context, workspace, STORY, PATH, "binding", 1, "session"
    )
    return request, held, reader


@pytest.mark.parametrize(
    "mode",
    [
        "round-count",
        "native-overlap",
        "empty-original",
        "native-hash",
        "capped-native",
        "capped-replay",
        "capped-accept",
    ],
)
def test_import_checks_exact_original_inventory_and_capped_replay(monkeypatch, mode):
    record = replay(outcome="round-cap")
    bundle = qualified(record)
    if mode == "round-count":
        record.manifest.rounds = 2
    elif mode == "native-overlap":
        bundle = qualified(
            record,
            SimpleNamespace(
                manifest=SourceReference("review-manifest.md", "sha256:" + "0" * 64),
                turns=(),
            ),
        )
    elif mode == "empty-original":
        record = replace(record, originals=record.originals[:-1])
    elif mode == "native-hash":
        source = Original("native/review-manifest.md", b"native")
        record = replace(record, originals=(*record.originals, source))
        bundle = qualified(
            record,
            SimpleNamespace(
                manifest=SourceReference(source.name, "sha256:" + "0" * 64), turns=()
            ),
        )
    elif mode == "capped-native":
        document = Original(
            "review-manifest.md",
            MANIFEST.replace(b"\n---\n", b"\nnative_status: accepted\n---\n"),
        )
        record = replace(record, originals=(document, *record.originals[1:]))
        bundle = None
    else:
        filesystem = Mock()
        filesystem.review_scratch.return_value = nullcontext(Path("/scratch"))
        monkeypatch.setattr(importer, "BUNDLE_FILESYSTEM", filesystem)
        monkeypatch.setattr(
            importer,
            "reconstruct_bundle",
            Mock(
                return_value=replace(record, final_bytes=BASE)
                if mode == "capped-replay"
                else record
            ),
        )
        monkeypatch.setattr(importer, "_findings", Mock())
        monkeypatch.setattr(
            importer, "_parse", Mock(return_value=SimpleNamespace(header={}))
        )
        monkeypatch.setattr(
            importer,
            "_TurnClaims",
            SimpleNamespace(model_validate=lambda header: header),
        )
        monkeypatch.setattr(importer, "_decision", Mock(return_value="accepted"))
        bundle = None
    message = {
        "round-count": "different round counts",
        "native-overlap": "overlaps a review original",
        "empty-original": "inventory differs",
        "native-hash": "bytes differ from",
        "capped-native": "provenance for a capped review",
        "capped-replay": "retained byte chain",
        "capped-accept": "contains an acceptance decision",
    }[mode]
    with pytest.raises(ReviewError, match=message):
        importer._originals(record, bundle)


@pytest.mark.parametrize("role", ["plan", "design"])
def test_revised_document_checks_authored_role_and_preserves_original_work(role):
    final = FINAL.replace(b"role: design", f"role: {role}".encode())
    if role == "plan":
        with pytest.raises(ReviewError, match="role must match"):
            importer._revised_document(STORY, PATH, BASE, BASE, final)
    else:
        assert importer._revised_document(STORY, PATH, FINAL, BASE, final) is None


@pytest.mark.parametrize(
    "mode",
    [
        "match-live",
        "wrong-live-base",
        "wrong-live-turn",
        "mismatched-selection",
        "missing-selection",
        "invalid-identity",
        "completed",
    ],
)
def test_capsule_selection_uses_only_exact_retained_base_turn_or_source(
    import_ports, monkeypatch, mode
):
    request, _, _ = import_ports
    record = replay()
    candidates = {
        RECORD: SimpleNamespace(
            path=PATH,
            level="xpr",
            completion=object() if mode == "completed" else None,
            opening=SimpleNamespace(
                raw_digest="changed"
                if mode == "wrong-live-base"
                else importer.digest(BASE)
            ),
            turns={
                (1, "reviewer"): SimpleNamespace(
                    source_digest="changed"
                    if mode == "wrong-live-turn"
                    else importer.digest(record.originals[3].raw)
                )
            },
        ),
    }
    if mode == "invalid-identity":
        candidates = {"bad-id": candidates[RECORD]}
    read = request.context.backend.read
    raws = {item.name: item.raw for item in record.originals} | {"base.md": BASE}
    read.side_effect = lambda _snapshot, paths: {
        path: raws[path.rsplit("/", 1)[1]] for path in paths
    }
    monkeypatch.setattr(importer, "_story", Mock(return_value=(b"", object())))
    monkeypatch.setattr(importer, "_reviews", Mock(return_value=candidates))
    chosen = OTHER if mode in {"mismatched-selection", "missing-selection"} else None
    request = replace(request, record_id=chosen)
    if mode == "missing-selection":
        candidates.clear()
    if mode in {"mismatched-selection", "missing-selection", "invalid-identity"}:
        with pytest.raises(
            importer.ReviewConflict,
            match="different or ambiguous|unavailable|outside the story",
        ):
            importer._capsule(request, record, raws, None)
    else:
        result, checked = importer._capsule(request, record, raws, None)
        if mode in {"match-live", "completed"}:
            assert result.record_id == RECORD
            suffix = "/review-manifest.md" if mode == "completed" else "/base.md"
            assert any(path.endswith(suffix) for path in checked)
        else:
            assert result.record_id != RECORD
            assert checked == ()


@pytest.mark.parametrize(
    "mode",
    [
        "base-changed",
        "turn-changed",
        "missing-time",
        "different-completion",
        "already-completed",
        "opened",
    ],
)
def test_capped_import_retains_only_consistent_live_capsule_evidence(
    import_ports, monkeypatch, mode
):
    request, _, _ = import_ports
    record = replay(outcome="round-cap")
    level = importer._level(request, RECORD, record)
    opened = SimpleNamespace(raw_digest=importer.digest(BASE), opened_at=AT)
    if mode == "base-changed":
        opened.raw_digest = "changed"
    existing = SimpleNamespace(
        opening=opened,
        completion=object() if mode == "different-completion" else None,
        turns={(1, "reviewer"): SimpleNamespace(source_digest="changed")}
        if mode == "turn-changed"
        else {},
    )
    if mode == "missing-time":
        record.manifest.verified_at = None
        record.rounds[0].reviewer.submitted_at = None
    monkeypatch.setattr(importer, "_story", Mock(return_value=(b"events", object())))
    monkeypatch.setattr(importer, "_existing", Mock(return_value=existing))
    persist = Mock()
    monkeypatch.setattr(importer, "_persist", persist)
    originals = {item.name: item.raw for item in record.originals}
    errors = {
        "base-changed": "base differs",
        "turn-changed": "retained live turn",
        "missing-time": "requires a retained end timestamp",
        "different-completion": "different completion",
    }
    if mode in errors:
        with pytest.raises(ReviewError, match=errors[mode]):
            importer._cap(level, record, originals, (PATH,))
    else:
        assert importer._cap(level, record, originals, (PATH,)) is persist.return_value
        assert persist.call_args.args[3][f"{level.capsule}/base.md"] == BASE
        pending = persist.call_args.args[4]
        assert pending[0][2].outcome == "round-cap"
        if mode == "already-completed":
            existing.completion = pending[0][2]
            importer._cap(level, record, originals, (PATH,))
            assert persist.call_args.args[4] == ()


@pytest.mark.parametrize(
    "mode",
    [
        "not-a-replay",
        "wrong-story",
        "bad-base",
        "uncertified",
        "wrong-level",
        "wrong-binding",
        "stale-tip",
        "unsafe-original",
        "blocked-complete",
        "publication-fenced",
        "changed-workspace",
        "projection-moved",
        "pin-mismatch",
    ],
)
def test_import_pipeline_enforces_authority_and_preserves_pending_projection(
    import_ports, monkeypatch, mode
):
    request, held, reader = import_ports
    record = replay()
    bundle = qualified(record)
    original = importer._originals(record, bundle)
    monkeypatch.setattr(importer, "_originals", Mock(return_value=original))
    monkeypatch.setattr(
        importer,
        "_capsule",
        Mock(return_value=(importer._level(request, RECORD, record), ())),
    )
    done = OperationResult(
        CommandResult(operation_id="import", local=LocalOutcome.COMPLETED), SNAPSHOT
    )
    request.context.publish.return_value = done
    read_set = (
        ReadExpectation(path=PATH, digest=importer.digest(BASE)),
        ReadExpectation(path=story_event_path(STORY), digest=None),
    )
    operation = Operation(
        operation_id="import",
        owner=request.context.owner,
        policy_digest=request.context.policy_digest,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind="review.complete",
            version=1,
            payload=b"{}",
            related_preconditions=read_set,
        ),
        change=RelatedWriteSet(read_set=read_set),
    )
    if mode == "not-a-replay":
        bundle = object()
    elif mode == "wrong-story":
        record.manifest.story = STORY + 1
    elif mode == "uncertified":
        bundle = record
    elif mode == "wrong-level":
        bundle = replace(bundle, level="spr")
    elif mode == "wrong-binding":
        held.session = "other"
    elif mode == "stale-tip":
        request.workspace.repo.tip.return_value = SNAPSHOT.__class__(
            "planning", "e" * 40, "f" * 40
        )
    elif mode == "unsafe-original":
        original["different"] = b"unsafe"
        monkeypatch.setattr(importer, "classify_planning_path", Mock(return_value=None))
    elif mode == "blocked-complete":
        request = replace(request, project_authored=False)
    elif mode == "publication-fenced":
        request.workspace.installation.store.planning_remote = "origin"
        request.context.publish.return_value = replace(
            done,
            command=done.command.model_copy(
                update={"publication": PublicationOutcome.PENDING}
            ),
        )
    elif mode == "changed-workspace":
        reader.side_effect = [BASE, FINAL]
    project = Mock()
    pin = Mock(
        return_value=SimpleNamespace(paths=[SimpleNamespace(path=PATH, digest="wrong")])
    )
    monkeypatch.setattr(importer, "_materialize", project)
    monkeypatch.setattr(importer, "_pin", pin)
    if mode == "pin-mismatch":
        request.workspace.repo.read_blobs.return_value = {PATH: FINAL}
        monkeypatch.setattr(importer, "_revised_document", Mock(return_value=FINAL))
    elif mode == "projection-moved":
        request.workspace.repo.read_blobs.return_value = {PATH: b"unrelated"}

    def complete(level, _bundle, *, additional_reads):
        assert additional_reads == (PATH,)
        if mode == "blocked-complete":
            return replace(
                done,
                command=done.command.model_copy(update={"local": LocalOutcome.REFUSED}),
            )
        if mode in {
            "publication-fenced",
            "changed-workspace",
            "projection-moved",
            "pin-mismatch",
        }:
            return level.context.publish(operation, SNAPSHOT)
        return done

    monkeypatch.setattr(importer, "complete_review", complete)
    errors = {
        "not-a-replay": "unsupported review evidence",
        "wrong-story": "authored design or plan",
        "bad-base": "expected base must be",
        "uncertified": "validated bundle or capped replay",
        "wrong-level": "does not prove",
        "wrong-binding": "current planning binding",
        "stale-tip": "planning snapshot changed",
        "unsafe-original": "outside the capsule",
        "changed-workspace": "workspace changed",
    }
    base = "bad" if mode == "bad-base" else importer.digest(BASE)
    if mode in errors:
        with pytest.raises(ReviewError, match=errors[mode]):
            importer.import_review(request, bundle, base)
        request.context.publish.assert_not_called()
    else:
        result = importer.import_review(request, bundle, base)
        if mode == "blocked-complete":
            assert result.command.local is LocalOutcome.REFUSED
        else:
            assert result.command.pending == ("review-workspace-projection",)
            published, snapshot = request.context.publish.call_args.args
            assert published.intent.kind == "review.import"
            assert snapshot == SNAPSHOT
    if mode == "pin-mismatch":
        project.assert_called_once_with(Path("/work"), PATH, FINAL, observed=BASE)
    else:
        project.assert_not_called()
