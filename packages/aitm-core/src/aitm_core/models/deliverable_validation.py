"""Wire types for an exact deliverable validation retained in planning."""

from hashlib import sha256
from pathlib import PurePosixPath
from typing import Annotated, Literal, Self

import rfc8785
from pydantic import Field, model_validator

from aitm_core.models.attempts import AttemptFact, Positive, SourceSnapshot, Text
from aitm_core.models.events import DIGEST
from aitm_core.models.lifecycle import RepositoryPath


class DeliverableValidationRef(AttemptFact):
    path: RepositoryPath
    digest: DIGEST


class DeliverableFormat(AttemptFact):
    schema_version: Literal["aitm.deliverable-format/v1"] = Field(alias="schema")
    kind: Literal["utf8-text"]


class DeliverableValidationCheck(AttemptFact):
    check_id: Text
    proof: Annotated[str, Field(pattern=r"^verification-receipt:[0-9a-f]{64}$")]


def deliverable_validation_path(story: int, digest: str) -> str:
    from aitm_core.models.operations import story_event_path

    root = PurePosixPath(story_event_path(story)).parent
    return str(root / "evidence" / "deliverable-validation" / f"{digest}.json")


class DeliverableValidationReceipt(AttemptFact):
    schema_version: Literal["aitm.deliverable-validation/v1"] = Field(
        default="aitm.deliverable-validation/v1", alias="schema"
    )
    story: Positive
    attempt: Text
    generation: Positive
    binding: Text
    policy_digest: DIGEST
    plan_digest: DIGEST
    registration_event_id: Text
    deliverable_id: Text
    research_snapshot: SourceSnapshot
    path: RepositoryPath
    raw_digest: DIGEST
    canonical_digest: DIGEST
    format_kind: Literal["utf8-text"]
    format_result: Literal["pass", "fail", "unavailable", "uncertain"]
    checks: tuple[DeliverableValidationCheck, ...]

    @model_validator(mode="after")
    def unique_checks(self) -> Self:
        if len({check.check_id for check in self.checks}) != len(self.checks):
            raise ValueError("Deliverable validation repeats a check ID.")
        return self

    @property
    def content(self) -> bytes:
        return rfc8785.dumps(self.model_dump(mode="json", by_alias=True))

    @property
    def reference(self) -> DeliverableValidationRef:
        digest = sha256(self.content).hexdigest()
        return DeliverableValidationRef(
            path=deliverable_validation_path(self.story, digest), digest=digest
        )
