"""Validate persisted evidence before it can authorize a lifecycle edge."""

import pytest

from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.models.attempts import BindingPurpose, SourceSnapshot
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.evidence import (
    ComposedSourceReceipt,
    DeliverableSession,
    GuardEvaluated,
    LocalCandidateAdmissionEvidence,
    LocalDeliveryPhaseUse,
    SessionStarted,
)
from aitm_core.models.lifecycle import WorkflowObservation
from aitm_core.reviews.topology import Participant
from tests.unit.test_c79 import admitted as admitted
from tests.unit.test_c79 import candidate as candidate
from tests.unit.test_c79 import source as source
from tests.unit.test_local_candidate import witness


@pytest.fixture
def composed(admitted):
    upstream = SourceSnapshot(commit=admitted.base, tree="1" * 40)
    return ComposedSourceReceipt(
        story=42,
        attempt=admitted.attempt,
        generation=admitted.generation,
        binding="integration-binding",
        attempt_source=upstream,
        branch="refs/heads/integration",
        incarnation="integration-v1",
        upstream=DeliveryTarget(repository=admitted.repository, ref=admitted.target),
        upstream_incarnation=None,
        provisioned_base=upstream.commit,
        upstream_source=upstream,
        candidate=admitted.candidate.source,
        deliveries=("1" * 64,),
        bootstrap=None,
        refresh=None,
    )


@pytest.mark.parametrize("defect", ["same-ref", "empty-delta", "reused-delivery"])
def test_composed_receipt_refuses_non_distinct_source_or_replayed_delivery(
    composed, defect
):
    fields = composed.model_dump()
    if defect == "same-ref":
        fields["branch"] = composed.upstream.ref
    elif defect == "empty-delta":
        fields["candidate"] = composed.upstream_source
    else:
        fields["deliveries"] = composed.deliveries * 2

    with pytest.raises(
        ValueError, match="distinct upstream and verified nonempty delta"
    ):
        ComposedSourceReceipt.model_validate(fields)


@pytest.mark.parametrize(
    "defect", ["missing-capture", "target-is-branch", "authority-is-target"]
)
def test_local_verification_requires_distinct_refs_and_retained_capture(defect):
    local = witness()
    fields = local.model_dump()
    if defect == "missing-capture":
        fields["candidate"]["capture_manifest"] = None
    elif defect == "target-is-branch":
        fields["target"] = local.branch
    else:
        fields["authority_ref"] = local.target

    with pytest.raises(ValueError, match="distinct literal refs and an exact capture"):
        LocalCandidateAdmissionEvidence.model_validate(fields)


def guard_fields(**claims):
    return {
        "operation": "guarded-transition",
        "read_set_digest": "8" * 64,
        "policy_digest": "9" * 64,
        "workflow": WorkflowObservation(
            workflow_id="delivery", revision="7" * 64, state_id="review", label="Review"
        ),
        "slot": "onEnter",
        "ok": True,
        "guard_version": "1",
        "code": "verified",
        "mode": "enforce",
        **claims,
    }


def test_composed_guard_rejects_hosted_admission_from_another_base(composed, admitted):
    fields = guard_fields(
        guard=HOSTED_DELIVERY.candidate_guard,
        composed_source=composed,
        candidate_admission=admitted,
    )
    assert GuardEvaluated.model_validate(fields).composed_source == composed
    fields["candidate_admission"] = admitted.model_copy(update={"base": "f" * 40})
    with pytest.raises(ValueError, match="incompatible composed-source proof"):
        GuardEvaluated.model_validate(fields)


def test_local_completion_proof_cannot_authorize_exit_slot():
    fields = guard_fields(
        guard=HOSTED_DELIVERY.delivered_guard,
        local_delivery_phase=LocalDeliveryPhaseUse(
            delivery_event="observed-delivery", receipt_digest="6" * 64
        ),
    )
    assert GuardEvaluated.model_validate(
        fields
    ).local_delivery_phase.delivery_event == ("observed-delivery")
    with pytest.raises(
        ValueError, match="local completion entry has incompatible proof"
    ):
        GuardEvaluated.model_validate(fields | {"slot": "onExit"})


def test_deliverable_authority_requires_the_current_holder_session():
    source = SourceSnapshot(commit="1" * 40, tree="2" * 40)
    detail = DeliverableSession(
        authority_store="planning",
        authority_ref="refs/heads/planning",
        source=source,
        participant=Participant("declared", "holder", "fixture-author"),
    )
    fields = dict(
        session="holder",
        generation=1,
        attempt="attempt",
        purpose=BindingPurpose.DELIVERABLE,
        binding="binding",
        worktree="worktree",
        branch=None,
        head=source.commit,
        allowed_paths=(),
        deliverable=detail,
    )
    assert SessionStarted.model_validate(fields).deliverable == detail
    with pytest.raises(ValueError, match="Deliverable session authority disagrees"):
        SessionStarted.model_validate(fields | {"session": "other-session"})
