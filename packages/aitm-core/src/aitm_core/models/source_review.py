"""Portable source-review claims and the observed inputs that qualify them."""

from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import PureWindowsPath
from typing import Annotated, Literal

from pydantic import AfterValidator, AwareDatetime, BaseModel, ConfigDict, Field

from aitm_core.models.attempts import ObjectId, Positive
from aitm_core.models.config import Name, SourceAssurance
from aitm_core.models.events import DIGEST
from aitm_core.models.operations import repository_path
from aitm_core.reviews.topology import IdentityMapping, Participant


def _bundle_path(value: str) -> str:
    if PureWindowsPath(value).drive or any(ord(char) < 32 for char in value):
        raise ValueError("expected a portable bundle path")
    return repository_path(value)


BundlePath = Annotated[str, AfterValidator(_bundle_path)]


class SourceReviewFact(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class CodeReviewSource(SourceReviewFact):
    kind: Literal["code"]
    repository: Name
    scope: Name
    base: ObjectId
    head: ObjectId
    tree: ObjectId
    input_manifest: DIGEST


class DeliverableReviewSource(SourceReviewFact):
    kind: Literal["deliverable"]
    scope: Name
    path: BundlePath
    digest: DIGEST
    baseline: Name


ReviewSource = Annotated[
    CodeReviewSource | DeliverableReviewSource, Field(discriminator="kind")
]


class ReviewBundleFile(SourceReviewFact):
    path: BundlePath
    digest: DIGEST


class SourceReviewer(SourceReviewFact):
    participant: Participant
    host: Name
    model: Name
    effort: Name
    provenance: Name


class SourceFinding(SourceReviewFact):
    finding_id: Name
    required: bool
    disposition: Literal["open", "resolved", "dismissed"]


class SourceReviewRecord(SourceReviewFact):
    schema_version: Literal["aitm.source-review/v1"] = Field(alias="schema")
    record_id: Name
    story: Positive
    attempt: Name
    generation: Positive
    source: ReviewSource
    implementations: Annotated[tuple[Participant, ...], Field(min_length=1)]
    reviewer: SourceReviewer
    reviewed_at: AwareDatetime | None
    verdict: Literal["pass", "changes"]
    findings: tuple[SourceFinding, ...]
    responses: Annotated[tuple[ReviewBundleFile, ...], Field(min_length=1)]
    adapter_version: Name
    assurance: SourceAssurance
    proof: ReviewBundleFile | None = None


@dataclass(frozen=True, slots=True)
class ReviewRecovery:
    """An observed unchanged-source recovery edge in the current attempt."""

    reviewed_generation: int
    current_generation: int
    source: ReviewSource


@dataclass(frozen=True, slots=True)
class ReviewObservation:
    """Coordinates supplied by an authenticated observation adapter."""

    assurance: Literal["runtime-observed", "provider-signed"]
    record_digest: str
    proof_digest: str


@dataclass(frozen=True, slots=True)
class ReviewBindingHistory:
    """Authoritative attempt inputs assembled by the calling workflow."""

    story: int
    attempt: str
    generation: int
    source: ReviewSource
    implementations: tuple[Participant, ...]
    identities: IdentityMapping
    source_bytes: bytes
    retained_record_digests: Mapping[str, str] = field(default_factory=dict)
    recovery: ReviewRecovery | None = None
    observation: ReviewObservation | None = None


@dataclass(frozen=True, slots=True)
class ValidatedSourceReview:
    record: SourceReviewRecord
    record_bytes: bytes
    record_digest: str
    retained_files: tuple[tuple[str, bytes], ...]
