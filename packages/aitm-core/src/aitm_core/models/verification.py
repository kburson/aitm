"""Immutable identities shared by capture, preparation and verification."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Literal, Self

import rfc8785
from pydantic import Field, model_validator

from aitm_core.models.attempts import (
    AttemptFact,
    ExecutionCandidate,
    Positive,
    SourceSnapshot,
    Text,
)
from aitm_core.models.events import DIGEST
from aitm_core.models.lifecycle import RepositoryPath

DELIVERABLE_ACTION = "core.deliverable.validate"
RECOVERY_ACTION = "core.verify.local-pre-push"
MANAGED_EXECUTOR = "core.managed-verification/v1"


class DeliverableArtifact(AttemptFact):
    path: RepositoryPath
    raw_digest: DIGEST


class DeliverableCapturePin(DeliverableArtifact):
    deliverable_id: Text
    plan_digest: DIGEST

    @property
    def artifact(self) -> DeliverableArtifact:
        return DeliverableArtifact(path=self.path, raw_digest=self.raw_digest)


class DeliverableVerificationSubject(AttemptFact):
    story: Positive
    attempt: Text
    binding: Text
    generation: Positive
    source: SourceSnapshot
    pin: DeliverableCapturePin
    check_id: Text
    command: Text

    def slot(self, store: str, ref: str, policy: str) -> str:
        return sha256(
            rfc8785.dumps([store, ref, policy, self.model_dump(mode="json")])
        ).hexdigest()


class RecoveryCapture(AttemptFact):
    authority: Text
    holder_event: Text
    work_ref: Text
    plan_digest: DIGEST


class CapturedInput(AttemptFact):
    path: RepositoryPath
    origin: Literal["tracked", "extra"]
    digest: DIGEST
    executable: bool


class CaptureManifest(AttemptFact):
    schema_version: Literal["aitm.capture-manifest/v1"] = Field(
        default="aitm.capture-manifest/v1", alias="schema"
    )
    authority_store: Text
    story: Positive
    attempt: Text
    binding: Text
    generation: Positive
    branch: Text | None
    source: SourceSnapshot
    policy: SourceSnapshot
    policy_digest: DIGEST
    declarations: tuple[Text, ...]
    output_roots: tuple[RepositoryPath, ...]
    entries: tuple[CapturedInput, ...]
    deliverable: DeliverableArtifact | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    recovery: RecoveryCapture | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    @model_validator(mode="after")
    def unique_ordered_inputs(self) -> Self:
        if (
            sum(
                value is not None
                for value in (self.branch, self.deliverable, self.recovery)
            )
            != 1
        ):
            raise ValueError(
                "Capture requires a branch, exact deliverable, or recovery work."
            )
        if self.recovery is not None and (
            self.declarations or any(item.origin != "tracked" for item in self.entries)
        ):
            raise ValueError("Recovery capture only accepts pinned tracked inputs.")
        if self.deliverable is not None and not any(
            row.path == self.deliverable.path
            and row.digest == self.deliverable.raw_digest
            and row.origin == "extra"
            for row in self.entries
        ):
            raise ValueError("The manifest lacks the exact captured deliverable.")
        paths = tuple(entry.path for entry in self.entries)
        if paths != tuple(sorted(set(paths))):
            raise ValueError("Captured paths must be unique and sorted.")
        return self

    @property
    def content(self) -> bytes:
        return rfc8785.dumps(self.model_dump(mode="json", by_alias=True))

    @property
    def digest(self) -> str:
        return sha256(self.content).hexdigest()


@dataclass(frozen=True, slots=True)
class CapturedInputs:
    directory: Path
    manifest: CaptureManifest

    @property
    def source_directory(self) -> Path:
        return self.directory / "source"

    @property
    def candidate(self) -> ExecutionCandidate:
        return ExecutionCandidate(
            source=self.manifest.source, capture_manifest=self.manifest.digest
        )
