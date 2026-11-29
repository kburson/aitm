"""Retain autonomous source review evidence without making a verdict effective."""

from collections.abc import Iterable, Mapping
from hashlib import sha256
from json import dumps
from pathlib import PurePosixPath
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field

from aitm_core.models.events import DIGEST, validate_envelope
from aitm_core.models.evidence import ReviewRecorded
from aitm_core.models.operations import Operation, story_event_path
from aitm_core.models.source_review import (
    CodeReviewSource,
    ReviewObservation,
    SourceFinding,
    SourceReviewRecord,
)
from aitm_core.reviews.source_record import SourceReviewRefusal
from aitm_core.reviews.topology import IdentityMapping


class ReviewCapsule(BaseModel):
    """Exact accepted bytes and their retained qualification inputs."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        strict=True,
        ser_json_bytes="base64",
        val_json_bytes="base64",
    )

    record: Annotated[bytes, Field(min_length=1)]
    files: dict[str, bytes]
    source_bytes: Annotated[bytes, Field(min_length=1)]
    identities: IdentityMapping
    execution_id: Annotated[str, Field(min_length=1)]
    execution_proof: Annotated[str, Field(min_length=1)]
    policy_digest: DIGEST
    observation: ReviewObservation | None = None

    @property
    def content(self) -> bytes:
        return self.model_dump_json().encode()

    @property
    def digest(self) -> str:
        return sha256(self.content).hexdigest()


def capsule_path(story: int, review_id: str) -> str:
    key = sha256(review_id.encode()).hexdigest()
    root = PurePosixPath(story_event_path(story)).parent
    return f"{root}/evidence/source-review/{key}.json"


def read_capsule(blob: bytes | None, fact: ReviewRecorded) -> ReviewCapsule:
    if blob is None or fact.capsule_digest != sha256(blob).hexdigest():
        raise SourceReviewRefusal("Retained review capsule is missing or changed.")
    capsule = ReviewCapsule.model_validate_json(blob)
    record = SourceReviewRecord.model_validate_json(capsule.record)
    if (record.record_id, record.attempt, record.generation, record.verdict) != (
        fact.review_id,
        fact.attempt,
        fact.generation,
        fact.verdict,
    ):
        raise SourceReviewRefusal("Retained review capsule disagrees with its event.")
    source = record.source
    if (
        not isinstance(source, CodeReviewSource)
        or (source.head, source.tree, source.input_manifest)
        != (
            fact.source.commit,
            fact.source.tree,
            sha256(capsule.source_bytes).hexdigest(),
        )
        or capsule.execution_proof not in fact.proof_refs
    ):
        raise SourceReviewRefusal(
            "Retained capture or execution disagrees with its review event."
        )
    return capsule


def validate_outstanding(
    previous: Iterable[SourceFinding], new: Iterable[SourceFinding]
) -> None:
    outcomes = {item.finding_id: item for item in new}
    for finding in previous:
        if finding.required and finding.disposition == "open":
            outcome = outcomes.get(finding.finding_id)
            if not outcome or not outcome.required or outcome.disposition == "open":
                raise SourceReviewRefusal(
                    f"Retained required finding {finding.finding_id} remains unresolved."
                )


def outstanding(records: Iterable[SourceReviewRecord]) -> tuple[SourceFinding, ...]:
    pending: dict[str, SourceFinding] = {}
    for record in records:
        for finding in record.findings:
            if not finding.required:
                continue
            if finding.disposition == "open":
                pending[finding.finding_id] = finding
            else:
                pending.pop(finding.finding_id, None)
    return tuple(pending.values())


def qualified_review_intake(operation: Operation) -> bool:
    """The clock-neutral intake can create only one capsule and its verdict fact."""
    if operation.guards or operation.pending_actions or operation.owner.extension:
        return False
    writes, appends = operation.change.writes, operation.change.events
    if len(writes) != 1 or len(appends) != 1 or len(appends[0].records) != 1:
        return False
    write, append = writes[0], appends[0]
    if write.content is None:
        return False
    try:
        event = validate_envelope(append.records[0])
        if event.type != "core.review.recorded":
            return False
        fact = ReviewRecorded.model_validate_json(dumps(event.data))
        capsule = read_capsule(write.content, fact)
        record = SourceReviewRecord.model_validate_json(capsule.record)
        reads: Mapping[str, str | None] = {
            item.path: item.digest for item in operation.change.read_set
        }
        return (
            operation.intent.kind == "review.source-intake"
            and operation.intent.version == 1
            and operation.intent.payload == append.records[0]
            and event.story == append.story == record.story
            and event.operation_id == operation.operation_id
            and write.path == capsule_path(event.story, fact.review_id)
            and write.path in reads
            and reads[write.path] is None
            and reads.get(append.path) is not None
            and capsule.policy_digest == operation.policy_digest
        )
    except ValueError:
        return False
