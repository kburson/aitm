"""Bind retained spike findings to an observed prototype and its disposal."""

from hashlib import sha256
from json import loads
from pathlib import Path

from aitm_core.models.lifecycle import Commit, Digest, LifecycleFact
from aitm_core.store.workspace import read_stable_workspace
from aitm_core.store.workspace_filesystem import PosixWorkspaceFilesystem


class Findings(LifecycleFact):
    question: str
    input: str
    experiment: str
    stop_condition: str
    consumer: str
    observations: str
    limitations: str
    implications: str
    baseline: Commit
    prototype_sha256: Digest


def _fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate spike finding.")
    return fields


def _parse(raw: bytes, baseline: str) -> Findings:
    try:
        record = Findings.model_validate(
            loads(raw.decode("utf-8"), object_pairs_hook=_fields)
        )
    except (ValueError, RecursionError) as error:
        raise ValueError(
            "Expected a complete utf-8 JSON spike findings record."
        ) from error
    if any(not value.strip() for value in record.model_dump().values()):
        raise ValueError("Spike findings cannot be blank.")
    if record.baseline != baseline:
        raise ValueError("The spike findings identify a different research baseline.")
    return record


def _directory(story: int) -> str:
    return f".aitm-prototype-{story}"


def verify_prototype(root: Path, story: int, raw: bytes, baseline: str) -> str:
    expected = _parse(raw, baseline).prototype_sha256
    content, _ = read_stable_workspace(root, f"{_directory(story)}/prototype")
    if not content or sha256(content).hexdigest() != expected:
        raise ValueError("The prototype is empty or differs from the spike findings.")
    return expected


def verify_disposal(
    root: Path, story: int, raw: bytes, baseline: str, observed: str | None
) -> None:
    if _parse(raw, baseline).prototype_sha256 != observed:
        raise ValueError("The registration lacks matching prototype evidence.")
    if PosixWorkspaceFilesystem().has_entry(root, _directory(story)):
        raise ValueError("Spike prototype cleanup is incomplete.")
    # has_entry also reports false for a missing parent.
    if not root.is_dir():
        raise ValueError("The research worktree is unavailable.")
