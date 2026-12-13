"""Exact ordinary local completion and its configured phase."""

from json import dumps
from types import SimpleNamespace as NS
from unittest.mock import Mock

import pytest

from aitm_core import evidence
from aitm_core.delivery.record import _verified_fact
from aitm_core.machine import completion_guards
from aitm_core.machine.guards import GuardCall
from aitm_core.machine.obligations import HOSTED_DELIVERY as CONTRACT
from aitm_core.machine.profile import WorkflowProfile
from aitm_core.models.attempts import ExecutionCandidate, SourceSnapshot
from aitm_core.models.common import LocalOutcome
from aitm_core.models.evidence import LocalDeliveryPhaseUse
from aitm_core.models.operations import ReadExpectation
from aitm_core.store.objects import GitCommandError
from tests.unit.test_c08_preflight import prepared as prepared
from tests.unit.test_c39 import archive as archive
from tests.unit.test_c91 import document
from tests.unit.test_close_evidence_authority import git_delivery as git_delivery
from tests.unit.test_close_evidence_authority import (
    retained_closeout as retained_closeout,
)
from tests.unit.test_local_candidate import witness


@pytest.mark.parametrize("defect", [None, "entry-prepare", "final-prepare", "wrong-op"])
def test_local_housekeeping_requires_the_immediate_preparation_free_finalization(
    defect,
):
    raw = document(housekeeping=True)
    raw["edges"].append({"from": "review", "to": "housekeeping"})
    if defect == "entry-prepare":
        raw["edges"][-1]["prepare"] = ["core.dev.prepare-binding"]
    if defect == "final-prepare":
        raw["edges"][-2]["prepare"] = ["core.dev.prepare-binding"]
    if defect == "wrong-op":
        raw["edges"][-2]["operation"] = "core.unrelated.operation"
    profile = WorkflowProfile.model_validate_json(dumps(raw))
    edge = next(
        edge for edge in profile.ordinary_edges if edge.source == CONTRACT.review
    )
    assert completion_guards.local_completion_phase(profile, edge) == (defect is None)


@pytest.fixture
def local_close(retained_closeout, monkeypatch):
    view, managed, manifest, proof = retained_closeout
    proof = proof.model_copy(
        update={
            "proof_refs": (
                f"git-reflog:{proof.target.ref}:{proof.previous_target}:{proof.result.commit}",
            ),
        }
    )
    source = proof.review.reviewed.model_copy(
        update={"input_manifest": manifest.digest}
    )
    proof = proof.model_copy(
        update={"review": proof.review.model_copy(update={"reviewed": source})}
    )
    monkeypatch.setattr(
        evidence,
        "SourceReviewRecord",
        NS(model_validate_json=lambda _: NS(source=source)),
    )
    (activation,) = view.evidence.effective_reviews.values()
    (delivery,) = view.evidence.facts["core.delivery.verified"]
    delivery.payload = _verified_fact(proof)
    view.authority = NS(workspace=NS(installation=object()))
    view.attempt.binding = "binding"
    managed.execution_id = "1" * 64
    view.binding.branch = "refs/heads/author"
    view.policy.workflow.digest = "d" * 64
    view.repo.scoped_tree_path_names = lambda *_: ()
    view.repo.has_regular_blob = Mock(return_value=True)
    view.repo.read_blobs = Mock(
        side_effect=lambda _, paths: dict.fromkeys(paths, proof.content)
    )
    local = witness().model_copy(
        update={
            "attempt": view.attempt.started.attempt,
            "generation": view.attempt.generation,
            "repository": proof.target.repository,
            "target": proof.target.ref,
            "target_base": SourceSnapshot(commit=proof.previous_target, tree="b" * 40),
            "policy_digest": view.policy.source.digest,
            "candidate": ExecutionCandidate(
                source=proof.result, capture_manifest=manifest.digest
            ),
        }
    )
    activation.local_candidate_admission = local
    prior = NS(
        envelope=NS(id="required-entry", sequence=3),
        payload=NS(local_candidate_admission=local, slot="onEnter"),
    )
    replay = NS(
        execution=managed,
        raw_manifest=manifest.content,
        marker=NS(id="managed-effective"),
        record_read=ReadExpectation(path=".aitm/operations/managed", digest="0" * 64),
    )
    monkeypatch.setattr(evidence, "prior_review_entry", lambda *_: prior)
    monkeypatch.setattr(evidence, "local_code", lambda *_: True)
    monkeypatch.setattr(evidence, "read_local_effectiveness", Mock(return_value=replay))
    monkeypatch.setattr(
        evidence,
        "_retained_local_delivery",
        Mock(
            return_value=ReadExpectation(
                path=".aitm/operations/observe", digest="a" * 64
            )
        ),
    )
    monkeypatch.setattr(evidence, "retained_local_phase", Mock(return_value=None))
    monkeypatch.setattr(evidence, "_observe_local_close", Mock())
    return view, proof, prior, activation, delivery, replay


@pytest.mark.parametrize(
    ("condition", "outcome"),
    [
        ("exact", LocalOutcome.COMPLETED),
        ("phase", LocalOutcome.COMPLETED),
        ("no effectiveness", LocalOutcome.UNAVAILABLE),
        ("missing receipt", LocalOutcome.UNAVAILABLE),
        ("legacy receipt", LocalOutcome.UNAVAILABLE),
        ("invalid regular file", LocalOutcome.UNAVAILABLE),
        ("hosted guard", LocalOutcome.REFUSED),
        ("wrong execution", LocalOutcome.REFUSED),
        ("duplicate", LocalOutcome.REFUSED),
        ("stale result", LocalOutcome.REFUSED),
        ("changed bytes", LocalOutcome.REFUSED),
        ("foreign review", LocalOutcome.REFUSED),
        ("managed receipt", LocalOutcome.REFUSED),
    ],
)
def test_local_close_joins_exact_frozen_and_literal_proof(
    local_close, condition, outcome
):
    view, proof, prior, activation, delivery, replay = local_close
    if condition == "phase":
        evidence.retained_local_phase.return_value = (
            NS(id="phase-guard"),
            replay.record_read,
        )
    elif condition == "no effectiveness":
        evidence.read_local_effectiveness.return_value = None
    elif condition == "missing receipt":
        view.repo.read_blobs.side_effect = lambda _, paths: dict.fromkeys(paths)
    elif condition == "legacy receipt":
        delivery.payload = delivery.payload.model_copy(update={"receipt_digest": None})
    elif condition == "invalid regular file":
        view.repo.has_regular_blob.return_value = False
    elif condition == "hosted guard":
        prior.payload.local_candidate_admission = None
    elif condition == "wrong execution":
        replay.execution = object()
    elif condition == "duplicate":
        view.evidence.facts["core.delivery.verified"] += (delivery,)
    elif condition == "stale result":
        delivery.envelope.sequence = 1
    elif condition == "changed bytes":
        view.repo.read_blobs.side_effect = lambda _, paths: dict.fromkeys(
            paths, b"changed"
        )
    elif condition in {"foreign review", "managed receipt"}:
        replacement = (
            proof.model_copy(update={"authority": "managed-git"})
            if condition == "managed receipt"
            else proof.model_copy(
                update={
                    "review": proof.review.model_copy(update={"review_id": "other"}),
                }
            )
        )
        delivery.payload = _verified_fact(replacement)
        view.repo.read_blobs.side_effect = lambda _, paths: dict.fromkeys(
            paths, replacement.content
        )
    if outcome == LocalOutcome.REFUSED:
        with pytest.raises(evidence.LocalCompletionHold) as error:
            evidence.inspect_close_evidence(view)
        assert error.value.outcome == outcome
    else:
        bound = evidence.inspect_close_evidence(view)
        if outcome == LocalOutcome.COMPLETED:
            assert bound.proof == proof
            assert bound.local_phase_use == LocalDeliveryPhaseUse(
                delivery_event=delivery.envelope.id,
                receipt_digest=proof.digest,
            )
            assert "local-verification:managed-effective" in bound.proof_refs
            assert ("local-delivery-phase:phase-guard" in bound.proof_refs) == (
                condition == "phase"
            )
        else:
            assert bound.proof is None and bound.requirement is not None
    if condition in {"exact", "phase"}:
        evidence.read_local_effectiveness.assert_called_once_with(
            view.authority.workspace.installation,
            snapshot=view.snapshot,
            state=view.state,
            admitted=activation.local_candidate_admission,
            before_sequence=3,
        )


@pytest.mark.parametrize(
    ("condition", "expected"),
    [
        ("exact", None),
        ("historical", None),
        ("advanced", "local-delivery-result-advanced"),
        ("different literal", "verified-delivery-required"),
        ("source movement", "review-admission-candidate-mismatch"),
        ("missing ref", "verified-delivery-required"),
        ("observer pending", "verified-delivery-required"),
        ("observer refusal", "verified-delivery-required"),
        ("alternate changed workflow", "local-delivery-policy-changed"),
        ("alternate regular unchanged", None),
    ],
)
def test_fresh_result_and_historical_replay_have_distinct_git_requirements(
    retained_closeout,
    monkeypatch,
    condition,
    expected,
):
    view, _, _, proof = retained_closeout
    branch, ref = "refs/heads/author", proof.target.ref
    default = (
        "refs/heads/separate-default" if condition.startswith("alternate") else ref
    )
    view.authority = NS(
        workspace=NS(installation=NS(store=NS(code_default_ref=default)))
    )
    view.policy.source.path, view.policy.source.content = ".aitm.toml", b"config"
    view.policy.workflow.path, view.policy.workflow.content = (
        "workflow.toml",
        b"workflow",
    )
    view.binding.branch = branch
    view.repo = Mock()
    view.repo.require_direct_ref.side_effect = {
        default: "9" * 40,
        ref: proof.result.commit,
        branch: proof.review.reviewed.head,
    }.__getitem__
    view.repo.has_regular_blob.return_value = True
    view.repo.read_tree.return_value = NS(tree="code-policy-tree")
    view.repo.read_blobs.return_value = {
        view.policy.source.path: view.policy.source.content,
        view.policy.workflow.path: b"changed workflow"
        if condition == "alternate changed workflow"
        else view.policy.workflow.content,
    }
    view.repo.read_head.return_value = proof.review.reviewed.head
    view.repo.commit_tree_oid.return_value = proof.review.reviewed.tree
    historical = condition == "historical"
    if condition in {"advanced", "different literal"}:
        view.repo.require_direct_ref.side_effect = None
        view.repo.require_direct_ref.return_value = "7" * 40
        view.repo.is_ancestor.return_value = condition == "advanced"
    elif condition == "source movement":
        view.repo.read_head.return_value = "7" * 40
    elif condition == "missing ref":
        view.repo.require_direct_ref.side_effect = GitCommandError(
            "show-ref", b"missing"
        )
    observe = Mock(return_value=NS(proof=proof, status="verified"))
    verify = Mock(return_value=observe.return_value)
    if condition.startswith("observer"):
        observe.return_value = NS(
            proof=None,
            status="unavailable" if condition.endswith("pending") else "refused",
        )
    monkeypatch.setattr(evidence, "observe_delivery", observe)
    monkeypatch.setattr(evidence, "verify_integration", verify)
    if expected is None:
        evidence._observe_local_close(view, proof, historical=historical)
    else:
        with pytest.raises(evidence.LocalCompletionHold, match=expected):
            evidence._observe_local_close(view, proof, historical=historical)
    if historical:
        verify.assert_called_once()
        view.repo.require_direct_ref.assert_not_called()
        observe.assert_not_called()


@pytest.mark.parametrize(
    "condition",
    [
        "exact",
        "signing",
        "unknown-guard-version",
        "no-holder",
        "different-story",
        "advanced",
        "contradiction",
        "io",
        "unavailable",
    ],
)
def test_promote_and_explain_read_only_delivery_guard(monkeypatch, condition):
    profile = WorkflowProfile.model_validate(document(housekeeping=True))
    edge = next(
        edge for edge in profile.ordinary_edges if edge.source == CONTRACT.review
    )
    story = NS(story_id=16)
    call = GuardCall(
        CONTRACT.delivered_guard,
        2 if condition == "unknown-guard-version" else 1,
        "onEnter",
        object(),
        story,
        edge,
        {},
        "a" * 64,
    )
    binding = NS(identity="binding", generation=2, session="author")
    if condition == "no-holder":
        binding = None
    loaded = NS(
        snapshot=call.snapshot,
        life=story if condition != "different-story" else object(),
    )
    read = ReadExpectation(path="original", digest="c" * 64)
    basis = evidence.CloseEvidence(
        reads=(read,),
        local_phase_use=LocalDeliveryPhaseUse(
            delivery_event="observed", receipt_digest="a" * 64
        ),
    )
    effect = Mock(return_value=basis)
    if condition == "advanced":
        effect.side_effect = evidence.LocalCompletionHold(
            "local-delivery-result-advanced"
        )
    elif condition == "contradiction":
        effect.side_effect = evidence.LocalCompletionHold(
            "different-proof", refused=True
        )
    elif condition == "io":
        effect.side_effect = OSError("unavailable")
    elif condition == "unavailable":
        effect.return_value = evidence.CloseEvidence(
            requirement=evidence.EvidenceRequirement.DELIVERY
        )
    monkeypatch.setattr(evidence, "_load", Mock(return_value=loaded))
    monkeypatch.setattr(evidence, "inspect_close_evidence", effect)
    answer = evidence.local_delivery_guard(
        call, object(), binding, object(), profile, signing=condition == "signing"
    )
    assert answer.status == {
        "exact": "pass",
        "contradiction": "blocked",
        "unknown-guard-version": "blocked",
    }.get(condition, "unavailable")
    if condition == "unknown-guard-version":
        assert answer.code == "local-delivery-phase-unqualified"
        effect.assert_not_called()
    elif condition == "signing":
        assert answer.code == "authored-retrospective-required"
        assert answer.reads == (read,)
        assert answer.local_delivery_phase is None
    elif condition == "advanced":
        assert answer.code == "local-delivery-result-advanced"
    elif condition == "exact":
        assert (answer.reads, answer.local_delivery_phase) == (
            basis.reads,
            basis.local_phase_use,
        )


@pytest.mark.parametrize(
    "condition", ["exact", "absent", "unauthorized", "substituted-request"]
)
def test_c39_operation_origins_are_readback_authenticated(retained_closeout, condition):
    from hashlib import sha256

    from aitm_core.delivery.record import delivery_proof_path
    from aitm_core.models.common import CommandResult
    from aitm_core.models.events import EventActor
    from aitm_core.models.operations import (
        AuthorityOrigin,
        BlobWrite,
        EventAppend,
        FinalizationIntent,
        Operation,
        OperationCategory,
        OperationOwner,
        RelatedWriteSet,
        WriteAuthorization,
        story_event_path,
    )
    from aitm_core.store.git_backend import _Record, _record_path

    view, _, _, proof = retained_closeout
    event = NS(
        operation_id="observe",
        raw_record=b"exact-delivery-event\n",
        policy_digest=proof.review.policy_digest,
        actor=EventActor(kind="tool", harness="aitm-cli", session="author"),
    )
    owner = OperationOwner(actor=event.actor, binding="binding", generation=2)
    view.authority = NS(owner=owner)
    journal, path = story_event_path(view.story), _record_path(event.operation_id)
    capsule = ReadExpectation(
        path="review-capsule", digest=sha256(b"capsule").hexdigest()
    )
    receipt = delivery_proof_path(view.story, proof.digest)
    reads = (
        ReadExpectation(path=journal, digest=sha256(b"base\n").hexdigest()),
        capsule,
        ReadExpectation(path=receipt, digest=None),
    )
    op = Operation(
        operation_id=event.operation_id,
        owner=owner,
        policy_digest=event.policy_digest,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind="delivery.observe",
            version=1,
            related_preconditions=reads,
            payload=proof.content,
        ),
        change=RelatedWriteSet(
            read_set=reads,
            writes=(BlobWrite(path=receipt, content=proof.content),),
            events=(EventAppend(story=view.story, records=(b"exact-delivery-event",)),),
        ),
    )
    record = _Record(
        request_digest="f" * 64
        if condition == "substituted-request"
        else op.request_digest,
        base="parent",
        command=CommandResult(
            operation_id=event.operation_id, local=LocalOutcome.COMPLETED
        ),
        reason=None,
        guards=(),
        preflight=None,
        authorization=WriteAuthorization(
            allowed=condition != "unauthorized", origin=AuthorityOrigin.REGISTERED
        ),
    )
    data = record.model_dump_json().encode()
    view.repo = Mock()
    view.snapshot = NS(tree="current", revision="current")
    view.repo.read_tree.return_value = NS(tree="parent", revision="parent")
    view.repo.record_origin.return_value = NS(tree="origin", revision="origin")
    view.repo.parent.return_value = "parent"
    view.repo.is_ancestor.return_value = True
    view.repo.has_regular_blob.return_value = True
    tree = {
        "current": {path: data if condition != "absent" else None},
        "parent": {journal: b"base\n", capsule.path: b"capsule"},
        "origin": {journal: b"base\nexact-delivery-event\n", receipt: proof.content},
    }
    view.repo.read_blobs.side_effect = lambda tree_id, paths: {
        name: tree[tree_id].get(name) for name in paths
    }
    read_pins = (capsule, ReadExpectation(path=receipt, digest=proof.digest))
    if condition == "exact":
        assert evidence._retained_local_delivery(
            view, proof, event, read_pins
        ) == ReadExpectation(path=path, digest=sha256(data).hexdigest())
    else:
        with pytest.raises(evidence.LocalCompletionHold) as fault:
            evidence._retained_local_delivery(view, proof, event, read_pins)
        assert fault.value.outcome == (
            LocalOutcome.UNAVAILABLE if condition == "absent" else LocalOutcome.REFUSED
        )


@pytest.mark.parametrize(
    "case",
    [
        "exact",
        "missing activation",
        "changed config",
        "changed workflow",
        "no proof",
        "lost evidence",
    ],
)
def test_historical_close_rechecks_frozen_proof_without_current_target(
    monkeypatch,
    case,
):
    from hashlib import sha256

    from aitm_core import events, signoff
    from aitm_core.config import CommittedFile, PolicySnapshot
    from aitm_core.models.config import CommittedConfig
    from aitm_core.rules import trips

    config, workflow = b"mode = 'frozen'\n", b"frozen workflow\n"
    config_path, workflow_path = ".aitm.toml", "workflow.toml"
    admitted = witness()
    policy = PolicySnapshot(
        "old",
        "old-tree",
        CommittedFile(config_path, b"current"),
        CommittedFile(workflow_path, b"current"),
        None,
        None,
        None,
    )
    basis_refs = ("local-verification:verified", "delivery:observed")
    receipt = NS(
        story=16,
        operation="original",
        retro="retro.md",
        retro_digest="c" * 64,
        attempt=admitted.attempt,
        generation=admitted.generation,
        policy=sha256(config).hexdigest(),
        workflow=NS(revision=sha256(workflow).hexdigest()),
        proof_refs=(
            *basis_refs,
            f"retro:retro.md:{'c' * 64}",
            signoff._close_path(16, "original"),
        ),
        delivery_digest="d" * 64,
    )
    accepted = NS(
        local_candidate_admission=admitted,
        attempt=admitted.attempt,
        generation=admitted.generation,
    )
    state = NS(
        domains={
            "lifecycle": NS(estimates={}),
            "evidence": NS(
                effective_reviews={"review": accepted}
                if case != "missing activation"
                else {}
            ),
        }
    )
    monkeypatch.setattr(signoff, "validate_envelope", lambda _: NS(sequence=1))
    monkeypatch.setattr(events, "fold", lambda *_: state)
    monkeypatch.setattr(trips, "current_attempt", lambda _: object())
    monkeypatch.setattr(
        CommittedConfig, "model_validate", lambda _: NS(workflow=NS(file=workflow_path))
    )
    repo = Mock()
    blobs = {
        config_path: b"changed config" if case == "changed config" else config,
        workflow_path: b"changed workflow" if case == "changed workflow" else workflow,
    }
    repo.read_blobs.side_effect = lambda _, paths: {path: blobs[path] for path in paths}
    view_type = __import__("aitm_core.reviews.activation", fromlist=["_View"])._View
    root = NS(repo=repo)
    authority = NS(story=16, workspace=root)
    view = view_type(
        authority,
        policy,
        NS(tree="present"),
        None,
        state,
        state.domains["lifecycle"],
        None,
        None,
        b"original history\n",
        {},
        None,
        None,
    )
    basis = evidence.CloseEvidence(
        proof=None if case == "no proof" else NS(digest=receipt.delivery_digest),
        proof_refs=basis_refs,
        local_phase_use=LocalDeliveryPhaseUse(
            delivery_event="observed", receipt_digest=receipt.delivery_digest
        ),
    )
    checked = Mock(return_value=basis)
    if case == "lost evidence":
        checked.side_effect = evidence.LocalCompletionHold(
            "managed-verification-rerun-required"
        )
    monkeypatch.setattr(signoff, "inspect_close_evidence", checked)
    if case == "exact":
        signoff._historical_local(view, receipt, 2)
        passed = checked.call_args.args[0]
        assert (
            passed.policy.source.content == config
            and passed.policy.workflow.content == workflow
        )
        assert checked.call_args.kwargs == {"historical": True}
    else:
        with pytest.raises(signoff.SignoffRefused):
            signoff._historical_local(view, receipt, 2)
    repo.require_direct_ref.assert_not_called()


@pytest.mark.parametrize("held", ["ordinary", "pending", "conflicting"])
def test_direct_backend_does_not_trust_an_unsealed_local_phase(monkeypatch, held):
    from aitm_core.machine import delivery_fence
    from aitm_core.models.evidence import GuardEvaluated
    from aitm_core.models.lifecycle import WorkflowObservation
    from aitm_core.models.operations import AuthorityOrigin, WriteAuthorization
    from aitm_core.services import ServicePorts
    from aitm_core.store import backend
    from tests.unit.test_c103_delivery_fence import fenced, operation

    op = operation("state.transition")
    guard = GuardEvaluated(
        operation=op.operation_id,
        read_set_digest=op.change.read_set_digest,
        policy_digest=op.policy_digest,
        workflow=WorkflowObservation(
            workflow_id="delivery",
            revision="c" * 64,
            state_id="housekeeping",
            label="Housekeeping",
        ),
        slot="onEnter",
        guard=CONTRACT.delivered_guard,
        guard_version="1",
        ok=True,
        code="local-delivery-current",
        mode="enforce",
        local_delivery_phase=LocalDeliveryPhaseUse(
            delivery_event="invented", receipt_digest="d" * 64
        ),
    )
    op = op.model_copy(update={"guards": (guard,)})
    monkeypatch.setattr(backend, "_read_story_states", lambda *_: {16: fenced(held)})
    ports = ServicePorts(
        write_authorization=lambda *_: WriteAuthorization(
            allowed=True, origin=AuthorityOrigin.REGISTERED
        )
    )
    result = backend.evaluate_operation(
        op,
        object(),
        {op.change.read_set[0].path: None},
        ports=ports,
        categories={},
    )
    assert result.outcome == (
        LocalOutcome.UNAVAILABLE if held == "conflicting" else LocalOutcome.REFUSED
    )
    assert not result.record
    assert delivery_fence.implementation_binding_hold(fenced(held)) is not None


@pytest.mark.parametrize("reason", [None, "local-delivery-result-advanced"])
def test_sealed_backend_phase_drift_conflicts_without_a_record(monkeypatch, reason):
    from aitm_core.models.operations import (
        AuthorityOrigin,
        PreflightOutcome,
        PreflightResult,
        WriteAuthorization,
    )
    from aitm_core.services import ServicePorts
    from aitm_core.store import backend
    from tests.unit.test_c103_delivery_fence import fenced, operation

    op = operation("state.transition")
    monkeypatch.setattr(
        backend, "_read_story_states", lambda *_: {16: fenced("ordinary")}
    )

    def authorizer(*_):
        return WriteAuthorization(allowed=True, origin=AuthorityOrigin.REGISTERED)

    qualification = Mock(
        return_value=(
            None
            if reason is None
            else PreflightResult(outcome=PreflightOutcome.UNAVAILABLE, reason=reason)
        )
    )
    result = backend._evaluate_operation(
        op,
        object(),
        {op.change.read_set[0].path: None},
        ports=ServicePorts(write_authorization=authorizer),
        categories={},
        installed_phase=qualification,
    )
    assert result.outcome == LocalOutcome.CONFLICT
    assert result.reason == (reason or "local-delivery-phase-changed")
    assert not result.record
    qualification.assert_called_once()


@pytest.mark.parametrize("remote", [None, "origin"])
def test_configured_local_signoff_does_not_dispatch_preparation(monkeypatch, remote):
    from aitm_core import signoff
    from aitm_core.models.lifecycle import WorkflowObservation

    body = document(housekeeping=True)
    body["edges"][-1]["prepare"] = ["core.dev.prepare-binding"]
    profile = WorkflowProfile.model_validate(body)
    current = WorkflowObservation(
        workflow_id=profile.id,
        revision=profile.source.digest,
        state_id="housekeeping",
        label="Record delivery",
    )
    view = NS(
        policy=NS(config=NS(providers=NS(githost="none"))),
        authority=NS(
            workspace=NS(installation=NS(code_remote=remote, code_remote_ref=None))
        ),
        life=NS(kind="story", workflow_state=current),
    )
    monkeypatch.setattr(signoff, "load_profile", lambda _: profile)
    if remote is None:
        with pytest.raises(signoff.SignoffRefused, match="no current sign-off edge"):
            signoff._workflow(view)
    else:
        _, edge, destination = signoff._workflow(view)
        assert edge.prepare and destination.terminal


def test_service_stops_verified_phase_when_target_moves_before_backend(
    prepared, monkeypatch
):
    from aitm_core import services
    from aitm_core.machine import profile
    from aitm_core.models.evidence import GuardEvaluated
    from aitm_core.models.lifecycle import WorkflowObservation
    from aitm_core.models.operations import PreflightOutcome, PreflightResult
    from aitm_core.store import backend
    from tests.unit.test_c08_preflight import PIN
    from tests.unit.test_service_authority import operation

    request = operation("state.transition")
    guard = GuardEvaluated(
        operation=request.operation_id,
        read_set_digest=request.change.read_set_digest,
        policy_digest=request.policy_digest,
        workflow=WorkflowObservation(
            workflow_id="delivery",
            revision="c" * 64,
            state_id="housekeeping",
            label="Housekeeping",
        ),
        slot="onEnter",
        guard=CONTRACT.delivered_guard,
        guard_version="1",
        ok=True,
        code="local-delivery-current",
        mode="enforce",
        local_delivery_phase=LocalDeliveryPhaseUse(
            delivery_event="original", receipt_digest="d" * 64
        ),
    )
    request = request.model_copy(update={"guards": (guard,)})
    repo = Mock()
    prepared.anchor.repository = repo
    prepared.policy.config = NS(enforcement=NS(mode="enforce"))
    checked = services.preflight_policy(prepared.anchor)
    monkeypatch.setattr(profile, "load_profile", Mock())
    monkeypatch.setattr(backend, "_read_attempts", Mock(return_value=(object(),)))
    assessment = Mock(
        return_value=(
            NS(
                cause=None,
                preflight=PreflightResult(
                    outcome=PreflightOutcome.UNAVAILABLE,
                    reason="local-delivery-result-advanced",
                ),
            ),
            None,
        )
    )
    monkeypatch.setattr(services, "installed_attempt_observation", assessment)
    answer = services._stop_before_dispatch(
        prepared.anchor, request, PIN, checked, services.ServicePorts()
    )
    assert answer.snapshot == PIN
    assert answer.command.local == LocalOutcome.CONFLICT
    assert answer.command.evidence == ("local-delivery-result-advanced",)
    assert assessment.call_args.kwargs == {
        "installation": prepared.anchor,
        "checked": checked,
    }


@pytest.mark.parametrize(
    ("fault", "expected"),
    [
        (None, None),
        ("new proof", "local-closeout-read-set-changed"),
        ("new retro", "local-closeout-read-set-changed"),
        ("policy drift", "local-delivery-policy-changed"),
    ],
)
def test_local_signoff_requalifies_proof_and_authored_bytes_under_write_guard(
    fault, expected, monkeypatch
):
    from aitm_core import signoff

    view = NS(repo=NS(root="installed-worktree"))
    retro = NS(path="story/retro/close.md", content=b"authored")
    basis = evidence.CloseEvidence(
        local_phase_use=LocalDeliveryPhaseUse(
            delivery_event="authorized",
            receipt_digest="c" * 64,
        ),
    )
    inspect = Mock(
        return_value=basis if fault != "new proof" else evidence.CloseEvidence()
    )
    reread = Mock(
        return_value=(b"altered" if fault == "new retro" else retro.content, None)
    )
    if fault == "policy drift":
        inspect.side_effect = evidence.LocalCompletionHold(
            "local-delivery-policy-changed"
        )
    monkeypatch.setattr(signoff, "inspect_close_evidence", inspect)
    monkeypatch.setattr(signoff, "read_stable_workspace", reread)
    assert signoff._local_close_write_requirement(view, basis, retro) == expected
    inspect.assert_called_once_with(view)
    if fault != "policy drift":
        reread.assert_called_once_with(view.repo.root, retro.path)
