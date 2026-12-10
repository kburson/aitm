"""Recovery review preserves the original stopped clock and explicit proof scope."""

from dataclasses import replace
from hashlib import sha256
from json import dumps
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.events import StoryState
from aitm_core.models.attempts import SourceSnapshot
from aitm_core.models.common import LocalOutcome
from aitm_core.models.events import EventActor, validate_envelope
from aitm_core.models.evidence import ReviewRecorded
from aitm_core.models.operations import OperationOwner, ReadExpectation
from aitm_core.reducers.evidence import EvidenceState, ObservedFact
from aitm_core.relationships import EventContext
from aitm_core.reviews import activation, recovery
from aitm_core.reviews.activation import SourceReviewInput
from aitm_core.reviews.source import ReviewCapsule, capsule_path
from aitm_core.services import ServicePorts
from tests.unit.test_c73 import review as review


def test_recovery_review_holds_have_exact_typed_outcomes():
    from aitm_core.reviews.recovery import RecoveryReviewHold

    assert RecoveryReviewHold("proof-unavailable").outcome == LocalOutcome.UNAVAILABLE
    assert RecoveryReviewHold("publication-pending").outcome == LocalOutcome.UNAVAILABLE
    assert RecoveryReviewHold("proof-conflict").outcome == LocalOutcome.REFUSED
    assert RecoveryReviewHold("live-authority-refused").outcome == LocalOutcome.REFUSED
    assert RecoveryReviewHold("review-superseded").outcome == LocalOutcome.REFUSED


def test_stopped_reconstruction_is_registered_as_separate_evidence():
    from aitm_core.reducers.evidence import evidence_schemas

    assert (
        evidence_schemas()["core.review.reconstructed"].__name__
        == "ReviewReconstructed"
    )


def test_cli_preserves_published_recovery_completion_identity(monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_core.cli import evidence
    from aitm_core.models.common import CommandResult, PublicationOutcome

    command = CommandResult(
        operation_id="retained-c38-projection",
        local=LocalOutcome.COMPLETED,
        publication=PublicationOutcome.VERIFIED,
        evidence=("projection-row",),
    )
    monkeypatch.setattr(evidence, "Repository", Mock())
    monkeypatch.setattr(
        evidence, "_active_installation", Mock(return_value=(object(), None))
    )
    monkeypatch.setattr(evidence, "Workspace", Mock())
    monkeypatch.setattr(
        evidence,
        "reconcile_evidence",
        Mock(
            return_value=SimpleNamespace(
                activation=None, recovery_command=command, spike=False, evidence=None
            )
        ),
    )

    assert (
        evidence.handle(
            ("evidence", "reconcile"),
            (
                "--story",
                "17",
                "--binding",
                "exact",
                "--generation",
                "3",
                "--session",
                "recover",
            ),
            ports=ServicePorts(),
        )
        == command
    )


def test_reconstruction_batch_preserves_single_event_even_with_other_valid_fact():
    from types import SimpleNamespace

    import pytest

    from aitm_core.reducers.evidence import EvidenceIntegrityError, validate_core_batch
    from aitm_core.reviews.recovery import RECONSTRUCTED, RECORDED

    projection = SimpleNamespace(id="projection", type=RECONSTRUCTED, data={})
    other = SimpleNamespace(id="verdict", type=RECORDED, data={})
    validate_core_batch((projection,))
    with pytest.raises(EvidenceIntegrityError, match="standalone"):
        validate_core_batch((projection, other))


def test_current_and_frozen_readers_keep_missing_and_conflict_typed(monkeypatch):
    from unittest.mock import Mock

    from aitm_core.reviews import recovery

    original = Mock(side_effect=ValueError("contradictory immutable proof"))
    monkeypatch.setattr(recovery, "_historic", original)
    assert (
        recovery.read_recovery_review_basis(
            object(),
            snapshot=object(),
            state=object(),
            subject=object(),
            before_sequence=1,
        ).code
        == "proof-conflict"
    )
    monkeypatch.setattr(recovery, "_historic", Mock(side_effect=FileNotFoundError))
    assert (
        recovery.read_recovery_review_basis(
            object(),
            snapshot=object(),
            state=object(),
            subject=object(),
            before_sequence=1,
        ).code
        == "proof-unavailable"
    )
    live = Mock(side_effect=recovery.RecoveryReviewHold("live-authority-refused"))
    monkeypatch.setattr(recovery, "_current", live)
    assert (
        recovery.qualify_current_recovery_review_basis(
            object(),
            checked=object(),
            snapshot=object(),
            state=object(),
            binding=object(),
        ).code
        == "live-authority-refused"
    )
    live.side_effect = recovery.RecoveryReviewHold("publication-pending")
    assert (
        recovery.qualify_current_recovery_review_basis(
            object(),
            checked=object(),
            snapshot=object(),
            state=object(),
            binding=object(),
        ).code
        == "publication-pending"
    )


def test_later_same_generation_changes_only_supersede_within_cutoff():
    from types import SimpleNamespace

    from aitm_core.reviews import recovery

    subject = SimpleNamespace(generation=3)
    old = SimpleNamespace(
        sequence=12,
        type=recovery.RECORDED,
        data={"attempt": "accepted", "generation": 2, "verdict": "changes"},
    )
    passed = SimpleNamespace(
        sequence=13,
        type=recovery.RECORDED,
        data={"attempt": "accepted", "generation": 3, "verdict": "pass"},
    )
    changes = SimpleNamespace(
        sequence=15,
        type=recovery.RECORDED,
        data={"attempt": "accepted", "generation": 3, "verdict": "changes"},
    )
    assert not recovery._before_effect_superseded(
        (old, passed, changes), subject, "accepted", 15
    )
    assert recovery._before_effect_superseded(
        (old, passed, changes), subject, "accepted", 14
    )
    assert not recovery._before_effect_superseded(
        (old, passed), subject, "accepted", 10
    )


def test_fresh_activation_wire_excludes_ordinary_or_earlier_admission():
    from copy import deepcopy

    import pytest
    from pydantic import ValidationError

    from aitm_core.models.evidence import ReviewActivated

    payload = {
        "review_id": "fresh",
        "attempt": "existing",
        "generation": 3,
        "source": {"commit": "a" * 40, "tree": "b" * 40},
        "activation_capture": "c" * 64,
        "policy_digest": "d" * 64,
        "proof_refs": ["record"],
        "reason": "Independent pass",
        "recovery_admission": {
            "authority_id": "exact-authority",
            "close_event": "old-close",
            "reopen_event": "issued",
            "holder_event": "consumed",
            "binding": "new",
            "verification_event": "effective",
            "recorded_event": "pass",
            "capsule_digest": "e" * 64,
        },
    }
    from json import dumps

    assert (
        ReviewActivated.model_validate_json(dumps(payload)).recovery_admission.binding
        == "new"
    )
    earlier = deepcopy(payload) | {"reviewed_generation": 2}
    with pytest.raises(ValidationError, match="incompatible"):
        ReviewActivated.model_validate_json(dumps(earlier))
    stripped = {
        key: value for key, value in payload.items() if key != "recovery_admission"
    }
    assert (
        "recovery_admission"
        not in ReviewActivated.model_validate_json(dumps(stripped)).model_dump()
    )


def test_recovery_cli_returns_exact_pending_result(monkeypatch):
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_core.cli import evidence
    from aitm_core.models.common import CommandResult, PublicationOutcome

    command = CommandResult(
        operation_id="same-projection",
        local=LocalOutcome.COMPLETED,
        publication=PublicationOutcome.PENDING,
        evidence=("publication-pending",),
    )
    monkeypatch.setattr(evidence, "Repository", Mock())
    monkeypatch.setattr(
        evidence, "_active_installation", Mock(return_value=(object(), None))
    )
    monkeypatch.setattr(evidence, "Workspace", Mock())
    monkeypatch.setattr(
        evidence,
        "reconcile_evidence",
        Mock(return_value=SimpleNamespace(recovery_command=command)),
    )
    assert (
        evidence.handle(
            ("evidence", "reconcile"),
            (
                "--story",
                "17",
                "--binding",
                "exact",
                "--generation",
                "3",
                "--session",
                "recover",
            ),
            ports=ServicePorts(),
        )
        == command
    )


def test_recovery_independence_and_response_integrity_reuse_c73(review, monkeypatch):
    from dataclasses import replace
    from json import dumps
    from types import SimpleNamespace
    from unittest.mock import Mock

    import pytest

    from aitm_core.reviews import recovery
    from aitm_core.reviews.source_record import SourceReviewRefusal
    from aitm_core.reviews.topology import IdentityBinding, Participant

    payload, responses, original, source_policy = review
    authority = SimpleNamespace(
        ended_generation=2,
        attempt=payload["attempt"],
        origin=SimpleNamespace(session="recovery-owner"),
    )
    subject = SimpleNamespace(
        story=payload["story"],
        generation=payload["generation"],
        work_pin=SimpleNamespace(authority_store="exact-installation"),
    )
    state, attempt = object(), object()
    holder_history = Mock(return_value=original.implementations)
    monkeypatch.setattr(recovery, "current_attempt", lambda _: attempt)
    monkeypatch.setattr(recovery, "implementation_participants", holder_history)
    policy = SimpleNamespace(
        config=SimpleNamespace(review=SimpleNamespace(source=source_policy))
    )

    def validate(files=responses, mapping=original.identities):
        return recovery._review_record(
            state,
            subject,
            authority,
            original.source,
            dumps(payload).encode(),
            files,
            mapping,
            original.source_bytes,
            policy,
            None,
        )

    assert validate().record.record_id == payload["record_id"]
    holder_history.assert_called_once_with(
        state, attempt, 2, authority_store="exact-installation"
    )
    with pytest.raises(SourceReviewRefusal, match="changed review bytes"):
        validate({next(iter(responses)): b"altered"})
    same_session = IdentityBinding(
        Participant("installed", authority.origin.session, "external"),
        "reviewer-1",
        "xai",
    )
    with pytest.raises(recovery.RecoveryReviewHold, match="proof-conflict"):
        validate(
            mapping=replace(
                original.identities,
                bindings=(*original.identities.bindings, same_session),
            )
        )


def test_recovery_current_basis_reobserves_capsule_read_and_replaces_journal_preimage(
    monkeypatch,
):
    from hashlib import sha256
    from types import SimpleNamespace
    from unittest.mock import Mock

    import pytest

    from aitm_core.models.operations import ReadExpectation, story_event_path
    from aitm_core.reviews import recovery

    path = ".aitm/retained-capsule"
    journal = story_event_path(17)
    digest = sha256(b"exact").hexdigest()
    repo = Mock()
    repo.read_blobs.return_value = {path: b"exact"}
    operations = (
        ReadExpectation(path=journal, digest="1" * 64),
        ReadExpectation(path=path, digest=digest),
    )
    basis = SimpleNamespace(mode="restored", reads=operations)
    view = SimpleNamespace(
        installation=SimpleNamespace(repository=repo),
        holder=SimpleNamespace(reads=()),
        subject=SimpleNamespace(story=17),
        snapshot=SimpleNamespace(tree="tree"),
        raw=b"current history",
    )
    result = recovery._current_basis(view, basis)
    assert result.reads == (
        ReadExpectation(path=journal, digest=sha256(view.raw).hexdigest()),
        ReadExpectation(path=path, digest=digest),
    )
    repo.read_blobs.return_value = {path: b"tampered"}
    with pytest.raises(recovery.RecoveryReviewHold, match="proof-conflict"):
        recovery._current_basis(view, basis)


def test_recovery_binding_cannot_enter_c40_transforms_or_c41_delivery(monkeypatch):
    from contextlib import nullcontext
    from types import SimpleNamespace
    from unittest.mock import Mock

    import pytest

    from aitm_core.delivery import mutate, reconcile
    from aitm_core.models.attempts import BindingPurpose
    from aitm_core.reviews.activation import ReviewAuthority
    from aitm_core.reviews.source_record import SourceReviewRefusal

    workspace = Mock()
    workspace.lock.return_value = nullcontext()
    workspace.require.return_value = SimpleNamespace(purpose=BindingPurpose.EVIDENCE)
    authority = ReviewAuthority(workspace, 77, "evidence-holder", 3, "recover")
    intent = SimpleNamespace(review=SimpleNamespace(story=77))
    transform = Mock()
    monkeypatch.setattr(mutate, "_validate_expected", transform)

    result = mutate.execute_delivery(authority, intent)
    assert result.status == "refused"
    with pytest.raises(SourceReviewRefusal, match="implementation binding"):
        reconcile.reconcile_delivery(authority, intent)
    transform.assert_not_called()
    assert workspace.repo.mock_calls == []


def test_fresh_activation_paired_clock_outside_exclusive_cutoff_is_unavailable():
    from types import SimpleNamespace

    import pytest

    from aitm_core.reviews import recovery

    activate = SimpleNamespace(type=recovery.ACTIVATED, sequence=41)
    stop = SimpleNamespace(type=recovery.CLOCK, sequence=42)
    with pytest.raises(recovery.RecoveryReviewHold, match="proof-unavailable"):
        recovery._activation_clock_row((activate, stop), before_sequence=42)
    assert recovery._activation_clock_row((activate, stop), before_sequence=43) is stop
    with pytest.raises(recovery.RecoveryReviewHold, match="proof-conflict"):
        recovery._activation_clock_row((activate,), before_sequence=43)


def test_stopped_proof_only_superseded_by_positively_matching_original_subject():
    from types import SimpleNamespace

    import pytest

    from aitm_core.reviews import recovery

    source = SimpleNamespace(model_dump=lambda **_: {"commit": "work", "tree": "exact"})
    subject = SimpleNamespace(
        work_pin=SimpleNamespace(
            work=source,
            authority_store="store",
            authority_ref="refs/heads/planning",
            binding="old",
        )
    )
    old = SimpleNamespace(
        fact=SimpleNamespace(
            attempt="accepted", original_generation=2, review_id="prior"
        ),
        activation=SimpleNamespace(policy_digest="policy"),
        review=SimpleNamespace(capsule=SimpleNamespace(execution_id="first")),
    )
    checkpoint = SimpleNamespace(session_end=SimpleNamespace(sequence=70))
    fields = {"attempt": "accepted", "generation": 2, "source": source.model_dump()}

    def row(kind, seq=71, **data):
        return SimpleNamespace(
            type=kind, sequence=seq, policy_digest="policy", data=fields | data
        )

    for other in (
        row("core.review.invalidated", 66, review_id="prior"),
        row("core.review.invalidated", review_id="other"),
        row("core.review.invalidated", generation=3, review_id="prior"),
        row(
            recovery.RECORDED,
            verdict="changes",
            source={"commit": "another", "tree": "another"},
        ),
    ):
        recovery._check_stopped_supersession((other,), old, subject, checkpoint)
    for relevant in (
        row("core.review.invalidated", review_id="prior"),
        row(recovery.RECORDED, verdict="changes"),
        row(
            "core.execution.recorded",
            action_key="core.verify.local-pre-push",
            authority_store="store",
            authority_ref="refs/heads/planning",
            candidate={"source": source.model_dump()},
            execution_id="second",
            phase="finished",
        ),
    ):
        with pytest.raises(recovery.RecoveryReviewHold, match="review-superseded"):
            recovery._check_stopped_supersession((relevant,), old, subject, checkpoint)


def _prior_review_history(review, rows):
    payload, responses, history, _ = review
    story = history.story
    work = SourceSnapshot(commit=history.source.head, tree=history.source.tree)
    owner = OperationOwner(
        actor=EventActor(kind="tool", harness="aitm-cli", session="previous")
    )
    raw = b""
    state = StoryState(story_id=story)
    capsules = {}
    reviews = []
    for review_id, findings in rows:
        path = capsule_path(story, review_id)
        proof = "old-proof"
        digest = None
        if findings is not None:
            capsule = ReviewCapsule(
                record=dumps(
                    payload
                    | {
                        "record_id": review_id,
                        "generation": history.generation - 1,
                        "verdict": "changes",
                        "findings": findings,
                    }
                ).encode(),
                files=responses,
                source_bytes=history.source_bytes,
                identities=history.identities,
                execution_id="old-execution",
                execution_proof=proof,
                policy_digest="a" * 64,
            )
            capsules[path] = capsule.content
            digest = capsule.digest
        fact = ReviewRecorded(
            review_id=review_id,
            attempt=history.attempt,
            generation=history.generation - 1,
            source=work,
            verdict="changes",
            reviewer_ref=payload["reviewer"]["provenance"],
            proof_refs=(path, proof) if digest is not None else (proof,),
            capsule_digest=digest,
        )
        context = EventContext(
            f"intake-{review_id}", owner, "2026-12-08T15:00:00+00:00", "a" * 64
        )
        append = context.encode(story, recovery.RECORDED, state, fact, "verdict")
        reviews.append(ObservedFact(validate_envelope(append), fact))
        raw += append + b"\n"
        state = replace(
            state,
            next_sequence=state.next_sequence + 1,
            prior_log_digest=sha256(raw).hexdigest(),
        )
    projection = EvidenceState(
        story,
        facts={recovery.RECORDED: tuple(reviews)},
        reviews={row.payload.review_id: row.payload for row in reviews},
    )
    return (
        raw,
        replace(state, domains={"lifecycle": object(), "evidence": projection}),
        capsules,
    )


@pytest.mark.parametrize(
    ("case", "outcome", "pending"),
    [
        ("omits", LocalOutcome.REFUSED, "proof-conflict"),
        ("resolves", LocalOutcome.COMPLETED, None),
        ("missing", LocalOutcome.UNAVAILABLE, "proof-unavailable"),
        ("tampered", LocalOutcome.REFUSED, "proof-conflict"),
        ("prior-resolution", LocalOutcome.COMPLETED, None),
        ("prior-reopening", LocalOutcome.REFUSED, "proof-conflict"),
    ],
)
def test_recovery_intake_checks_earlier_required_findings(
    review, monkeypatch, case, outcome, pending
):
    payload, responses, history, source_policy = review
    source = history.source
    work = SourceSnapshot(commit=source.head, tree=source.tree)
    baseline = SourceSnapshot(commit=source.base, tree="f" * 40)
    story, attempt, generation = history.story, history.attempt, history.generation
    required = {"finding_id": "F1", "required": True, "disposition": "open"}
    resolved = required | {"disposition": "resolved"}
    optional = {"finding_id": "F2", "required": False, "disposition": "open"}
    # IDs and path hashes differ from journal ordering.
    rows = [("z-open-required", [required])]
    if case in {"prior-resolution", "prior-reopening"}:
        rows.extend(
            (
                ("a-resolve-required", [resolved]),
                ("legacy-no-capsule", None),
                ("b-open-optional", [optional]),
            )
        )
    if case == "prior-reopening":
        rows.append(("c-reopen-required", [required]))
    raw, state, capsules = _prior_review_history(review, rows)
    expected_reads = {
        ReadExpectation(path=path, digest=sha256(content).hexdigest())
        for path, content in capsules.items()
    }
    old_path = capsule_path(story, rows[0][0])
    if case == "missing":
        del capsules[old_path]
    if case == "tampered":
        capsules[old_path] += b" "
    snapshot = SimpleNamespace(tree="d" * 40)

    def read_blobs(tree, paths):
        assert tree == snapshot.tree
        return {path: capsules.get(path) for path in paths}

    repo = SimpleNamespace(
        read_blobs=Mock(side_effect=read_blobs),
        has_regular_blob=Mock(return_value=True),
    )
    installation = SimpleNamespace(
        repository=repo, store=SimpleNamespace(planning_remote=None)
    )
    policy = SimpleNamespace(
        source=SimpleNamespace(digest="a" * 64),
        config=SimpleNamespace(review=SimpleNamespace(source=source_policy)),
    )
    authority = SimpleNamespace(
        ended_generation=generation - 1,
        attempt=attempt,
        origin=SimpleNamespace(session="recovery-owner"),
    )
    holder = SimpleNamespace(authority=authority, mode="rerun", reads=())
    work_pin = SimpleNamespace(
        authority_store="store",
        work=work,
        baseline=baseline,
        repository=source.repository,
        target=SimpleNamespace(ref=source.scope),
    )
    subject = SimpleNamespace(story=story, generation=generation, work_pin=work_pin)
    checked = SimpleNamespace(policy=policy)
    binding = SimpleNamespace(
        identity="recovery-binding", attempt=attempt, scope=SimpleNamespace(story=story)
    )
    view = SimpleNamespace(policy=policy, raw=raw, holder=holder, subject=subject)
    execution = SimpleNamespace(execution_id="rerun-execution")
    receipt = SimpleNamespace(
        proof="rerun-proof", capture_manifest=source.input_manifest
    )
    effect = SimpleNamespace(
        execution=execution,
        receipt=receipt,
        raw_manifest=history.source_bytes,
        reads=(),
    )
    monkeypatch.setattr(
        recovery, "_open", lambda *_: (installation, checked, snapshot, view.raw, state)
    )
    monkeypatch.setattr(recovery, "_current", lambda *_: view)
    monkeypatch.setattr(recovery, "_current_effect", lambda *_: effect)
    monkeypatch.setattr(
        recovery, "current_attempt", lambda *_: SimpleNamespace(clock_mode="active")
    )
    monkeypatch.setattr(
        recovery,
        "implementation_participants",
        lambda *_, **__: history.implementations,
    )
    write = Mock(return_value=object())
    monkeypatch.setattr(activation, "_apply", write)

    findings = [resolved] if case in {"resolves", "missing", "tampered"} else []
    submitted = SourceReviewInput(
        dumps(payload | {"findings": findings}).encode(),
        responses,
        history.identities,
        "pass",
    )
    result = recovery.record_recovery_review(object(), binding, submitted)

    if outcome == LocalOutcome.COMPLETED:
        assert result is write.return_value
        write.assert_called_once()
        _, render = write.call_args.args
        ((kind, fact, _),) = render(None)
        assert (kind, fact.review_id, fact.verdict) == (
            recovery.RECORDED,
            payload["record_id"],
            "pass",
        )
        assert set(write.call_args.kwargs["extra_reads"]) == expected_reads
    else:
        assert not write.called
        assert (result.command.local, result.command.pending) == (outcome, (pending,))

    observed_paths = [
        path for call in repo.read_blobs.call_args_list for path in call.args[1]
    ]
    assert observed_paths == [
        capsule_path(story, review_id)
        for review_id, findings in rows
        if findings is not None
    ]


@pytest.mark.parametrize(
    "variant",
    ["current", "legacy", "unknown-digest", "changed-postimage", "unresolved"],
)
def test_recovery_intake_history_authenticates_its_exact_preimage(monkeypatch, variant):
    from hashlib import sha256
    from types import SimpleNamespace
    from unittest.mock import Mock

    from aitm_core.events import StoryState
    from aitm_core.models.attempts import SourceSnapshot
    from aitm_core.models.events import EventActor, validate_envelope
    from aitm_core.models.evidence import ReviewRecorded
    from aitm_core.models.operations import (
        BlobWrite,
        OperationCategory,
        OperationOwner,
        ReadExpectation,
        story_event_path,
    )
    from aitm_core.recovery import RecoveryHold
    from aitm_core.relationships import EventContext
    from aitm_core.reviews import recovery
    from aitm_core.reviews.source import SourceReviewRefusal, capsule_path

    story = 17
    policy_digest = "a" * 64
    source = SourceSnapshot(commit="1" * 40, tree="2" * 40)
    owner = OperationOwner(
        actor=EventActor(kind="tool", harness="aitm-cli", session="recovery-author"),
        binding="evidence-holder",
        generation=3,
    )
    original = ReviewRecorded(
        review_id="old-review",
        attempt="attempt",
        generation=2,
        source=source,
        verdict="changes",
        reviewer_ref="prior-independent",
        proof_refs=("retained-proof",),
    )

    def encode(identity, fact):
        context = EventContext(
            identity, owner, "2026-12-09T20:00:00+00:00", policy_digest
        )
        return context.encode(
            story, recovery.RECORDED, StoryState(story_id=story), fact, "verdict"
        )

    preceding = encode("old-operation", original)
    before = preceding.removesuffix(b"\n") + b"\n"
    current = original.model_copy(
        update={"review_id": "fresh-review", "generation": 3, "verdict": "pass"}
    )
    row = validate_envelope(encode("native-intake", current))
    appended = row.raw_record.removesuffix(b"\n") + b"\n"
    postimage = before + appended
    current_path = capsule_path(story, current.review_id)
    current_bytes = b"frozen newly retained capsule"
    earlier_read = ReadExpectation(
        path=capsule_path(story, original.review_id), digest="b" * 64
    )
    origin_read = ReadExpectation(path="operation-receipt.json", digest="c" * 64)
    existing_reads = (
        ReadExpectation(
            path=story_event_path(story), digest=sha256(before).hexdigest()
        ),
        ReadExpectation(path=current_path, digest=None),
    )
    expected_reads = existing_reads + (() if variant == "legacy" else (earlier_read,))
    base = SimpleNamespace(tree="original-tree")
    origin = SimpleNamespace(tree="intake-tree")
    observed = SimpleNamespace(tree="later-tree")
    open_read = ReadExpectation(path="open-receipt.json", digest="d" * 64)
    holder_read = ReadExpectation(path="holder-receipt.json", digest="e" * 64)
    reads = tuple(
        sorted((*expected_reads, open_read, holder_read), key=lambda read: read.path)
    )
    retained = recovery._retained_operation(
        row,
        owner,
        "review.source-intake",
        appended.removesuffix(b"\n"),
        reads,
        (row,),
        category=OperationCategory.REVIEW_INTAKE,
        writes=(BlobWrite(path=current_path, content=current_bytes),),
    )
    record = SimpleNamespace(
        base="old-base",
        request_digest="9" * 64
        if variant == "unknown-digest"
        else retained.request_digest,
    )
    stored_after = postimage + (
        b"unexpected append\n" if variant == "changed-postimage" else b""
    )
    monkeypatch.setattr(
        recovery, "_origin", lambda *_: (record, before, stored_after, origin_read)
    )
    repository = SimpleNamespace(
        read_tree=Mock(return_value=base),
        record_origin=Mock(return_value=origin),
        read_blobs=lambda tree, paths: {
            path: current_bytes if tree == origin.tree else None for path in paths
        },
    )
    installation = SimpleNamespace(repository=repository)
    authority = SimpleNamespace(origin=SimpleNamespace(session=owner.actor.session))
    monkeypatch.setattr(
        recovery,
        "_original_custody",
        lambda *_: (
            SimpleNamespace(reads=()),
            None,
            None,
            None,
            authority,
            open_read,
            holder_read,
        ),
    )
    review = SimpleNamespace(
        row=row,
        read=SimpleNamespace(path=current_path),
        capsule=SimpleNamespace(content=current_bytes),
        record=object(),
    )
    validate = Mock(return_value=(earlier_read,))
    if variant == "unresolved":
        validate.side_effect = SourceReviewRefusal(
            "Retained required finding F1 remains unresolved."
        )
    monkeypatch.setattr(recovery, "_validate_prior_findings", validate)
    subject = SimpleNamespace(story=story, generation=3, binding=owner.binding)
    effect = SimpleNamespace(reads=())
    policy = SimpleNamespace(source=SimpleNamespace(digest=policy_digest))
    args = (
        installation,
        observed,
        stored_after + b"later events",
        subject,
        effect,
        review,
        policy,
    )
    if variant == "unresolved":
        with pytest.raises(SourceReviewRefusal, match="F1"):
            recovery._intake_origin(*args)
    elif variant in {"unknown-digest", "changed-postimage"}:
        with pytest.raises(RecoveryHold, match="recovery-operation-postimage-mismatch"):
            recovery._intake_origin(*args)
    else:
        assert recovery._intake_origin(*args) == origin_read
    validate.assert_called_once_with(
        installation, base, (validate_envelope(before),), review.record
    )
