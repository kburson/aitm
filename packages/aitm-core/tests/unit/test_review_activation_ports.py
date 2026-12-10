"""Exercise review activation and invalidation with fake current-authority ports."""

from contextlib import nullcontext
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.events import StoryState
from aitm_core.machine.guards import GuardDecision
from aitm_core.models.attempts import BindingPurpose, ExecutionCandidate, SourceSnapshot
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.evidence import (
    ComposedSourceReceipt,
    ReviewActivated,
    ReviewRecorded,
)
from aitm_core.models.lifecycle import LifecycleState
from aitm_core.models.operations import ReadExpectation
from aitm_core.models.source_review import CodeReviewSource
from aitm_core.models.verification import CaptureManifest
from aitm_core.reviews import activation as review
from aitm_core.reviews.topology import IdentityBinding, IdentityMapping, Participant
from aitm_core.services import ServicePorts
from aitm_core.store.backend import OperationResult, Snapshot
from aitm_core.verification.guards import VerificationBasis

STORY = 36
POLICY = "a" * 64
MANIFEST = "b" * 64
SOURCE = SourceSnapshot(commit="c" * 40, tree="d" * 40)
SNAPSHOT = Snapshot("planning", "e" * 40, "f" * 40)
TARGET = "refs/heads/trunk"
BRANCH = "refs/heads/story"
RECORD_ID = "review-a"
BASE = "1" * 40
CODE = CodeReviewSource(
    kind="code",
    repository="org/repo",
    scope=TARGET,
    base=BASE,
    head=SOURCE.commit,
    tree=SOURCE.tree,
    input_manifest=MANIFEST,
)
RECORDED = ReviewRecorded(
    attempt="a1",
    generation=1,
    source=SOURCE,
    review_id=RECORD_ID,
    verdict="pass",
    reviewer_ref="reviewer",
    proof_refs=("proof",),
)
ACTIVE = ReviewActivated(
    attempt="a1",
    generation=1,
    source=SOURCE,
    review_id=RECORD_ID,
    activation_capture=MANIFEST,
    policy_digest=POLICY,
    proof_refs=("proof",),
    reason="qualified",
)


@pytest.fixture
def authority_ports(monkeypatch):
    repo = Mock(ref="refs/heads/planning")
    repo.read_blobs.side_effect = lambda _tree, paths: dict.fromkeys(
        paths, b"retained history\n"
    )
    repo._run.return_value = SimpleNamespace(
        returncode=0, stdout=SOURCE.commit.encode()
    )
    workspace = Mock(repo=repo)
    workspace.lock.side_effect = nullcontext
    workspace.installation.store.planning_remote = None
    binding = SimpleNamespace(
        purpose=BindingPurpose.IMPLEMENTATION,
        attempt="a1",
        generation=1,
        identity="binding",
        source=SOURCE,
        anchor=SimpleNamespace(store_uuid="planning"),
        branch=BRANCH,
    )
    workspace.require.return_value = binding
    provider = Mock()
    authority = review.ReviewAuthority(
        workspace,
        STORY,
        "binding",
        1,
        "session",
        ServicePorts(candidate_verification=provider),
    )
    lifecycle = LifecycleState.model_construct(
        story_id=STORY,
        kind="story",
        graduation=SimpleNamespace(
            delivery_target=SimpleNamespace(repository=CODE.repository, ref=TARGET)
        ),
    )
    attempt = SimpleNamespace(
        started=SimpleNamespace(attempt="a1", plan_generation=1),
        generation=1,
        binding="binding",
        source=SOURCE,
        closed=False,
        executions={},
        clock_mode="active",
        used_millis=5,
        activity_generations=((1, "binding"),),
    )
    state = StoryState(story_id=STORY, domains={"lifecycle": lifecycle})
    preflight = Mock(
        return_value=SimpleNamespace(
            outcome=LocalOutcome.COMPLETED,
            policy=SimpleNamespace(
                source=SimpleNamespace(digest=POLICY),
                config=SimpleNamespace(
                    review=SimpleNamespace(
                        source=SimpleNamespace(independence="distinct-session")
                    )
                ),
            ),
            views=SimpleNamespace(
                planning=SimpleNamespace(observed_commit=SNAPSHOT.revision), shared=None
            ),
        )
    )
    storage = Mock()
    storage.read_tree.return_value = SNAPSHOT
    current_attempt = Mock(return_value=attempt)
    monkeypatch.setattr(review, "preflight_policy", preflight)
    monkeypatch.setattr(review, "backend", Mock(return_value=storage))
    monkeypatch.setattr(review, "current_attempt", current_attempt)
    monkeypatch.setattr(review, "fold", Mock(return_value=state))
    return SimpleNamespace(
        authority=authority,
        binding=binding,
        attempt=attempt,
        workspace=workspace,
        preflight=preflight,
        provider=provider,
        storage=storage,
        state=state,
        repo=repo,
    )


@pytest.mark.parametrize(
    ("mode", "message"),
    [
        ("wrong-purpose", "implementation binding"),
        ("no-policy", "policy or planning is unavailable"),
        ("unverified-shared", "Shared planning evidence is unavailable"),
        ("empty-history", "Story event history"),
        ("closed", "no open attempt"),
        ("foreign-binding", "attempt and current binding disagree"),
        ("verified-shared", None),
    ],
)
def test_review_authority_requires_bound_open_attempt_in_exact_planning_history(
    authority_ports, mode, message
):
    p = authority_ports
    if mode == "wrong-purpose":
        p.binding.purpose = BindingPurpose.PLANNING
    elif mode == "no-policy":
        p.preflight.return_value.outcome = LocalOutcome.UNAVAILABLE
    elif mode in {"unverified-shared", "verified-shared"}:
        p.workspace.installation.store.planning_remote = "origin"
        if mode == "verified-shared":
            p.preflight.return_value.views.shared = SimpleNamespace(
                status=review.ContinuityStatus.VERIFIED, valid_tip=SNAPSHOT.revision
            )
    elif mode == "empty-history":
        p.repo.read_blobs.side_effect = lambda _tree, paths: dict.fromkeys(paths)
    elif mode == "closed":
        p.attempt.closed = True
    else:
        p.binding.generation = 2
    if message:
        with pytest.raises(ValueError, match=message):
            review._load(p.authority)
    else:
        assert review._load(p.authority).publication is PublicationOutcome.VERIFIED
    if mode in {"wrong-purpose", "no-policy", "unverified-shared"}:
        p.storage.read_tree.assert_not_called()
    else:
        p.storage.read_tree.assert_called_once_with(SNAPSHOT.revision)


@pytest.fixture
def view(authority_ports):
    return review._load(authority_ports.authority)


@pytest.mark.parametrize("mode", ["no-entry", "no-basis", "wrong-target", "exact"])
def test_candidate_basis_pins_review_guard_to_literal_target(view, monkeypatch, mode):
    provider = view.authority.ports.candidate_verification
    edge = SimpleNamespace(target=review.HOSTED_DELIVERY.review)
    monkeypatch.setattr(
        review,
        "load_profile",
        Mock(
            return_value=SimpleNamespace(
                ordinary_edges=() if mode == "no-entry" else (edge,)
            )
        ),
    )
    candidate = SimpleNamespace(source=SOURCE, capture_manifest=MANIFEST)
    provider.basis.return_value = (
        None
        if mode == "no-basis"
        else SimpleNamespace(
            hosted=SimpleNamespace(
                repository=CODE.repository,
                target="wrong" if mode == "wrong-target" else TARGET,
                source=SOURCE,
                base=BASE,
            ),
            candidate=candidate,
            story=STORY,
            attempt="a1",
            generation=1,
            policy=POLICY,
        )
    )
    if mode == "exact":
        basis, code = review._basis(view)
        assert code == CODE
        assert basis is provider.basis.return_value
        guard = provider.basis.call_args.args[0]
        assert guard.snapshot == SNAPSHOT and guard.edge == edge
    else:
        with pytest.raises(
            ValueError,
            match="no Review entry|exact review candidate|match the committed target",
        ):
            review._basis(view)
        if mode == "no-entry":
            provider.basis.assert_not_called()


@pytest.mark.parametrize(
    "mode", ["scope-mismatch", "different-capsule", "exact-replay"]
)
def test_source_review_refuses_conflicting_verdict_or_capsule_write(
    view, monkeypatch, mode
):
    review_result = SimpleNamespace(
        record=SimpleNamespace(verdict="pass", record_id=RECORD_ID),
        record_bytes=b"retained review",
        retained_files={"response.md": b"response"},
    )
    identities = object()
    old = SimpleNamespace(
        record=b"other" if mode == "different-capsule" else b"retained review",
        files=dict(review_result.retained_files),
        identities=identities,
    )
    view.capsules[RECORD_ID] = (b"old", old)
    monkeypatch.setattr(review, "_load", lambda _: view)
    monkeypatch.setattr(review, "_basis", lambda _: (object(), CODE))
    monkeypatch.setattr(review, "_capture", lambda *_: (object(), b"capture"))
    monkeypatch.setattr(review, "_validate", Mock(return_value=review_result))
    apply = Mock()
    monkeypatch.setattr(review, "_apply", apply)
    evidence = review.SourceReviewInput(
        b"input", {}, identities, "changes" if mode == "scope-mismatch" else "pass"
    )
    if mode == "exact-replay":
        assert (
            review.record_source_review(view.authority, evidence).command.local
            is LocalOutcome.COMPLETED
        )
    else:
        with pytest.raises(
            review.SourceReviewRefusal,
            match="retained verdict disagree|different evidence",
        ):
            review.record_source_review(view.authority, evidence)
    apply.assert_not_called()


def with_evidence(
    view, *, clock="active", active=None, extra=None, verdict="pass", generation=1
):
    view.attempt.clock_mode = clock
    record = RECORDED.model_copy(update={"verdict": verdict, "generation": generation})
    events = [SimpleNamespace(payload=record, envelope=SimpleNamespace(sequence=2))]
    reviews = {RECORD_ID: record}
    capsules = {RECORD_ID: (b"retained", SimpleNamespace(record=b"review"))}
    if extra:
        reviews[extra.review_id] = extra
        events.append(
            SimpleNamespace(payload=extra, envelope=SimpleNamespace(sequence=3))
        )
        capsules[extra.review_id] = (b"later", object())
    active_events = (
        (SimpleNamespace(payload=active, envelope=SimpleNamespace(sequence=3)),)
        if active
        else ()
    )
    return replace(
        view,
        capsules=capsules,
        evidence=SimpleNamespace(
            reviews=reviews,
            effective_reviews={RECORD_ID: active} if active else {},
            facts={
                "core.review.recorded": events,
                "core.review.activated": active_events,
            },
        ),
    )


@pytest.mark.parametrize(
    "mode",
    [
        "clock-mismatch",
        "later-changes",
        "stale-activation",
        "missing-branch",
        "missing-ref",
        "missing-capsule",
        "active-matches",
        "verdict-blocked",
        "preferred-mismatch",
        "new-pass",
        "retry-refused",
    ],
)
def test_reconciliation_requires_current_independent_pass_to_stop_time(
    view, monkeypatch, mode
):
    active_modes = {
        "later-changes",
        "stale-activation",
        "missing-branch",
        "missing-ref",
        "missing-capsule",
        "active-matches",
    }
    active = ACTIVE if mode in active_modes else None
    clock = "review-stopped" if active or mode == "clock-mismatch" else "active"
    later = (
        RECORDED.model_copy(update={"review_id": "later", "verdict": "changes"})
        if mode == "later-changes"
        else None
    )
    generation = 2 if mode == "new-pass" else 1
    view = with_evidence(
        view,
        clock=clock,
        active=active,
        extra=later,
        verdict="changes" if mode == "verdict-blocked" else "pass",
        generation=generation,
    )
    if mode == "new-pass":
        view.attempt.generation = 3
    if mode == "missing-branch":
        view.binding.branch = None
    elif mode == "missing-ref":
        view.repo._run.return_value = SimpleNamespace(returncode=1, stdout=b"")
    elif mode == "missing-capsule":
        view.capsules.clear()
    basis = Mock(return_value=("basis", CODE))
    qualify = Mock(
        return_value=(view.evidence.reviews[RECORD_ID], ("proof",), None, ())
    )
    monkeypatch.setattr(review, "_basis", basis)
    monkeypatch.setattr(review, "_qualify_retained", qualify)
    monkeypatch.setattr(review, "_in_review", lambda _: True)
    monkeypatch.setattr(
        review, "last_review_exit", lambda *_: 4 if mode == "stale-activation" else 0
    )
    monkeypatch.setattr(
        review,
        "SourceReviewRecord",
        SimpleNamespace(model_validate_json=lambda _raw: SimpleNamespace(source=CODE)),
    )
    apply = Mock()
    monkeypatch.setattr(review, "_apply", apply)
    errors = {
        "clock-mismatch": "clock disagree",
        "missing-branch": "branch is unavailable",
        "missing-ref": "branch is unavailable",
        "missing-capsule": "no retained capsule",
    }
    if mode in errors:
        with pytest.raises(ValueError, match=errors[mode]):
            review._reconcile(view, None)
        apply.assert_not_called()
    else:
        preferred = "other" if mode == "preferred-mismatch" else None
        result = review._reconcile(view, preferred)
        if mode in {"later-changes", "stale-activation", "new-pass", "retry-refused"}:
            assert result is apply.return_value
            generated = apply.call_args.args[1](
                SimpleNamespace(
                    operation="operation", stamp="2026-12-06T10:01:00+00:00"
                )
            )
            expected = "core.review.invalidated" if active else "core.review.activated"
            assert generated[0][0] == expected
            assert generated[1][1].used_millis == 5
            if not active:
                witness = apply.call_args.kwargs["still_current"]
                if mode == "retry-refused":
                    basis.side_effect = review.ReviewUnavailable("candidate moved")
                    assert witness() is False
                else:
                    assert generated[0][1].reviewed_generation == 2
                    assert witness() is True
        else:
            assert result.command.local is LocalOutcome.COMPLETED
            apply.assert_not_called()
            expected = {
                "active-matches": "already effective",
                "verdict-blocked": "Changes requested",
                "preferred-mismatch": "No eligible",
            }[mode]
            assert expected in result.command.evidence[0]


@pytest.mark.parametrize(
    "mode",
    [
        "wrong-policy",
        "old-generation-mismatch",
        "recovery-undocumented",
        "capture-drift",
        "lost-execution",
        "expansion-open",
        "guard-denied",
        "qualifies",
    ],
)
def test_retained_review_rechecks_capture_and_replacement_authority(
    view, monkeypatch, mode
):
    reviewed_generation = 1
    view = with_evidence(view)
    capture = CaptureManifest(
        authority_store="planning",
        story=STORY,
        attempt="a1",
        binding="binding",
        generation=1,
        branch=BRANCH,
        source=SOURCE,
        policy=SOURCE,
        policy_digest=POLICY,
        declarations=(),
        output_roots=(),
        entries=(),
    )
    current = capture
    if mode in {"old-generation-mismatch", "recovery-undocumented"}:
        view.attempt.generation = 2
        view.attempt.activity_generations = (
            (1, "other" if mode == "old-generation-mismatch" else "binding"),
            (2, "replacement"),
        )
        current = capture.model_copy(update={"generation": 2, "binding": "replacement"})
    capsule = SimpleNamespace(
        record=b"retained",
        source_bytes=capture.content,
        execution_id="execution",
        execution_proof="old-proof",
        policy_digest="changed" if mode == "wrong-policy" else POLICY,
        files={},
        identities=object(),
        observation=None,
    )
    view.capsules[RECORD_ID] = (b"capsule", capsule)
    monkeypatch.setattr(
        review,
        "SourceReviewRecord",
        SimpleNamespace(
            model_validate_json=lambda _raw: SimpleNamespace(
                source=CODE, reviewer=SimpleNamespace(participant=object())
            )
        ),
    )
    execution = SimpleNamespace(execution_id="execution", proof="old-proof")
    current_execution = SimpleNamespace(execution_id="current", proof="new-proof")
    monkeypatch.setattr(
        review,
        "_capture",
        Mock(
            return_value=(
                current_execution,
                b"moved" if mode == "capture-drift" else current.content,
            )
        ),
    )
    monkeypatch.setattr(review, "prior_review_entry", lambda _: None)
    retained = Mock(return_value=() if mode == "lost-execution" else (execution,))
    monkeypatch.setattr(review, "_executions", retained)
    monkeypatch.setattr(review, "implementation_participants", Mock(return_value=None))
    validate = Mock(return_value=SimpleNamespace(record=SimpleNamespace(findings=())))
    monkeypatch.setattr(review, "_validate", validate)
    monkeypatch.setattr(review, "_findings", Mock(return_value=()))
    monkeypatch.setattr(review, "validate_outstanding", Mock())
    monkeypatch.setattr(
        review,
        "expansion_child",
        Mock(return_value=object() if mode == "expansion-open" else None),
    )
    monkeypatch.setattr(
        review,
        "candidate_guard",
        Mock(
            return_value=SimpleNamespace(
                status="fail" if mode == "guard-denied" else "pass",
                reason="check failed",
                code="refused",
            )
        ),
    )
    basis = VerificationBasis(
        story=STORY,
        attempt=view.attempt.started.attempt,
        generation=view.attempt.generation,
        candidate=ExecutionCandidate(source=SOURCE, capture_manifest=MANIFEST),
        policy=POLICY,
        source_proof="story-tagged",
        expansion_resolved=True,
    )
    message = {
        "wrong-policy": "different source or policy",
        "old-generation-mismatch": "unchanged-source recovery",
        "recovery-undocumented": "replacement implementation holders",
        "capture-drift": "capture or review source changed",
        "lost-execution": "execution no longer qualifies",
        "expansion-open": "expansion is unresolved",
        "guard-denied": "check failed",
    }.get(mode)
    if message:
        with pytest.raises(ValueError, match=message):
            review._qualify_retained(view, RECORD_ID, basis, CODE)
    else:
        recorded, proofs, admission, reads = review._qualify_retained(
            view, RECORD_ID, basis, CODE
        )
        assert admission is None
        assert reads == ()
        assert recorded == RECORDED
        assert proofs == ("proof", "new-proof")
        retained.assert_called_once_with(view, reviewed_generation, CODE)


def test_reconciliation_bounds_conflict_retries_and_reloads_exact_view(
    view, monkeypatch
):
    load = Mock(return_value=view)
    conflict = OperationResult(
        CommandResult(operation_id="retry", local=LocalOutcome.CONFLICT), SNAPSHOT
    )
    apply = Mock(return_value=conflict)
    monkeypatch.setattr(review, "_load", load)
    monkeypatch.setattr(review, "_reconcile", apply)
    assert review.reconcile_review(view.authority) is conflict
    assert load.call_count == apply.call_count == 3


@pytest.mark.parametrize(
    ("mode", "reason"),
    [
        ("ordinary-substitution", "cannot use an ordinary source proof"),
        ("missing-entry", "required from Review entry"),
        ("missing-reader", "composed-source-provider-unavailable"),
        ("missing-observation", "composed-source-provider-unavailable"),
        ("refused-by-reader", "upstream ownership changed"),
        ("changed-receipt", "changed since Review entry"),
        ("exact", None),
    ],
)
def test_composed_activation_requires_current_review_entry_source(
    view, monkeypatch, mode, reason
):
    basis = VerificationBasis(
        story=STORY,
        attempt="a1",
        generation=1,
        candidate=ExecutionCandidate(source=SOURCE, capture_manifest=MANIFEST),
        policy=POLICY,
        source_proof="story-tagged" if mode == "ordinary-substitution" else "composed",
        expansion_resolved=True,
    )
    target = SourceSnapshot(commit=BASE, tree="2" * 40)
    receipt = ComposedSourceReceipt(
        story=STORY,
        attempt=basis.attempt,
        generation=basis.generation,
        binding=view.binding.identity,
        attempt_source=target,
        branch=BRANCH,
        incarnation="current-incarnation",
        upstream=DeliveryTarget(repository=CODE.repository, ref=TARGET),
        upstream_incarnation=None,
        provisioned_base=BASE,
        upstream_source=target,
        candidate=SOURCE,
        deliveries=("3" * 64,),
        bootstrap=None,
        refresh=None,
    )
    call = object()
    observed = object()
    pin = ReadExpectation(path=".aitm/fixture/current.json", digest=POLICY)
    reader = Mock(return_value=None if mode == "missing-observation" else observed)
    decorated = replace(
        view.authority.ports,
        composed_source_observation=None if mode == "missing-reader" else reader,
    )
    view = replace(view, authority=replace(view.authority, ports=decorated))
    monkeypatch.setattr(review, "_review_guard_call", Mock(return_value=call))
    fresh = (
        receipt.model_copy(update={"incarnation": "other-incarnation"})
        if mode == "changed-receipt"
        else receipt
    )
    decision = (
        GuardDecision("blocked", "composed-source-stale", "upstream ownership changed")
        if mode == "refused-by-reader"
        else GuardDecision(
            "pass", "composed-source", reads=(pin,), composed_source=fresh
        )
    )
    evaluate = Mock(return_value=decision)
    monkeypatch.setattr(review, "evaluate_source_exit", evaluate)
    retained = None if mode == "missing-entry" else receipt

    if reason is None:
        assert review._current_composed_source(view, basis, retained) == (
            receipt,
            (pin,),
        )
    else:
        with pytest.raises(review.ReviewUnavailable, match=reason):
            review._current_composed_source(view, basis, retained)
    if mode in {"exact", "refused-by-reader", "changed-receipt"}:
        reader.assert_called_once_with(call)
        evaluate.assert_called_once_with(
            call,
            view.repo,
            view.binding,
            SOURCE,
            composed=observed,
            store=review.backend.return_value,
        )
    else:
        evaluate.assert_not_called()


@pytest.mark.parametrize(
    ("policy", "reviewer_session", "reviewer_family", "accepted"),
    [
        ("distinct-session", "impl", "same", False),
        ("distinct-session", "peer", "same", True),
        ("distinct-provider", "peer", "same", False),
        ("distinct-provider", "peer", "different", True),
    ],
)
def test_replacement_holder_review_obeys_documented_independence(
    view, policy, reviewer_session, reviewer_family, accepted
):
    view.policy.config.review.source.independence = policy
    implementer = Participant("fixture", "holder", "implementation-model")
    peer = Participant("fixture", "reviewer", "review-model")
    identities = IdentityMapping(
        "fixture identity evidence",
        (
            IdentityBinding(implementer, "impl", "same"),
            IdentityBinding(peer, reviewer_session, reviewer_family),
        ),
    )
    record = SimpleNamespace(reviewer=SimpleNamespace(participant=peer))
    assert review._independent(view, record, implementer, identities) is accepted
