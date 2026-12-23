"""One authenticated ordinary merge observation. No command or mutation grant."""

from hashlib import sha256
from typing import Literal

import rfc8785

from aitm_core.delivery.observe import DeliveryInputs, DeliveryObservation
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.managed.lifecycle_runtime import select_installed_managed_runtime
from aitm_core.models.attempts import (
    AttemptFact,
    BindingPurpose,
    ObjectId,
    Positive,
    Text,
)
from aitm_core.models.events import DIGEST
from aitm_core.store.fetch import Freshness


class OrdinaryMergeRequest(AttemptFact):
    operation: Literal["delivery.observe"] = "delivery.observe"
    version: Literal[1] = 1
    inputs: DeliveryInputs
    installation: Text
    binding: Text
    generation: Positive
    session: Text
    remote: Text
    planning: ObjectId
    revision: ObjectId
    policy: DIGEST
    workflow: DIGEST

    @property
    def operation_id(self) -> str:
        return sha256(rfc8785.dumps(self.model_dump(mode="json"))).hexdigest()

    def matches(self, installation, policy):
        return (
            self.installation == installation.store.store_uuid
            and self.remote == installation.code_remote
            and self.revision == policy.revision
            and self.policy == policy.source.digest == self.inputs.review.policy_digest
            and self.workflow == policy.workflow.digest
            and self.inputs.target.repository == installation.code_repository
            and self.inputs.method == "merge"
            and self.inputs.application is None
            and self.inputs.review.recovery is None
            and self.inputs.review.generation == self.generation
        )


class OrdinaryMergeReceipt(AttemptFact):
    """Issued only by a trusted coordinator after independent PR, review and CI reads."""

    operation_id: DIGEST
    observation: DeliveryObservation


def installed_observer(view, inputs):
    """Called inside record_delivery's existing workspace lock after effective review."""
    authority = view.authority
    installation = authority.workspace.installation
    checked = view.checked
    if (
        not installation.code_remote
        or view.binding.purpose != BindingPurpose.IMPLEMENTATION
        or view.life.kind not in ("story", "defect")
        or view.life.workflow_state.state_id != HOSTED_DELIVERY.review
        or inputs.review.story != authority.story
        or checked.views.code_freshness != Freshness.FRESH
    ):
        return None
    request = OrdinaryMergeRequest(
        inputs=inputs,
        installation=installation.store.store_uuid,
        binding=authority.binding,
        generation=authority.generation,
        session=authority.session,
        remote=installation.code_remote,
        planning=view.snapshot.revision,
        revision=view.policy.revision,
        policy=view.policy.source.digest,
        workflow=view.policy.workflow.digest,
    )
    pin = request.operation_id

    def read(target, remote):
        try:
            if (
                target != inputs.target
                or remote != request.remote
                or not request.matches(installation, view.policy)
                or authority.require() != view.binding
            ):
                return None
            selected = select_installed_managed_runtime(installation, checked)
            if selected is None or selected.installation != installation:
                return None
            # Keep provider-owned objects separate from the retained review and pins.
            scoped = request.model_copy(deep=True)
            receipt = selected.runtime.observe_ordinary_merge(scoped)
            if (
                scoped.operation_id != pin
                or type(receipt) is not OrdinaryMergeReceipt
                or type(receipt.observation) is not DeliveryObservation
                or authority.require() != view.binding
            ):
                return None
            checked_receipt = OrdinaryMergeReceipt.model_validate(receipt.model_dump())
            observed = checked_receipt.observation
            if (
                checked_receipt.operation_id == pin
                and observed.target == target
                and observed.authority == remote
                and observed.previous == inputs.previous_target
                and observed.method == "merge"
            ):
                return observed
        except Exception:
            # Untrusted provider errors must never enter command output or receipts.
            return None
        return None

    return read
