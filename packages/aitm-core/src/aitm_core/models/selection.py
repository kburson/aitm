"""Typed inputs, provider proof, and retained test-selection decision."""

from hashlib import sha256
from typing import Annotated, Literal

import rfc8785
from pydantic import ConfigDict, Field

from aitm_core.models.attempts import AttemptFact, SourceSnapshot, Text
from aitm_core.models.events import DIGEST
from aitm_core.models.verification import CaptureManifest


class SelectionRequest(AttemptFact):
    base: SourceSnapshot
    manifest: CaptureManifest

    @property
    def digest(self) -> str:
        return sha256(
            rfc8785.dumps(self.model_dump(mode="json", by_alias=True))
        ).hexdigest()


class SelectorProof(AttemptFact):
    model_config = ConfigDict(revalidate_instances="always")

    request: DIGEST
    outcome: Literal["selected", "baseline", "unavailable", "failed"]
    obligations: tuple[Text, ...] = ()
    reason: Annotated[str, Field(min_length=1, max_length=1000)]


class SelectionDecision(AttemptFact):
    mode: Literal["selected", "baseline", "hold", "failed"]
    command: Text | None
    base: SourceSnapshot
    request_digest: DIGEST
    capture_manifest: DIGEST
    policy_digest: DIGEST
    strategy: Text | None
    provider: Text | None
    provider_version: Text | None
    obligations: tuple[Text, ...]
    fallback: bool
    reason: Text
