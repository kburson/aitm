"""Decode the accepted format and exact retained validation receipt."""

from json import dumps

from aitm_core.decomposition import pin_accepted_document
from aitm_core.models.deliverable_validation import (
    DeliverableFormat,
    DeliverableValidationReceipt,
    DeliverableValidationRef,
)
from aitm_core.models.lifecycle import DocumentAcceptance
from aitm_core.models.operations import ReadExpectation


def pin_deliverable_format(
    story: int,
    plan: DocumentAcceptance,
    raw: bytes | None,
    *,
    expected_plan_digest: str,
    policy_digest: str,
) -> tuple[DeliverableFormat, ReadExpectation]:
    if (
        plan.role != "plan"
        or plan.canonical_digest != expected_plan_digest
        or plan.policy_digest != policy_digest
    ):
        raise ValueError("The accepted deliverable plan is stale.")
    header, read = pin_accepted_document(story, plan, raw)
    return DeliverableFormat.model_validate_json(
        dumps(header.get("deliverable-format"))
    ), read


def decode_deliverable_validation_receipt(
    story: int, reference: DeliverableValidationRef, raw: bytes
) -> DeliverableValidationReceipt:
    receipt = DeliverableValidationReceipt.model_validate_json(raw)
    if (
        receipt.story != story
        or receipt.reference != reference
        or receipt.content != raw
    ):
        raise ValueError("The validation receipt differs from its retained reference.")
    return receipt
