"""Installed archive delivery command behavior."""

from contextlib import nullcontext
from errno import ELOOP
from hashlib import sha256
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.cli import deliver
from aitm_core.delivery import record
from aitm_core.delivery.proofs import VerifiedDeliveryProof
from aitm_core.models.attempts import BindingPurpose, SourceSnapshot
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.events import EventActor
from aitm_core.models.evidence import ReviewActivated
from aitm_core.models.operations import EventAppend, OperationOwner, ReadExpectation
from aitm_core.models.source_review import DeliverableReviewSource
from aitm_core.reviews.activation import (
    MissingReviewCapsule,
    ReviewCustodyMismatch,
    ReviewUnavailable,
)
from aitm_core.reviews.deliverable import DeliverableReviewDrift
from aitm_core.services import ServicePorts
from aitm_core.store.backend import OperationResult, Snapshot
from aitm_core.store.objects import GitCommandError
from aitm_core.store.workspace import BindingConflict
from aitm_core.store.workspace_filesystem import NotRegularFile
from tests.support.c09 import c09_writers as c09_writers

ARGS = (
    "--story",
    "16",
    "--binding",
    "binding",
    "--generation",
    "2",
    "--session",
    "author",
)


@pytest.mark.parametrize(
    "extra",
    [
        (),
        ("--merge-base", "head"),
        ("--managed-intent", "intent.json"),
        ("--reconcile-intent", "intent.json"),
    ],
)
def test_archive_flags_and_kind_are_scoped(monkeypatch, extra):
    install = Mock()
    monkeypatch.setattr(deliver, "_active_installation", install)
    review = ("--review", "exact-review") if extra else ()
    result = deliver.handle(
        ("deliver",), (*ARGS, "--method", "archive", *review, *extra)
    )
    assert result.local == LocalOutcome.REFUSED
    assert "Archive observation requires" in result.evidence[0]
    install.assert_not_called()


REF = "refs/heads/archive"
PLANNING = "refs/heads/planning"
TARGET = DeliveryTarget(repository="anchored", ref=REF)
CONTENT = b"exact independent research bytes\n"
DIGEST = sha256(CONTENT).hexdigest()
PIN = SourceSnapshot(commit="a" * 40, tree="b" * 40)
OTHER = SourceSnapshot(commit="c" * 40, tree=PIN.tree)
SOURCE = DeliverableReviewSource(
    kind="deliverable",
    scope=REF,
    path=".aitm/stories/000/16/attachments/artifact.txt",
    digest=DIGEST,
    baseline=f"{PIN.commit}:{PIN.tree}",
)
POLICY = "0" * 64
SNAPSHOT = Snapshot("store", PIN.commit, PIN.tree)


def ref_row(commit=PIN.commit, symbolic=""):
    return f"{REF}\0{commit}\0{symbolic}\n".encode()


@pytest.fixture
def archive_repo():
    repo = Mock(ref=PLANNING)
    repo.enumerated_refs = Mock(return_value=ref_row())
    repo.symbolic_ref = Mock(return_value=1)

    def run(operation, *_args):
        if operation == "for-each-ref":
            return SimpleNamespace(
                returncode=0, stdout=repo.enumerated_refs(), stderr=b""
            )
        assert operation == "symbolic-ref"
        return SimpleNamespace(returncode=repo.symbolic_ref(), stderr=b"")

    repo._run.side_effect = run
    repo._oid.side_effect = lambda oid: oid if len(oid) == 40 else invalid_oid()
    repo.is_commit.return_value = True
    repo.read_commit_object.return_value = f"tree {PIN.tree}\n\nArchive".encode()
    repo.has_regular_blob.return_value = True
    repo.read_blobs.side_effect = lambda _tree, paths: dict.fromkeys(paths, CONTENT)
    return repo


def invalid_oid():
    raise ValueError("not a full object ID")


def installation(repo, remote=None):
    return SimpleNamespace(
        repository=repo, code_repository="anchored", code_remote=remote
    )


def test_archive_observes_exact_declared_regular_blob(archive_repo):
    observation = record._archive_observation(
        installation(archive_repo), TARGET, SOURCE, CONTENT
    )
    assert observation.authority == "local-git-v1"
    assert observation.content == CONTENT
    assert observation.proof_refs == (
        "archive-authority:local-git-v1",
        f"archive-commit:{PIN.commit}",
        f"archive-tree:{PIN.tree}",
        f"archive-blob-sha256:{DIGEST}",
    )
    assert archive_repo.enumerated_refs.call_count == 2
    archive_repo.has_regular_blob.assert_called_once_with(PIN.tree, SOURCE.path)


@pytest.mark.parametrize(
    ("case", "expected"),
    [
        ("other-repo", LocalOutcome.REFUSED),
        ("different-scope", LocalOutcome.REFUSED),
        ("planning", LocalOutcome.REFUSED),
        ("namespace", LocalOutcome.REFUSED),
        ("invalid", LocalOutcome.REFUSED),
        ("remote", LocalOutcome.UNAVAILABLE),
        ("missing", LocalOutcome.UNAVAILABLE),
        ("dangling-symref", LocalOutcome.REFUSED),
        ("symbolic", LocalOutcome.REFUSED),
        ("ambiguous", LocalOutcome.UNAVAILABLE),
        ("noncommit", LocalOutcome.REFUSED),
        ("missing-object", LocalOutcome.UNAVAILABLE),
        ("symlink-mode", LocalOutcome.REFUSED),
        ("unreadable", LocalOutcome.UNAVAILABLE),
        ("wrong-byte", LocalOutcome.REFUSED),
        ("moved", LocalOutcome.REFUSED),
        ("removed", LocalOutcome.REFUSED),
        ("same-oid-symref", LocalOutcome.REFUSED),
    ],
)
def test_archive_requires_positive_anchored_local_authority(
    archive_repo, case, expected
):
    target, source = TARGET, SOURCE
    remote = None
    match case:
        case "other-repo":
            target = TARGET.model_copy(update={"repository": "other"})
        case "different-scope":
            source = SOURCE.model_copy(update={"scope": "refs/heads/other"})
        case "planning":
            archive_repo.ref = REF
        case "namespace":
            target = TARGET.model_copy(update={"ref": "refs/remotes/origin/archive"})
            source = SOURCE.model_copy(update={"scope": target.ref})
        case "invalid":
            archive_repo.validate_ref_name.side_effect = GitCommandError(
                "check-ref-format", b""
            )
        case "remote":
            remote = "hosted"
        case "missing":
            archive_repo.enumerated_refs.return_value = b""
        case "dangling-symref":
            archive_repo.enumerated_refs.return_value = b""
            archive_repo.symbolic_ref.return_value = 0
        case "symbolic":
            archive_repo.enumerated_refs.return_value = ref_row(
                symbolic="refs/heads/other"
            )
        case "ambiguous":
            archive_repo.enumerated_refs.return_value = ref_row() * 2
        case "noncommit":
            archive_repo.is_commit.return_value = False
        case "missing-object":
            archive_repo.is_commit.side_effect = GitCommandError("cat-file", b"missing")
        case "symlink-mode":
            archive_repo.has_regular_blob.return_value = False
        case "unreadable":
            archive_repo.read_blobs.side_effect = lambda _, paths: dict.fromkeys(paths)
        case "wrong-byte":
            archive_repo.read_blobs.side_effect = lambda _, paths: dict.fromkeys(
                paths, CONTENT + b"x"
            )
        case "moved":
            archive_repo.enumerated_refs.side_effect = (
                ref_row(),
                ref_row(OTHER.commit),
            )
        case "removed":
            archive_repo.enumerated_refs.side_effect = (ref_row(), b"")
        case "same-oid-symref":
            archive_repo.enumerated_refs.side_effect = (
                ref_row(),
                ref_row(symbolic="refs/heads/other"),
            )
    with pytest.raises(record.ArchiveFailure) as raised:
        record._archive_observation(
            installation(archive_repo, remote), target, source, CONTENT
        )
    assert raised.value.outcome == expected


@pytest.fixture
def view(archive_repo, monkeypatch):
    qualified = SimpleNamespace(
        source=SOURCE,
        attempt="attempt",
        generation=2,
        policy_digest=POLICY,
        validation_event_id="validation",
    )
    witness = SimpleNamespace(
        qualification=qualified,
        review_id="review",
        activation_event="activation",
        capsule_digest="d" * 64,
        proof_refs=("validation-ref",),
        reads=(ReadExpectation(path=SOURCE.path, digest=DIGEST),),
    )
    install = installation(archive_repo)
    binding = SimpleNamespace(purpose=BindingPurpose.DELIVERABLE)
    authority = Mock()
    authority.ports = ServicePorts()
    authority.workspace = SimpleNamespace(installation=install, lock=nullcontext)
    authority.require.return_value = binding
    authority.owner = OperationOwner(
        actor=EventActor(kind="tool", harness="test", session="author"),
        binding="binding",
        generation=2,
    )
    active = ReviewActivated.model_construct(
        deliverable=qualified,
        deliverable_guard_event_id="guard",
        review_id="review",
    )
    result = SimpleNamespace(
        repo=archive_repo,
        story=16,
        authority=authority,
        binding=binding,
        life=SimpleNamespace(
            kind="spike",
            workflow_state=SimpleNamespace(state_id="review", revision=POLICY),
            delivery_target=TARGET,
        ),
        attempt=SimpleNamespace(
            closed=False,
            clock_mode="review-stopped",
            clocks=(SimpleNamespace(cause_event_id=witness.activation_event),),
        ),
        evidence=SimpleNamespace(
            deliverable_review_entry=SimpleNamespace(
                envelope=SimpleNamespace(id="guard"),
            ),
            effective_reviews={"review": active},
            facts={},
        ),
        capsules={"review": (b"capsule", SimpleNamespace(source_bytes=CONTENT))},
        snapshot=SNAPSHOT,
        policy=SimpleNamespace(
            workflow=SimpleNamespace(digest=POLICY),
            source=SimpleNamespace(digest=POLICY),
        ),
        publication=PublicationOutcome.NOT_APPLICABLE,
        raw=b"pinned story",
        state=object(),
    )
    monkeypatch.setattr(
        record,
        "resolve_effective_deliverable_review_in_view",
        Mock(return_value=witness),
    )
    monkeypatch.setattr(record, "_load", Mock(return_value=result))
    monkeypatch.setattr(
        record, "_append", Mock(return_value=EventAppend(story=16, records=(b"test",)))
    )
    return result


@pytest.mark.parametrize(
    ("issue", "expected"),
    [
        ("code", LocalOutcome.REFUSED),
        ("develop", LocalOutcome.REFUSED),
        ("test", LocalOutcome.REFUSED),
        ("active", LocalOutcome.REFUSED),
        ("closed", LocalOutcome.REFUSED),
        ("prior-entry", LocalOutcome.REFUSED),
        ("wrong-clock-event", LocalOutcome.REFUSED),
        ("wrong-scope", LocalOutcome.REFUSED),
        ("missing-proof", LocalOutcome.UNAVAILABLE),
        ("missing-capsule", LocalOutcome.UNAVAILABLE),
        ("worktree-drift", LocalOutcome.REFUSED),
        ("nonregular", LocalOutcome.REFUSED),
        ("symlink", LocalOutcome.REFUSED),
        ("permission", LocalOutcome.UNAVAILABLE),
    ],
)
def test_archive_refuses_unqualified_review_authority(
    view, monkeypatch, issue, expected
):
    match issue:
        case "code":
            view.life.kind = "story"
        case "develop" | "test":
            view.life.workflow_state.state_id = "dev" if issue == "develop" else "test"
        case "active":
            view.attempt.clock_mode = "active"
        case "closed":
            view.attempt.closed = True
        case "prior-entry":
            view.evidence.deliverable_review_entry.envelope.id = "new-entry"
        case "wrong-clock-event":
            view.attempt.clocks[-1].cause_event_id = "other-clock"
        case "wrong-scope":
            view.life.delivery_target = TARGET.model_copy(
                update={"ref": "refs/heads/other"}
            )
        case "missing-capsule":
            view.capsules.clear()
        case _:
            cause = {
                "missing-proof": ValueError(
                    "A declared check has no current effective proof."
                ),
                "worktree-drift": DeliverableReviewDrift("changed", "changed"),
                "nonregular": NotRegularFile("directory"),
                "symlink": OSError(ELOOP, "symbolic"),
                "permission": PermissionError("cannot read"),
            }[issue]

            def unavailable(*_args):
                raise ReviewUnavailable(str(cause)) from cause

            monkeypatch.setattr(
                record, "resolve_effective_deliverable_review_in_view", unavailable
            )
    apply = Mock()
    monkeypatch.setattr(record, "mutate", apply)
    result = record.record_archive(view.authority, "review")
    assert result.command.local == expected
    apply.assert_not_called()


def intercept_mutation(monkeypatch, view, *, before=None, pending=False):
    operation = Mock()

    def mutate(_installation, op, expected, *, ports):
        operation(op)
        if before:
            before()
        decision = ports.write_authorization(op.owner, op.change)
        return OperationResult(
            CommandResult(
                operation_id=op.operation_id,
                local=LocalOutcome.COMPLETED
                if decision.allowed
                else LocalOutcome.REFUSED,
                publication=PublicationOutcome.PENDING if pending else view.publication,
            ),
            expected,
            authorization=decision,
        )

    monkeypatch.setattr(record, "mutate", mutate)
    return operation


@pytest.mark.parametrize(
    ("issue", "expected"),
    [
        ("archive", LocalOutcome.REFUSED),
        ("archive-disappeared", LocalOutcome.REFUSED),
        ("review-entry", LocalOutcome.REFUSED),
        ("validation", LocalOutcome.UNAVAILABLE),
        ("custody", LocalOutcome.CONFLICT),
        ("worktree", LocalOutcome.REFUSED),
    ],
)
def test_archive_ref_move_at_authorization_prevents_retention(
    view, monkeypatch, issue, expected
):
    view.repo.read_blobs.side_effect = lambda _, paths: {
        path: CONTENT if path == SOURCE.path else None for path in paths
    }

    def change():
        match issue:
            case "archive":
                view.repo.enumerated_refs.return_value = ref_row(OTHER.commit)
            case "archive-disappeared":
                view.repo.enumerated_refs.return_value = b""
            case "review-entry":
                view.evidence.deliverable_review_entry.envelope.id = "new-entry"
            case "validation":
                record.resolve_effective_deliverable_review_in_view.side_effect = (
                    ReviewUnavailable("Managed receipt is unavailable.")
                )
            case "custody":
                view.authority.require.side_effect = BindingConflict("Stale lease.")
            case "worktree":
                error = ReviewUnavailable("Live artifact changed.")
                error.__cause__ = DeliverableReviewDrift(
                    "Live artifact changed.", "other"
                )
                record.resolve_effective_deliverable_review_in_view.side_effect = error

    apply = intercept_mutation(monkeypatch, view, before=change)
    result = record.record_archive(view.authority, "review")
    assert result.command.local == expected
    assert not result.authorization.allowed
    assert result.snapshot == SNAPSHOT
    apply.assert_called_once()


def good_archive_record(view):
    proof = record.archive_basis(view, "review").proof
    row = SimpleNamespace(
        payload=record._verified_fact(proof),
        envelope=SimpleNamespace(
            policy_digest=POLICY, operation_id="original-operation"
        ),
    )
    return proof, row


@pytest.mark.parametrize(
    "issue",
    [
        "exact",
        "missing-blob",
        "wrong-blob",
        "missing-event",
        "duplicate",
        "other-proof",
    ],
)
def test_archive_retention_is_atomic_and_idempotent(view, monkeypatch, issue):
    proof, row = good_archive_record(view)
    before = {"missing-blob": None, "wrong-blob": b"changed"}.get(issue, proof.content)
    rows = (
        ()
        if issue == "missing-event"
        else (row, row)
        if issue == "duplicate"
        else (row,)
    )
    if issue == "other-proof":
        row.payload = row.payload.model_copy(update={"receipt_digest": "9" * 64})
    view.evidence.facts["core.delivery.verified"] = rows
    view.repo.read_blobs.side_effect = lambda _, paths: {
        path: CONTENT if path == SOURCE.path else before for path in paths
    }
    mutate = Mock()
    monkeypatch.setattr(record, "mutate", mutate)
    result = record.record_archive(view.authority, "review")
    assert result.command.local == (
        LocalOutcome.COMPLETED if issue == "exact" else LocalOutcome.CONFLICT
    )
    assert result.snapshot == SNAPSHOT
    if issue == "exact":
        assert result.command.operation_id == "original-operation"
    mutate.assert_not_called()


@pytest.mark.parametrize("pending", [False, True])
def test_archive_retains_exact_receipt_and_reads(view, monkeypatch, pending):
    view.repo.read_blobs.side_effect = lambda _, paths: {
        path: CONTENT if path == SOURCE.path else None for path in paths
    }
    invoked = intercept_mutation(monkeypatch, view, pending=pending)
    result = record.record_archive(view.authority, "review")
    assert result.command.local == LocalOutcome.COMPLETED
    assert result.command.publication == (
        PublicationOutcome.PENDING if pending else view.publication
    )
    assert bool(result.command.evidence) is not pending
    (op,) = invoked.call_args.args
    (write,) = op.change.writes
    proof = VerifiedDeliveryProof.model_validate_json(write.content)
    assert write.content == proof.content and proof.result is None
    assert op.intent.payload == write.content
    assert result.command.operation_id == op.operation_id
    assert set(op.change.read_set) >= {ReadExpectation(path=SOURCE.path, digest=DIGEST)}


def test_archive_conflict_reloads_current_authority(view, monkeypatch):
    view.repo.read_blobs.side_effect = lambda _, paths: {
        path: CONTENT if path == SOURCE.path else None for path in paths
    }

    def planning_race(*_args, **_kwargs):
        view.repo.enumerated_refs.return_value = ref_row(OTHER.commit)
        return OperationResult(
            CommandResult(operation_id="conflict", local=LocalOutcome.CONFLICT),
            SNAPSHOT,
            "snapshot-changed",
        )

    monkeypatch.setattr(record, "mutate", Mock(side_effect=planning_race))
    result = record.record_archive(view.authority, "review")
    assert result.command.local == LocalOutcome.REFUSED
    assert record._load.call_count == 2
    record.mutate.assert_called_once()


@pytest.mark.parametrize(
    ("failure", "translated"),
    [
        (MissingReviewCapsule(terminal=False), ReviewUnavailable),
        (ReviewCustodyMismatch("disagrees"), BindingConflict),
    ],
)
def test_archive_load_distinguishes_missing_capsule_from_stale_lease(
    view, failure, translated
):
    record._load.side_effect = failure
    with pytest.raises(translated):
        record.record_archive(view.authority, "review")


def test_archive_publication_reuses_the_retained_operation(
    view, description_writers, monkeypatch
):
    from aitm_core.events import core_reducers, fold
    from aitm_core.rules.trips import _append
    from aitm_core.services import preflight_policy
    from aitm_core.store.publication import Publisher
    from tests.unit.test_c15 import EVENTS, graduated

    initial = graduated()
    proof = record.archive_basis(view, "review").proof
    primary, _ = description_writers({EVENTS: initial})
    repo = primary.repo
    anchor = primary.installation
    actual = preflight_policy(anchor)
    actual_digest = actual.policy.source.digest
    proof = proof.model_copy(
        update={
            "review": proof.review.model_copy(update={"policy_digest": actual_digest}),
        }
    )
    view.repo = repo
    view.raw = initial
    view.state = fold(initial.splitlines(keepends=True), core_reducers())
    view.policy = actual.policy
    view.snapshot = repo.tip()
    view.authority.workspace.installation = anchor
    view.capsules["review"] = (b"tested-capsule", view.capsules["review"][1])
    # The genuine Publisher exercises exact transaction and publication replay.
    # The independent native test supplies live review and archive qualification.
    cap = record.capsule_path(view.story, proof.review.review_id)
    constructed = repo.create_commit(
        repo.tip(), {cap: b"tested-capsule"}, "retained-capsule"
    )
    repo.compare_and_swap(constructed.revision, repo.tip().revision)
    repo.shared = repo.tip()
    view.snapshot = repo.tip()
    view.publication = PublicationOutcome.VERIFIED
    monkeypatch.setattr(record, "_append", _append)
    repo.reject_push = True
    before = repo.tip()
    result = record._retain(view, proof, lambda: proof, archive_reads=())
    command = result.command
    assert command.local == "completed" and command.publication == "pending", command
    assert repo.shared == before
    committed = repo.tip()
    publisher = Publisher(anchor)
    operation = publisher.request(command.operation_id)
    assert operation.intent.payload == proof.content
    after = publisher.publish(command.operation_id)
    assert after.status == "published" and after.local_completed, after
    assert repo.shared == repo.tip() == committed
    retained = repo.read_blobs(
        committed.tree, (EVENTS, operation.change.writes[0].path)
    )
    evidence = fold(
        retained[EVENTS].splitlines(keepends=True), core_reducers()
    ).domains["evidence"]
    (event,) = evidence.facts["core.delivery.verified"]
    assert event.envelope.operation_id == command.operation_id
    assert retained[operation.change.writes[0].path] == proof.content


def test_installed_archive_dispatches_only_to_scoped_recorder(monkeypatch):
    install = object()
    monkeypatch.setattr(deliver, "Repository", Mock())
    monkeypatch.setattr(
        deliver, "_active_installation", Mock(return_value=(install, None))
    )
    monkeypatch.setattr(deliver, "Workspace", Mock(return_value=object()))
    retained = OperationResult(
        CommandResult(operation_id="archive", local=LocalOutcome.COMPLETED), SNAPSHOT
    )
    dispatch = Mock(return_value=retained)
    monkeypatch.setattr(deliver, "record_archive", dispatch)
    assert (
        deliver.handle(
            ("deliver",), (*ARGS, "--review", "record", "--method", "archive")
        )
        == retained.command
    )
    authority, requested = dispatch.call_args.args
    assert (
        authority.story,
        authority.binding,
        authority.generation,
        authority.session,
        requested,
    ) == (16, "binding", 2, "author", "record")


def test_activation_introduction_requires_an_unbroken_prefix():
    from aitm_core.delivery.planning import introduction

    a = b'{"id":"a"}\n'
    b = a + b'{"id":"activation"}\n{"id":"clock"}\n'
    assert introduction([a, b, b + b"next\n"], b) == 1
    for logs in ([b], [a, b, a, b], [a, b"other\n", b], [a, b + b"extra\n"]):
        with pytest.raises(ValueError):
            introduction(logs, b)


def test_shared_archive_retry_never_changes_origin(view, monkeypatch):
    from aitm_core.delivery import planning

    legacy, row = good_archive_record(view)
    view.authority.workspace.installation.code_remote = "code"
    monkeypatch.setattr(planning, "eligible", Mock(return_value=True))
    refs = (
        planning.VARIANT,
        *legacy.proof_refs[1:],
        "archive-context-sha256:" + POLICY,
    )
    observation = record.ArchiveObservation(
        target=TARGET,
        content=CONTENT,
        digest=DIGEST,
        authority="registered-archive",
        proof_refs=refs,
    )
    monkeypatch.setattr(planning, "observe", Mock(return_value=observation))
    shared = record.archive_basis(view, "review").proof
    assert shared.proof_refs == refs
    assert shared.method == "archive" and shared.result is None
    view.evidence.facts["core.delivery.verified"] = (row,)
    view.repo.read_blobs.side_effect = lambda _, paths: {
        path: legacy.content for path in paths
    }
    with pytest.raises(record.ArchiveFailure, match="hosted archive"):
        record.archive_basis(view, "review")
    planning.observe.assert_called_once()
    row.payload = record._verified_fact(shared)
    view.repo.read_blobs.side_effect = lambda _, paths: {
        path: shared.content for path in paths
    }
    assert record.archive_basis(view, "review").proof == shared
    planning.eligible.return_value = False
    with pytest.raises(record.ArchiveFailure, match="origin"):
        record.archive_basis(view, "review")
    planning.eligible.return_value = True
    for malformed in (
        refs[::-1],
        refs + ("extra",),
        ("unknown", *refs[1:]),
        (*refs[:-1], "archive-context-sha256:" + "A" * 64),
    ):
        altered = shared.model_copy(update={"proof_refs": malformed})
        assert (
            record.read_archive_delivery_proof(
                view.repo, altered.content, record._verified_fact(altered), view=view
            )
            is None
        )


def test_publication_rechecks_history_and_file_modes(view):
    from aitm_core.delivery import planning

    proof, _ = good_archive_record(view)
    operation = SimpleNamespace(
        intent=SimpleNamespace(payload=proof.content),
        change=SimpleNamespace(
            read_set=(ReadExpectation(path=SOURCE.path, digest=DIGEST),)
        ),
    )
    repo = Mock()
    planning.check_replay(repo, SNAPSHOT, operation)
    repo.linear_blob_history.assert_not_called()
    refs = (planning.VARIANT, *proof.proof_refs[1:], "archive-context-sha256:" + POLICY)
    operation.intent.payload = proof.model_copy(update={"proof_refs": refs}).content
    repo.linear_blob_history.return_value = {PIN.commit: b"log"}
    repo.has_regular_blob.return_value = True
    planning.check_replay(repo, SNAPSHOT, operation)
    # A preceding replayed operation changed the parent identity.
    stacked = Snapshot("store", OTHER.commit, OTHER.tree)
    planning.check_replay(repo, stacked, operation)
    repo.linear_blob_history.assert_called_with(
        PIN.commit, OTHER.commit, ".aitm/stories/000/16/events.jsonl"
    )
    repo.has_regular_blob.return_value = False
    with pytest.raises(ValueError):
        planning.check_replay(repo, SNAPSHOT, operation)
    repo.has_regular_blob.return_value = True
    repo.linear_blob_history.return_value[OTHER.commit] = b"changed"
    with pytest.raises(ValueError):
        planning.check_replay(repo, SNAPSHOT, operation)


def test_planning_origin_needs_exact_native_scope_and_active_registry(
    view, monkeypatch
):
    import json

    from aitm_core.delivery import planning
    from aitm_core.ext.registry import RegistryStatus
    from aitm_core.models.config import BacklogIssuer
    from aitm_core.models.lifecycle import Graduation
    from tests.unit.test_c15 import graduated

    review = record.archive_review(view, "review")[0]
    install = view.authority.workspace.installation
    install.code_remote = "origin"
    install.code_remote_ref = REF
    install.store = SimpleNamespace(
        planning_remote="shared", planning_ref=PLANNING, code_default_ref=REF
    )
    install.routing = view.policy.routing = object()
    install.issuer = BacklogIssuer(
        backlog="hosted",
        backlog_repository=TARGET.repository,
        numbering_namespace="hosted:anchored",
    )
    view.policy.writes_fenced = False
    view.binding.branch = None
    view.life.relationships = SimpleNamespace(parent=None, blocked_by=[])
    data = json.loads(graduated())["data"]
    data.update(
        kind="spike", issue="hosted:anchored#16", delivery_target=TARGET.model_dump()
    )
    view.life.graduation = Graduation.model_validate_json(json.dumps(data))
    view.state = SimpleNamespace(domains={"lifecycle": view.life})
    registry = Mock()
    registry.extension_status.return_value.status = RegistryStatus.ENABLED
    monkeypatch.setattr(planning, "load_extensions", lambda *_: registry)
    assert planning.eligible(view, review)
    for obj, key, value in (
        (install, "code_remote_ref", "refs/heads/wrong"),
        (view.life.relationships, "parent", 12),
        (view.binding, "branch", REF),
        (
            view.life,
            "graduation",
            view.life.graduation.model_copy(update={"issue": "hosted:foreign#16"}),
        ),
        (registry.extension_status.return_value, "status", RegistryStatus.DISABLED),
        (view.policy, "writes_fenced", True),
    ):
        with monkeypatch.context() as m:
            m.setattr(obj, key, value)
            assert not planning.eligible(view, review)
        assert planning.eligible(view, review)
    view.policy.writes_fenced = True
    assert planning.matches_installation(view, review)


def test_split_clock_cannot_identify_an_activation_commit():
    from aitm_core.delivery.planning import introduction

    activation = b'{"id":"activation"}\n'
    both = activation + b'{"id":"clock"}\n'
    assert introduction([None, both], both) == 1
    with pytest.raises(ValueError, match="single activation"):
        introduction([None, activation, both], both)
