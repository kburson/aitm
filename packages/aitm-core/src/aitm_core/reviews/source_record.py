"""Validate a portable source review without granting activation authority."""

import json
from collections.abc import Mapping
from hashlib import sha256

from pydantic import ValidationError

from aitm_core.models.config import SourcePolicy
from aitm_core.models.source_review import (
    CodeReviewSource,
    ReviewBindingHistory,
    ReviewObservation,
    SourceReviewRecord,
    ValidatedSourceReview,
)
from aitm_core.reviews.portable import ReviewError
from aitm_core.reviews.topology import (
    IdentityBinding,
    IdentityRelation,
    compare_participants,
    resolve_participant,
)


class SourceReviewRefusal(ReviewError):
    """The record cannot establish source review under the supplied policy."""


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise SourceReviewRefusal(f"Duplicate source-review field: {key}.")
        result[key] = value
    return result


def _validate_source(record: SourceReviewRecord, history: ReviewBindingHistory) -> None:
    if (record.story, record.attempt, record.source) != (
        history.story,
        history.attempt,
        history.source,
    ):
        raise SourceReviewRefusal(
            "Source review does not match the retained attempt and inputs."
        )
    if record.generation != history.generation:
        recovery = history.recovery
        if (
            recovery is None
            or recovery.reviewed_generation != record.generation
            or recovery.current_generation != history.generation
            or recovery.reviewed_generation >= recovery.current_generation
            or recovery.source != history.source
        ):
            raise SourceReviewRefusal(
                "Source review generation has no exact recovery lineage."
            )
    expected_digest = (
        history.source.input_manifest
        if isinstance(history.source, CodeReviewSource)
        else history.source.digest
    )
    if sha256(history.source_bytes).hexdigest() != expected_digest:
        raise SourceReviewRefusal(
            "Retained source bytes do not match the reviewed digest."
        )


def _validate_independence(
    record: SourceReviewRecord, history: ReviewBindingHistory, policy: SourcePolicy
) -> None:
    claimed = set(record.implementations)
    if len(claimed) != len(record.implementations) or claimed != set(
        history.implementations
    ):
        raise SourceReviewRefusal(
            "Implementing participants disagree with binding history."
        )
    reviewer = record.reviewer.participant
    identities = history.identities
    for implementer in history.implementations:
        relation = compare_participants(reviewer, implementer, identities)
        if relation != IdentityRelation.DISTINCT:
            raise SourceReviewRefusal(
                f"Independence is unproved: session relation is {relation}."
            )
        if policy.independence == "distinct-provider":
            author_identity = resolve_participant(implementer, identities)
            reviewer_identity = resolve_participant(reviewer, identities)
            if (
                not isinstance(author_identity, IdentityBinding)
                or not isinstance(reviewer_identity, IdentityBinding)
                or author_identity.provider_family == reviewer_identity.provider_family
            ):
                raise SourceReviewRefusal(
                    "Independence requires a distinct provider family."
                )


def _retained_files(
    record: SourceReviewRecord,
    raw_digest: str,
    responses: Mapping[str, bytes],
    history: ReviewBindingHistory,
) -> tuple[tuple[str, bytes], ...]:
    proof = record.proof
    if record.assurance == "declared-manual":
        if proof is not None:
            raise SourceReviewRefusal(
                "Declared manual review cannot claim an observation proof."
            )
        references = record.responses
    else:
        if proof is None or history.observation != ReviewObservation(
            record.assurance, raw_digest, proof.digest
        ):
            raise SourceReviewRefusal(
                "Provider assurance requires an exact observed proof."
            )
        references = (*record.responses, proof)
    retained: dict[str, bytes] = {}
    for reference in references:
        raw = responses.get(reference.path)
        if reference.path in retained:
            raise SourceReviewRefusal(
                f"Duplicate review bundle path: {reference.path}."
            )
        if (
            not isinstance(raw, bytes)
            or not raw
            or sha256(raw).hexdigest() != reference.digest
        ):
            raise SourceReviewRefusal(
                f"Missing or changed review bytes: {reference.path}."
            )
        retained[reference.path] = raw
    return tuple(retained.items())


def validate_source_review(
    record: bytes,
    responses: Mapping[str, bytes],
    binding_history: ReviewBindingHistory,
    policy: SourcePolicy,
) -> ValidatedSourceReview:
    """Bind the exact envelope and supplied bytes to the observed attempt and policy."""
    try:
        # Check original decoded keys before interpreting the strict typed values.
        json.loads(record.decode("utf-8"), object_pairs_hook=_unique_object)
        parsed = SourceReviewRecord.model_validate_json(record)
    except (
        UnicodeError,
        json.JSONDecodeError,
        ValidationError,
        RecursionError,
    ) as error:
        raise SourceReviewRefusal("Invalid source-review envelope.") from error
    raw_digest = sha256(record).hexdigest()
    prior = binding_history.retained_record_digests.get(parsed.record_id)
    if prior is not None and prior != raw_digest:
        raise SourceReviewRefusal(
            "Source-review record ID is already bound to different bytes."
        )
    if (
        parsed.schema_version != policy.record_schema
        or parsed.assurance not in policy.assurances
    ):
        raise SourceReviewRefusal("Source-review schema or assurance is disallowed.")
    _validate_source(parsed, binding_history)
    _validate_independence(parsed, binding_history, policy)
    if len({finding.finding_id for finding in parsed.findings}) != len(parsed.findings):
        raise SourceReviewRefusal("Source-review finding IDs must be unique.")
    if parsed.verdict == "pass" and any(
        finding.required and finding.disposition == "open"
        for finding in parsed.findings
    ):
        raise SourceReviewRefusal("Required findings must be resolved to pass.")
    files = _retained_files(parsed, raw_digest, responses, binding_history)
    return ValidatedSourceReview(parsed, record, raw_digest, files)
