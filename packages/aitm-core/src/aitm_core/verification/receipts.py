"""Retain exact verification execution facts beside the process logs."""

from hashlib import sha256
from pathlib import Path
from re import fullmatch
from typing import Literal, Self

import rfc8785
from pydantic import Field, model_validator

from aitm_core.execution.admission import ExecutionRequest
from aitm_core.models.attempts import (
    AttemptFact,
    ExecutionRecorded,
    ObjectId,
    SourceSnapshot,
    Text,
)
from aitm_core.models.events import DIGEST
from aitm_core.models.selection import SelectionDecision
from aitm_core.models.verification import CaptureManifest
from aitm_core.setup.journal import state_directory
from aitm_core.store.gate import _atomic_write
from aitm_core.store.objects import Repository
from aitm_core.store.workspace import read_workspace
from aitm_core.verification.lanes import Assurance
from aitm_core.verification.run_filesystem import RUN_FILESYSTEM


class VerificationReceipt(AttemptFact):
    schema_version: Literal["aitm.managed-verification/v1"] = Field(
        default="aitm.managed-verification/v1", alias="schema"
    )
    request: ExecutionRequest
    admission_commit: ObjectId
    source: SourceSnapshot
    capture_manifest: DIGEST
    policy_digest: DIGEST
    environment_identity: DIGEST
    environment_inventory: DIGEST
    selected_assurance: Assurance
    proven_assurance: Assurance
    command: tuple[Text, ...]
    result: Literal["passed", "failed", "diagnostic"]
    exit_code: int
    stdout_sha256: DIGEST
    stderr_sha256: DIGEST
    selection: SelectionDecision | None = Field(
        default=None,
        exclude_if=lambda value: value is None,
    )

    @model_validator(mode="after")
    def exact_selection(self) -> Self:
        selection = self.selection
        if selection is not None and (
            selection.capture_manifest != self.capture_manifest
            or selection.policy_digest != self.policy_digest
            or selection.command is None
            or selection.mode not in ("baseline", "selected")
        ):
            raise ValueError("Verification receipt and selection proof disagree.")
        return self

    @property
    def proof(self) -> str:
        wire = self.model_dump(mode="json", by_alias=True)
        return f"verification-receipt:{sha256(rfc8785.dumps(wire)).hexdigest()}"

    def retain(self, path: Path, manifest: CaptureManifest | None = None) -> str:
        if manifest is not None:
            content = manifest.content
            if sha256(content).hexdigest() != self.capture_manifest:
                raise ValueError(
                    "The retained capture differs from the verification receipt."
                )
            RUN_FILESYSTEM.retain_manifest(path.with_name("manifest.json"), content)
        _atomic_write(path, self.model_dump(mode="json", by_alias=True))
        return self.proof


def qualified_capture_bytes(
    receipt: VerificationReceipt,
    content: bytes,
    execution: ExecutionRecorded,
    *,
    story: int,
    policy: str,
) -> bytes | None:
    """Bind original canonical bytes to an authoritative completed execution."""
    request = receipt.request
    candidate = request.candidate
    if (
        execution.phase != "finished"
        or execution.outcome != "passed"
        or receipt.result != "passed"
        or receipt.exit_code != 0
        or receipt.proven_assurance != receipt.selected_assurance
        or request.story != story
        or receipt.policy_digest != policy
        or candidate.source != receipt.source
        or candidate.capture_manifest != receipt.capture_manifest
        or sha256(content).hexdigest() != receipt.capture_manifest
        or (
            execution.attempt,
            execution.generation,
            execution.execution_id,
            execution.request_id,
            execution.action_key,
            execution.executor,
            execution.candidate,
            execution.recovery_authority_id,
            execution.admission_commit,
            execution.proof,
        )
        != (
            request.attempt,
            request.generation,
            request.execution_id,
            request.request_id,
            request.action_key,
            request.executor,
            candidate,
            request.recovery_authority_id,
            receipt.admission_commit,
            receipt.proof,
        )
    ):
        return None
    try:
        manifest = CaptureManifest.model_validate_json(content)
    except ValueError:
        return None
    if (
        manifest.content != content
        or manifest.authority_store != execution.authority_store
        or (manifest.story, manifest.attempt, manifest.generation, manifest.binding)
        != (story, request.attempt, request.generation, request.binding)
        or (manifest.recovery.authority if manifest.recovery is not None else None)
        != request.recovery_authority_id
        or manifest.source != receipt.source
        or manifest.policy_digest != policy
    ):
        return None
    return content


def read_retained_capture(
    repository: Repository, execution: ExecutionRecorded, *, story: int, policy: str
) -> bytes | None:
    """Read the managed run's manifest after restart from clone-common custody."""
    identity = execution.execution_id
    if not fullmatch(r"[0-9a-f]{64}", identity):
        return None
    root = state_directory(repository) / "verification" / "runs"
    try:
        raw = read_workspace(root, f"{identity}/receipt.json")
        content = read_workspace(root, f"{identity}/manifest.json")
        if raw is None or content is None:
            return None
        receipt = VerificationReceipt.model_validate_json(raw)
        return qualified_capture_bytes(
            receipt, content, execution, story=story, policy=policy
        )
    except (ValueError, OSError):
        return None
