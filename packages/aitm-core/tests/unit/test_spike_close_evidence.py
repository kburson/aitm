"""Closeout selects exact Spike archive authority and retained lineage."""

from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core import evidence, signoff
from aitm_core.delivery import record
from aitm_core.evidence import CloseEvidence, EvidenceRequirement
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.deliverable_validation import DeliverableValidationReceipt
from aitm_core.models.lifecycle import SigningAgent, WorkflowObservation
from aitm_core.reviews.activation import MissingReviewCapsule, ReviewUnavailable
from aitm_core.services import ServicePorts
from aitm_core.store.backend import OperationResult
from tests.unit.test_spike_archive_delivery import (
    CONTENT,
    DIGEST,
    PIN,
    POLICY,
    SNAPSHOT,
    SOURCE,
    ref_row,
)
from tests.unit.test_spike_archive_delivery import (
    archive_repo as archive_repo,
)
from tests.unit.test_spike_archive_delivery import (
    view as view,
)


@pytest.fixture
def close_context(view, monkeypatch):
    proof = record.archive_basis(view, "review").proof
    activated = view.evidence.effective_reviews["review"]
    activated = activated.model_copy(
        update={
            "attempt": "attempt",
            "generation": 2,
            "policy_digest": POLICY,
            "proof_refs": proof.review.proof_refs,
        }
    )
    guard = view.evidence.deliverable_review_entry
    guard.envelope.sequence = 2
    guard.payload = SimpleNamespace(deliverable=activated.deliverable)
    approval_row = SimpleNamespace(
        payload=activated,
        envelope=SimpleNamespace(
            id=proof.review.activation_event, sequence=4, policy_digest=POLICY
        ),
    )
    delivery = SimpleNamespace(
        payload=record._verified_fact(proof),
        envelope=SimpleNamespace(id="delivered", sequence=5, policy_digest=POLICY),
    )
    view.evidence.effective_reviews["review"] = activated
    view.evidence.reviews = {
        "review": SimpleNamespace(
            deliverable=activated.deliverable,
            verdict="pass",
            capsule_digest=proof.review.capsule_digest,
        )
    }
    view.evidence.facts.update(
        {
            "core.guard.evaluated": (guard,),
            "core.review.activated": (approval_row,),
            "core.delivery.verified": (delivery,),
        }
    )
    view.attempt.started = SimpleNamespace(attempt="attempt")
    view.attempt.generation = 2
    path = record.delivery_proof_path(view.story, proof.digest)
    retained = {path: proof.content, SOURCE.path: CONTENT}
    view.repo.read_blobs.side_effect = lambda _, paths: {
        name: retained.get(name) for name in paths
    }
    monkeypatch.setattr(evidence, "expansion_child", Mock(return_value=None))
    basis = evidence.inspect_close_evidence(view)
    assert basis.proof == proof
    return SimpleNamespace(
        view=view,
        basis=basis,
        proof=proof,
        path=path,
        retained=retained,
        row=delivery,
    )


@pytest.mark.parametrize(
    ("case", "requirement"),
    [
        ("exact", None),
        ("expansion", EvidenceRequirement.EXPANSION),
        ("wrong-current-generation", EvidenceRequirement.EFFECTIVE_REVIEW),
        ("missing-capsule", EvidenceRequirement.EFFECTIVE_REVIEW),
        ("duplicate", EvidenceRequirement.DELIVERY),
        ("no-activation-event", EvidenceRequirement.DELIVERY),
        ("no-receipt-digest", EvidenceRequirement.DELIVERY),
        ("old-event", EvidenceRequirement.DELIVERY),
        ("old-policy", EvidenceRequirement.DELIVERY),
        ("bad-receipt", EvidenceRequirement.DELIVERY),
        ("different-review", EvidenceRequirement.DELIVERY),
        ("same-bytes-moved", EvidenceRequirement.DELIVERY),
        ("missing-ref", EvidenceRequirement.DELIVERY),
        ("missing-managed-receipt", EvidenceRequirement.EFFECTIVE_REVIEW),
    ],
)
def test_spike_close_uses_review_and_archive_not_code_proof(
    close_context, case, requirement
):
    fixture = close_context
    view, row = fixture.view, fixture.row
    match case:
        case "expansion":
            evidence.expansion_child.return_value = 2
        case "wrong-current-generation":
            view.attempt.generation = 3
        case "missing-capsule":
            view.capsules.clear()
        case "duplicate":
            view.evidence.facts["core.delivery.verified"] = (row, row)
        case "no-activation-event":
            del view.evidence.facts["core.review.activated"]
        case "no-receipt-digest":
            row.payload = row.payload.model_copy(update={"receipt_digest": None})
        case "old-event":
            row.envelope.sequence = 1
        case "old-policy":
            row.envelope.policy_digest = "1" * 64
        case "bad-receipt":
            fixture.retained[fixture.path] = b"bytes changed"
        case "different-review":
            proof = fixture.proof.model_copy(
                update={
                    "review": fixture.proof.review.model_copy(
                        update={"review_id": "other"}
                    ),
                }
            )
            row.payload = record._verified_fact(proof)
            fixture.retained[record.delivery_proof_path(view.story, proof.digest)] = (
                proof.content
            )
        case "same-bytes-moved":
            view.repo.enumerated_refs.return_value = ref_row("c" * 40)
        case "missing-ref":
            view.repo.enumerated_refs.return_value = b""
        case "missing-managed-receipt":
            record.resolve_effective_deliverable_review_in_view.side_effect = (
                ReviewUnavailable("A declared check has no current effective proof.")
            )
    actual = evidence.inspect_close_evidence(view)
    assert actual.requirement == requirement
    if requirement is None:
        assert actual == fixture.basis
        assert actual.proof_refs == (
            "review-entry:guard",
            "review-activation:activation",
            "validation:validation",
            "delivery:delivered",
            fixture.path,
        )
    else:
        assert actual.proof is None


@pytest.fixture
def retro():
    return signoff.RetroInput(
        story=16,
        path=".aitm/stories/000/16/retro/close.md",
        content=b"# Signed retrospective\n",
        confidence=4,
        by=SigningAgent(kind="agent", session="author"),
    )


@pytest.mark.parametrize(
    ("case", "expected"),
    [
        ("exact", None),
        ("moved-ref", EvidenceRequirement.DELIVERY.value),
        ("changed-workspace-bytes", EvidenceRequirement.EFFECTIVE_REVIEW.value),
        ("missing-managed-custody", EvidenceRequirement.EFFECTIVE_REVIEW.value),
        ("changed-retro", "authored-retrospective-required"),
        ("missing-retro", "authored-retrospective-required"),
    ],
)
def test_spike_close_fences_drift_at_authorization(
    close_context, retro, monkeypatch, case, expected
):
    fixture = close_context
    authored = Mock(return_value=(retro.content, False))
    monkeypatch.setattr(signoff, "read_stable_workspace", authored)
    match case:
        case "moved-ref":
            fixture.view.repo.enumerated_refs.return_value = ref_row("c" * 40)
        case "changed-workspace-bytes" | "missing-managed-custody":
            record.resolve_effective_deliverable_review_in_view.side_effect = (
                ReviewUnavailable(case)
            )
        case "changed-retro":
            authored.return_value = (b"other request", False)
        case "missing-retro":
            authored.side_effect = FileNotFoundError
    assert (
        signoff._spike_write_requirement(fixture.view, fixture.basis, retro) == expected
    )


@pytest.fixture
def historical(close_context, retro, monkeypatch):
    fixture = close_context
    view = fixture.view
    lease = view.binding
    lease.identity, lease.session, lease.worktree = "binding", "author", "/fixture"
    lease.branch, lease.paths, lease.source = (
        None,
        (SimpleNamespace(path=SOURCE.path),),
        PIN,
    )
    install = view.authority.workspace.installation
    install.store = SimpleNamespace(store_uuid="store")
    holder = SimpleNamespace(
        payload=SimpleNamespace(
            binding="binding",
            session="author",
            worktree="/fixture",
            allowed_paths=(SOURCE.path,),
            branch=None,
        )
    )
    monkeypatch.setattr(
        signoff, "deliverable_holder_lineage", Mock(return_value=(holder,))
    )
    view.attempt.closed = True
    view.life.estimates = {}
    active = view.evidence.effective_reviews["review"]
    qualification = active.deliverable
    validation = DeliverableValidationReceipt(
        story=16,
        attempt="attempt",
        generation=2,
        binding="binding",
        policy_digest=POLICY,
        plan_digest="7" * 64,
        registration_event_id="register",
        deliverable_id="artifact",
        research_snapshot=PIN,
        path=SOURCE.path,
        raw_digest=DIGEST,
        canonical_digest=DIGEST,
        format_kind="utf8-text",
        format_result="pass",
        checks=(),
    )
    qualification.binding = "binding"
    qualification.research_snapshot = PIN
    qualification.validation_receipt = validation.reference
    view.capsules["review"][1].digest = fixture.proof.review.capsule_digest
    fixture.retained[validation.reference.path] = validation.content
    receipt = signoff.CloseReceipt(
        operation="close",
        story=16,
        attempt="attempt",
        generation=2,
        policy=POLICY,
        workflow=WorkflowObservation(
            workflow_id="project",
            revision=POLICY,
            state_id="closed",
            label="Closed",
            terminal=True,
        ),
        disposition="delivered",
        retro=retro.path,
        retro_digest=retro.digest,
        confidence=retro.confidence,
        author=retro.by,
        delivery_digest=fixture.proof.digest,
        proof_refs=signoff._close_references(
            view,
            fixture.basis.proof_refs,
            retro.path,
            retro.digest,
            signoff._close_path(16, "close"),
        ),
    )
    return fixture, receipt, holder, validation.reference.path


@pytest.mark.parametrize(
    "case",
    [
        "exact",
        "missing-holder",
        "alias-holder",
        "duplicate-delivery",
        "missing-proof",
        "invalid-ref",
        "early-close",
        "missing-activation",
        "wrong-capsule",
        "wrong-entry",
        "changed-causes",
        "missing-artifact",
        "bad-validation",
    ],
)
def test_spike_terminal_replay_checks_historical_archive_receipt(historical, case):
    fixture, receipt, holder, validation_path = historical
    view = fixture.view
    sequence = 6
    match case:
        case "missing-holder":
            signoff.deliverable_holder_lineage.return_value = None
        case "alias-holder":
            holder.payload.worktree = "/other"
        case "duplicate-delivery":
            view.evidence.facts["core.delivery.verified"] = (fixture.row, fixture.row)
        case "missing-proof":
            fixture.retained[fixture.path] = None
        case "invalid-ref":
            view.repo.ref = view.life.delivery_target.ref
        case "early-close":
            sequence = 5
        case "missing-activation":
            del view.evidence.facts["core.review.activated"]
        case "wrong-capsule":
            view.capsules["review"][1].digest = "1" * 64
        case "wrong-entry":
            view.evidence.deliverable_review_entry.payload.deliverable = None
        case "changed-causes":
            receipt = receipt.model_copy(update={"proof_refs": ("other",)})
        case "missing-artifact":
            fixture.retained[SOURCE.path] = None
        case "bad-validation":
            fixture.retained[validation_path] = b"corrupt"
    view.repo._run.reset_mock()
    if case == "exact":
        assert signoff._historical_archive(view, receipt, sequence) == DIGEST
    else:
        with pytest.raises(signoff.SignoffRefused):
            signoff._historical_archive(view, receipt, sequence)
    view.repo._run.assert_not_called()


@pytest.mark.parametrize("terminal", [False, True])
def test_close_missing_capsule_distinguishes_live_basis_from_history(
    view, retro, monkeypatch, terminal
):
    view.authority.story = retro.story
    view.authority.session = retro.by.session
    monkeypatch.setattr(
        signoff, "_load", Mock(side_effect=MissingReviewCapsule(terminal=terminal))
    )
    with pytest.raises(signoff.SignoffRefused if terminal else ReviewUnavailable):
        signoff.signoff(view.authority, retro)


@pytest.mark.parametrize(
    "case",
    [
        "superseded",
        "no-new-proof",
        "pending",
        "raced-fence",
        "raced-unavailable",
        "exhausted",
        "other-state",
        "already-delivered",
    ],
)
def test_spike_reconcile_distinguishes_unavailable_and_superseded(
    close_context, monkeypatch, case
):
    view = close_context.view
    missing = CloseEvidence(requirement=EvidenceRequirement.EFFECTIVE_REVIEW)
    refresh = Mock(return_value=view)
    monkeypatch.setattr(evidence, "_load", refresh)
    inspect = Mock(return_value=missing)
    monkeypatch.setattr(evidence, "inspect_spike_close_evidence", inspect)
    mutation = OperationResult(
        CommandResult(operation_id="invalidation", local=LocalOutcome.COMPLETED),
        replace(SNAPSHOT, revision="9" * 40),
    )
    conflict = OperationResult(
        CommandResult(operation_id="cas", local=LocalOutcome.CONFLICT), SNAPSHOT
    )
    run = Mock(return_value=mutation)
    monkeypatch.setattr(evidence, "_reconcile", run)
    if case != "already-delivered":
        view.evidence.facts.pop("core.delivery.verified")
    match case:
        case "no-new-proof":
            run.return_value = replace(mutation, snapshot=SNAPSHOT)
        case "pending":
            mutation = replace(
                mutation,
                command=mutation.command.model_copy(
                    update={"publication": PublicationOutcome.PENDING}
                ),
            )
            run.return_value = mutation
        case "raced-fence":

            def add_fence(*_):
                view.evidence.facts["core.delivery.verified"] = (close_context.row,)
                return conflict

            run.side_effect = add_fence
        case "raced-unavailable":
            run.side_effect = [
                conflict,
                ReviewUnavailable("Current validation unavailable."),
            ]
        case "exhausted":
            run.return_value = conflict
        case "other-state":
            view.life.workflow_state.state_id = "test"
    if case == "raced-unavailable":
        with pytest.raises(ReviewUnavailable):
            evidence.reconcile_evidence(view.authority)
        assert run.call_count == 2
    else:
        result = evidence.reconcile_evidence(view.authority)
        assert result.spike
        assert result.evidence == missing
        if case in {"superseded", "pending"}:
            assert result.activation is mutation
        elif case == "exhausted":
            assert run.call_count == 3 and result.activation is conflict
        else:
            assert result.activation is None
        if case in {"other-state", "already-delivered"}:
            run.assert_not_called()


@pytest.mark.parametrize("has_requirement", [False, True])
def test_installed_spike_reconcile_reports_real_invalidation_id(
    close_context, monkeypatch, has_requirement
):
    from aitm_core.cli import evidence as cli

    view = close_context.view
    monkeypatch.setattr(cli, "Repository", Mock())
    monkeypatch.setattr(cli, "Workspace", Mock(return_value=view.authority.workspace))
    monkeypatch.setattr(
        cli,
        "_active_installation",
        Mock(return_value=(view.authority.workspace.installation, None)),
    )
    command = CommandResult(
        operation_id="invalidation",
        local=LocalOutcome.COMPLETED,
        publication=PublicationOutcome.VERIFIED,
        evidence=("clock-resumed",),
    )
    basis = (
        CloseEvidence(requirement=EvidenceRequirement.EFFECTIVE_REVIEW)
        if has_requirement
        else close_context.basis
    )
    monkeypatch.setattr(
        cli,
        "reconcile_evidence",
        Mock(
            return_value=evidence.EvidenceResult(
                basis,
                OperationResult(command, view.snapshot),
                spike=True,
            )
        ),
    )
    result = cli.handle(
        ("evidence", "reconcile"),
        (
            "--story",
            "16",
            "--binding",
            "binding",
            "--generation",
            "2",
            "--session",
            "author",
        ),
        ports=ServicePorts(),
    )
    assert result.operation_id == command.operation_id
    assert result.publication == command.publication
    assert result.pending == (
        (EvidenceRequirement.EFFECTIVE_REVIEW.value,) if has_requirement else ()
    )


@pytest.mark.parametrize(
    "case", ["exact", "drift", "stale-custody", "advisory-fence", "advisory-unverified"]
)
def test_signoff_transaction_fences_the_actual_spike_close_batch(
    historical, retro, monkeypatch, case
):
    from aitm_core.models.operations import EventAppend
    from aitm_core.store.workspace import BindingConflict

    fixture, receipt, _, _ = historical
    view = fixture.view
    destination = receipt.workflow
    workflow = destination.model_copy(update={"state_id": "review", "terminal": False})
    view.life.workflow_state = workflow
    view.attempt.closed = False
    view.attempt.executions = {}
    view.policy.config = SimpleNamespace(
        enforcement=SimpleNamespace(
            mode="advisory" if case.startswith("advisory") else "enforce"
        )
    )
    view.state = SimpleNamespace(domains={})
    profile = SimpleNamespace(
        id=destination.workflow_id,
        source=SimpleNamespace(digest=POLICY),
        states=(SimpleNamespace(id=destination.state_id, action=()),),
    )
    monkeypatch.setattr(
        signoff,
        "_workflow",
        Mock(
            return_value=(
                profile,
                SimpleNamespace(source="review", target=destination.state_id),
                destination,
            )
        ),
    )
    monkeypatch.setattr(signoff, "_guards", Mock(return_value=()))
    monkeypatch.setattr(signoff, "engagement", Mock(return_value=None))
    monkeypatch.setattr(signoff, "_stop_rows", Mock(return_value=()))
    monkeypatch.setattr(signoff, "_related", Mock(return_value=(None, (), ())))
    monkeypatch.setattr(signoff, "load_extensions", Mock())
    append = Mock(return_value=EventAppend(story=16, records=(b"test",)))
    monkeypatch.setattr(signoff, "_append", append)
    basis = fixture.basis
    if case.startswith("advisory"):
        retro = retro.model_copy(update={"advisory_unverified": True})
        basis = CloseEvidence(requirement=EvidenceRequirement.DELIVERY)
    if case == "advisory-unverified":
        view.evidence.facts.pop("core.delivery.verified")
    monkeypatch.setattr(signoff, "inspect_close_evidence", Mock(return_value=basis))
    monkeypatch.setattr(
        signoff, "inspect_spike_close_evidence", Mock(return_value=basis)
    )
    monkeypatch.setattr(
        signoff, "read_stable_workspace", Mock(return_value=(retro.content, False))
    )
    written = []

    def mutate(install, op, expected, *, ports):
        if case == "drift":
            signoff.inspect_spike_close_evidence.return_value = CloseEvidence(
                requirement=EvidenceRequirement.EFFECTIVE_REVIEW
            )
        elif case == "stale-custody":
            view.authority.require.side_effect = BindingConflict("Stale lease")
        decision = ports.write_authorization(op.owner, op.change)
        if decision.allowed:
            written.append(op)
        return OperationResult(
            CommandResult(
                operation_id=op.operation_id,
                local=LocalOutcome.COMPLETED
                if decision.allowed
                else LocalOutcome.REFUSED,
            ),
            expected,
            authorization=decision,
        )

    monkeypatch.setattr(signoff, "mutate", mutate)
    result, _ = signoff._sign(view, retro, "close")
    if case in {"exact", "advisory-unverified"}:
        (operation,) = written
        assert result.command.local == LocalOutcome.COMPLETED
        proposal = signoff.CloseReceipt.model_validate_json(operation.intent.payload)
        assert proposal.disposition == (
            "delivered" if case == "exact" else "unverified"
        )
        assert (proposal.delivery_digest is None) == (case == "advisory-unverified")
    else:
        assert not written
        assert result.command.local == (
            LocalOutcome.REFUSED
            if case == "stale-custody"
            else LocalOutcome.UNAVAILABLE
        )


def test_historical_planning_archive_needs_verified_origin(historical, monkeypatch):
    from aitm_core.delivery import planning

    fixture, receipt, _, _ = historical
    view = fixture.view
    refs = (*fixture.proof.proof_refs, "archive-context-sha256:" + "b" * 64)
    refs = (planning.VARIANT, *refs[1:])
    proof = fixture.proof.model_copy(update={"proof_refs": refs})
    path = record.delivery_proof_path(view.story, proof.digest)
    fixture.retained[path] = proof.content
    fixture.row.payload = record._verified_fact(proof)
    causes = evidence.archive_close_references(
        "guard", "activation", "validation", "delivered", path
    )
    receipt = receipt.model_copy(
        update={
            "delivery_digest": proof.digest,
            "proof_refs": signoff._close_references(
                view,
                causes,
                receipt.retro,
                receipt.retro_digest,
                signoff._close_path(16, "close"),
            ),
        }
    )
    assert (
        record.read_archive_delivery_proof(
            view.repo, proof.content, fixture.row.payload
        )
        is None
    )
    monkeypatch.setattr(planning, "matches_installation", Mock(return_value=True))
    monkeypatch.setattr(planning, "eligible", Mock(side_effect=AssertionError))
    observe = Mock(return_value=SimpleNamespace(proof_refs=refs))
    monkeypatch.setattr(planning, "observe", observe)
    assert signoff._historical_archive(view, receipt, 6) == DIGEST
    observe.assert_called_once_with(view, proof.review)
    observe.return_value.proof_refs = (*refs[:-1], "archive-context-sha256:" + "a" * 64)
    with pytest.raises(signoff.SignoffRefused):
        signoff._historical_archive(view, receipt, 6)
