"""Classify an authenticated closed generation before consuming recovery."""

from dataclasses import dataclass
from hashlib import sha256
from json import dumps
from types import SimpleNamespace
from typing import Literal

from aitm_core.events import core_reducers, fold
from aitm_core.machine.completion_guards import prior_review_entry
from aitm_core.models.attempts import ClockChanged
from aitm_core.models.operations import ReadExpectation
from aitm_core.models.source_review import (
    CodeReviewSource,
    ReviewBindingHistory,
    SourceReviewRecord,
)
from aitm_core.models.verification import CaptureManifest
from aitm_core.recovery import RecoveryHold, _events, _refused
from aitm_core.reducers.evidence import implementation_participants
from aitm_core.reviews.source import capsule_path, read_capsule
from aitm_core.reviews.source_record import validate_source_review
from aitm_core.rules.trips import current_attempt
from aitm_core.setup.journal import state_directory
from aitm_core.store.workspace import read_stable_workspace
from aitm_core.verification.guards import latest_managed_pre_push
from aitm_core.verification.local_candidate import (
    LOCAL_EFFECTIVE,
    read_durable_local_effectiveness,
    read_local_effectiveness,
)


@dataclass(frozen=True, slots=True)
class RecoveryMode:
    mode: Literal["rerun", "restore-stopped"]
    proof_refs: tuple[str, ...] = ()
    reads: tuple[ReadExpectation, ...] = ()
    private_observations: tuple[str | None, ...] = ()


@dataclass(frozen=True, slots=True)
class PrivateEvidenceFiles:
    receipt: bytes | None
    manifest: bytes | None
    observed_digests: tuple[str | None, ...]


def _private_artifacts(installation, execution_id) -> PrivateEvidenceFiles:
    root = state_directory(installation.repository) / "verification" / "runs"
    artifacts = []
    for name in ("receipt.json", "manifest.json", "stdout.log", "stderr.log"):
        try:
            raw, executable = read_stable_workspace(root, f"{execution_id}/{name}")
        except FileNotFoundError:
            raw = None
        else:
            if executable:
                raise _refused("recovery-original-private-companion-executable")
        artifacts.append(raw)
    receipt, manifest, *_ = artifacts
    return PrivateEvidenceFiles(
        receipt,
        manifest,
        tuple(
            sha256(raw).hexdigest() if raw is not None else None for raw in artifacts
        ),
    )


def _original_view(view, checkpoint):
    rows = _events(view.raw)
    before = b"".join(
        row.raw_record.removesuffix(b"\n") + b"\n"
        for row in rows
        if row.sequence < checkpoint.terminal.sequence
    )
    state = fold(before.splitlines(keepends=True), core_reducers())
    attempt = current_attempt(state)
    if attempt is None or (
        attempt.started.attempt,
        attempt.generation,
        attempt.binding,
        attempt.source,
    ) != (
        checkpoint.receipt.attempt,
        checkpoint.receipt.generation,
        checkpoint.pin.binding,
        checkpoint.pin.baseline,
    ):
        raise _refused("recovery-original-attempt-mismatch")
    return SimpleNamespace(
        raw=before,
        state=state,
        attempt=attempt,
        evidence=state.domains["evidence"],
        policy=view.checked.policy,
    )


def _original_custody(installation, view, old, checkpoint, activation, admitted):
    recorded = old.evidence.reviews.get(activation.review_id)
    repo, pin = installation.repository, checkpoint.pin
    path = capsule_path(checkpoint.receipt.story, activation.review_id)
    blob = repo.read_blobs(view.snapshot.tree, (path,))[path]
    if (
        recorded is None
        or blob is None
        or not repo.has_regular_blob(view.snapshot.tree, path)
    ):
        raise RecoveryHold("recovery-original-capsule-unavailable")
    capsule = read_capsule(blob, recorded, story=checkpoint.receipt.story)
    port = SourceReviewRecord.model_validate_json(capsule.record)
    source = CodeReviewSource(
        kind="code",
        repository=pin.repository,
        scope=pin.target.ref,
        base=admitted.target_base.commit,
        head=pin.work.commit,
        tree=pin.work.tree,
        input_manifest=admitted.candidate.capture_manifest,
    )
    manifest = CaptureManifest.model_validate_json(capsule.source_bytes)
    if (
        capsule.content != blob
        or (capsule.execution_id, capsule.execution_proof, capsule.policy_digest)
        != (admitted.execution_id, admitted.execution_proof, checkpoint.receipt.policy)
        or port.source != source
        or manifest.content != capsule.source_bytes
        or manifest.digest != admitted.candidate.capture_manifest
        or manifest.policy != admitted.policy_snapshot
        or manifest.policy_digest != admitted.policy_digest
        or (
            manifest.story,
            manifest.attempt,
            manifest.generation,
            manifest.binding,
            manifest.branch,
            manifest.source,
            manifest.authority_store,
        )
        != (
            checkpoint.receipt.story,
            admitted.attempt,
            admitted.generation,
            admitted.binding,
            admitted.branch,
            pin.work,
            pin.authority_store,
        )
        or activation.activation_capture != manifest.digest
        or path not in activation.proof_refs
        or admitted.execution_proof not in activation.proof_refs
    ):
        raise _refused("recovery-original-review-source-mismatch")
    authors = implementation_participants(
        old.state, old.attempt, admitted.generation, authority_store=pin.authority_store
    )
    if authors is None:
        raise RecoveryHold("recovery-original-review-independence-unavailable")
    validate_source_review(
        capsule.record,
        capsule.files,
        ReviewBindingHistory(
            checkpoint.receipt.story,
            admitted.attempt,
            admitted.generation,
            source,
            authors,
            capsule.identities,
            capsule.source_bytes,
            retained_record_digests={
                port.record_id: sha256(capsule.record).hexdigest()
            },
            observation=capsule.observation,
        ),
        old.policy.config.review.source,
    )
    return capsule, ReadExpectation(path=path, digest=sha256(blob).hexdigest())


def classify_recovery_proof(installation, view, checkpoint) -> RecoveryMode:
    """Select one mode from the old complete prefix and exact private custody."""
    old = _original_view(view, checkpoint)
    attempt, evidence, pin = old.attempt, old.evidence, checkpoint.pin
    latest = latest_managed_pre_push(attempt)
    markers = [
        row
        for row in evidence.facts.get(LOCAL_EFFECTIVE, ())
        if (row.payload.attempt, row.payload.generation)
        == (attempt.started.attempt, attempt.generation)
    ]
    current = [
        fact
        for fact in evidence.effective_reviews.values()
        if (fact.attempt, fact.generation)
        == (attempt.started.attempt, attempt.generation)
    ]
    if not markers and not current:
        if attempt.clock_mode == "review-stopped":
            raise RecoveryHold("recovery-original-stop-unavailable")
        return RecoveryMode("rerun")
    if len(current) != 1 or latest is None or attempt.clock_mode != "review-stopped":
        raise _refused("recovery-original-managed-review-mismatch")
    activation = current[0]
    active_row = [
        row.envelope
        for row in evidence.facts.get("core.review.activated", ())
        if row.payload == activation
    ]
    if len(active_row) != 1:
        raise RecoveryHold("recovery-original-activation-unavailable")
    activated = active_row[0]
    stop_rows = [
        row
        for row in _events(old.raw)
        if row.type == "core.attempt.clock.changed"
        and row.data.get("cause_event_id") == activated.id
    ]
    if len(stop_rows) != 1:
        raise RecoveryHold("recovery-original-stop-unavailable")
    stop = stop_rows[0]
    if (
        ClockChanged.model_validate_json(dumps(stop.data)) != attempt.clocks[-1]
        or stop.operation_id != activated.operation_id
        or stop.sequence <= activated.sequence
        or any(
            row.payload.verdict == "changes"
            and row.envelope.sequence > activated.sequence
            and (row.payload.attempt, row.payload.generation)
            == (activation.attempt, activation.generation)
            for row in evidence.facts.get("core.review.recorded", ())
        )
    ):
        raise _refused("recovery-original-stop-mismatch")
    guard = prior_review_entry(old, activated.sequence)
    admitted = activation.local_candidate_admission
    if (
        admitted is None
        or guard is None
        or guard.payload.slot != "onEnter"
        or guard.payload.local_candidate_admission != admitted
        or guard.payload.source_commits is None
        or (
            guard.payload.source_commits.baseline,
            guard.payload.source_commits.candidate,
        )
        != (pin.baseline, pin.work)
        or (
            admitted.candidate.source,
            admitted.execution_id,
            admitted.binding,
            admitted.generation,
            admitted.policy_digest,
            admitted.workflow_digest,
            admitted.target,
            admitted.target_base,
        )
        != (
            pin.work,
            latest.execution_id,
            pin.binding,
            attempt.generation,
            checkpoint.receipt.policy,
            checkpoint.receipt.workflow.revision,
            pin.target.ref,
            pin.baseline,
        )
    ):
        raise _refused("recovery-original-review-entry-mismatch")
    durable = read_durable_local_effectiveness(
        installation,
        snapshot=view.snapshot,
        state=old.state,
        admitted=admitted,
        before_sequence=guard.envelope.sequence,
    )
    if durable is None or durable[0] != latest:
        raise RecoveryHold("recovery-original-effect-unavailable")
    capsule, capsule_read = _original_custody(
        installation,
        view,
        old,
        checkpoint,
        activation,
        admitted,
    )
    marker, marker_read = durable[1:]
    reads = (capsule_read, marker_read)
    refs = (guard.envelope.id, marker.id, activated.id, stop.id, activation.review_id)
    private = _private_artifacts(installation, latest.execution_id)
    if private.manifest not in (None, capsule.source_bytes):
        raise _refused("recovery-original-private-manifest-mismatch")
    if private.receipt is None:
        # The durable receipt commitment does not expose per-log digests. A stable
        # current observation can fence changes before CAS, but cannot authenticate
        # these file contents as original output without the canonical receipt.
        return RecoveryMode("rerun", refs, reads, private.observed_digests)
    exact = read_local_effectiveness(
        installation,
        snapshot=view.snapshot,
        state=old.state,
        admitted=admitted,
        before_sequence=guard.envelope.sequence,
    )
    if exact is None or exact.raw_manifest != capsule.source_bytes:
        raise _refused("recovery-original-private-receipt-mismatch")
    return RecoveryMode("restore-stopped", refs, reads, private.observed_digests)
