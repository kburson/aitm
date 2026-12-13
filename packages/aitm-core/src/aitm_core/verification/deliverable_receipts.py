"""Authenticate effective Spike runs from an exact retained planning snapshot."""

from hashlib import sha256
from pathlib import Path
from re import fullmatch

from aitm_core.events import UnavailableReducer, core_reducers, fold
from aitm_core.models.attempts import AttemptRecord, ExecutionRecorded
from aitm_core.models.common import LocalOutcome
from aitm_core.models.operations import story_event_path
from aitm_core.models.verification import (
    CaptureManifest,
    DeliverableVerificationSubject,
)
from aitm_core.reducers.evidence import deliverable_participants
from aitm_core.rules.trips import current_attempt
from aitm_core.services import preflight_policy
from aitm_core.setup.journal import state_directory
from aitm_core.store.backend import Snapshot
from aitm_core.store.installation import Installation
from aitm_core.store.objects import GitCommandError
from aitm_core.store.workspace import read_stable_workspace
from aitm_core.verification.checks import pin_deliverable_subject
from aitm_core.verification.lanes import capture_command, managed_command_args
from aitm_core.verification.receipts import VerificationReceipt, qualified_capture_bytes
from aitm_core.verification.spend import CheckSpend, check_spend


def current_check(
    installation: Installation,
    snapshot: Snapshot,
    subject: DeliverableVerificationSubject,
    policy_digest: str,
) -> tuple[AttemptRecord, CheckSpend]:
    repository, store = installation.repository, installation.store
    if (
        repository.ref != store.planning_ref
        or repository.read_tree(snapshot.revision) != snapshot
    ):
        raise ValueError("The deliverable check requires an exact planning snapshot.")
    path = story_event_path(subject.story)
    raw = repository.read_blobs(snapshot.tree, (path,))[path]
    if not raw:
        raise ValueError("The Spike attempt history is unavailable.")
    state = fold(raw.splitlines(keepends=True), core_reducers())
    attempt = current_attempt(state)
    if (
        attempt is None
        or attempt.closed
        or (
            attempt.started.attempt,
            attempt.generation,
            attempt.binding,
            attempt.source,
        )
        != (subject.attempt, subject.generation, subject.binding, subject.source)
    ):
        raise ValueError("The current Spike attempt differs from the managed check.")
    if (
        deliverable_participants(
            state,
            attempt,
            subject.generation,
            authority_store=store.store_uuid,
            authority_ref=store.planning_ref,
        )
        is None
    ):
        raise ValueError("The current Spike participant authority is unavailable.")
    pin_deliverable_subject(repository, snapshot, state, subject, policy_digest)
    slot = subject.slot(store.store_uuid, store.planning_ref, policy_digest)
    return attempt, check_spend(
        state, attempt, slot, store=store.store_uuid, ref=store.planning_ref
    )


def _launch_matches(receipt: VerificationReceipt, command: str) -> bool:
    size = len(managed_command_args(command)) + 7
    argv = receipt.command
    if len(argv) < size:
        return False
    prefix, invocation = argv[:-size], argv[-size:]
    installer = Path(invocation[0])
    if not installer.is_absolute() or invocation != capture_command(command, installer):
        return False
    if receipt.selected_assurance == "captured-export":
        return not prefix
    return bool(
        prefix
        and Path(prefix[0]).is_absolute()
        and (
            len(prefix) == 3
            and prefix[1] == "-p"
            or len(prefix) > 3
            and prefix[-3] == "--chdir"
            and Path(prefix[-2]).is_absolute()
            and prefix[-1] == "--"
        )
    )


def read_observed_deliverable_receipt(
    installation: Installation,
    execution: ExecutionRecorded,
    subject: DeliverableVerificationSubject,
    policy_digest: str,
) -> VerificationReceipt | None:
    """Check the exact observed bytes. Effectiveness is a separate authority fact."""
    identity = execution.execution_id
    if fullmatch(r"[0-9a-f]{64}", identity) is None:
        return None
    root = state_directory(installation.repository) / "verification" / "runs"
    try:
        proof = read_stable_workspace(root, f"{identity}/receipt.json")[0]
        content = read_stable_workspace(root, f"{identity}/manifest.json")[0]
        receipt = VerificationReceipt.model_validate_json(proof)
        if (
            receipt.request.deliverable_subject != subject
            or qualified_capture_bytes(
                receipt,
                content,
                execution,
                story=subject.story,
                policy=policy_digest,
            )
            is None
            or CaptureManifest.model_validate_json(content).deliverable
            != subject.pin.artifact
            or not _launch_matches(receipt, subject.command)
        ):
            return None
        for name, expected in (
            ("stdout.log", receipt.stdout_sha256),
            ("stderr.log", receipt.stderr_sha256),
        ):
            data = read_stable_workspace(root, f"{identity}/{name}")[0]
            if sha256(data).hexdigest() != expected:
                return None
        return receipt
    except (OSError, ValueError):
        return None


def read_deliverable_verification_receipt(
    installation: Installation,
    *,
    snapshot: Snapshot,
    subject: DeliverableVerificationSubject,
    policy_digest: str,
    proof: str,
) -> VerificationReceipt | None:
    """Resolve an effective run from the current holder and latest retained ordinal."""
    if fullmatch(r"verification-receipt:[0-9a-f]{64}", proof) is None:
        return None
    try:
        if installation.store.planning_remote is not None:
            accepted = preflight_policy(installation, cached=True)
            shared = accepted.views.shared
            if (
                accepted.outcome != LocalOutcome.COMPLETED
                or accepted.policy is None
                or accepted.policy.source.digest != policy_digest
                or shared is None
                or shared.valid_tip != snapshot.revision
                or accepted.views.planning.observed_commit != snapshot.revision
            ):
                return None
        _attempt, spend = current_check(installation, snapshot, subject, policy_digest)
        marker, observed = spend.effective, spend.latest
        if (
            marker is None
            or observed is None
            or marker.receipt_proof != proof
            or marker.policy_digest != policy_digest
        ):
            return None
        return read_observed_deliverable_receipt(
            installation, observed, subject, policy_digest
        )
    except (OSError, ValueError, GitCommandError, UnavailableReducer):
        return None
