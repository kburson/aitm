"""Read the delivery source inventory from an installed trusted planning route."""

import argparse
import re
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path, PurePosixPath
from uuid import uuid4

from aitm_core.delivery.dispatch_ledger import DispatchHold
from aitm_core.delivery.dispatch_planning import verify_dispatch_origin
from aitm_core.delivery.hosted_enrollment import (
    HostedEnrollment,
    scoped_hosted_enrollment_paths,
    verify_enrollment_origin,
)
from aitm_core.delivery.hosted_receipt import HostedValidationReceipt
from aitm_core.delivery.proofs import VerifiedDeliveryProof
from aitm_core.delivery.record import delivery_proof_path
from aitm_core.delivery.source_inventory import SourceInventory, read_source_inventory
from aitm_core.machine.profile import load_profile
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.models.events import validate_envelope
from aitm_core.models.operations import AuthorityOrigin, story_event_path
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _active_installation
from aitm_core.signoff import CloseReceipt, _close_path
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.fetch import Freshness, _code_pin
from aitm_core.store.git_backend import _Record, _record_path
from aitm_core.store.installation import Installation
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.validation import validate_history


class DeliverySourceResult(CommandResult):
    store_uuid: str
    verified_shared_tip: str
    workflow_id: str
    workflow_digest: str
    terminal_publication_commit: str | None
    inventory: SourceInventory


def handle(route: tuple[str, ...], arguments: tuple[str, ...]) -> CommandResult:
    identity = uuid4().hex
    parser = argparse.ArgumentParser(
        prog="aitm evidence delivery-source", exit_on_error=False
    )
    parser.add_argument("story", type=int)
    parser.add_argument("--commit")
    try:
        options = parser.parse_args(arguments)
        if (
            options.story < 1
            or options.commit is not None
            and not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", options.commit)
        ):
            raise ValueError(
                "Select a positive story and optional exact commit object."
            )
        return _read(identity, options.story, options.commit)
    except (ValueError, argparse.ArgumentError) as error:
        return CommandResult(
            operation_id=identity, local=LocalOutcome.REFUSED, evidence=(str(error),)
        )
    except (OSError, GitCommandError) as error:
        return CommandResult(
            operation_id=identity,
            local=LocalOutcome.UNAVAILABLE,
            evidence=(str(error),),
        )


def _read(identity: str, story: int, requested: str | None) -> CommandResult:
    installation, _ = _active_installation(
        Repository(Path.cwd(), "refs/heads/aitm-source-probe")
    )
    return _read_installed(installation, identity, story, requested)


def _read_installed(
    installation,
    identity: str,
    story: int,
    requested: str | None,
    *,
    allow_local_hosted_policy: bool = False,
) -> CommandResult:
    checked = preflight_policy(installation)
    shared = checked.views.shared
    code_is_admitted = checked.views.code_freshness == Freshness.FRESH
    if (
        allow_local_hosted_policy
        and checked.views.code_freshness == Freshness.LOCAL_ONLY
        and checked.policy is not None
    ):
        local = checked.views.local
        code_is_admitted = (
            installation.code_remote is None
            and installation.code_remote_ref is None
            and not checked.policy.writes_fenced
            and (local.ref, local.remote, local.observed_commit)
            == (installation.store.code_default_ref, None, checked.policy.revision)
        )
    if (
        checked.outcome != LocalOutcome.COMPLETED
        or checked.policy is None
        or not code_is_admitted
        or shared is None
        or shared.status != ContinuityStatus.VERIFIED
        or shared.valid_tip is None
    ):
        return CommandResult(
            operation_id=identity,
            local=LocalOutcome.UNAVAILABLE,
            evidence=("Verified shared planning and code policy are required.",),
        )
    repository = installation.repository
    revision = requested or shared.valid_tip
    root = installation.store.root_commit
    if revision != shared.valid_tip and (
        repository.is_ancestor(revision, shared.valid_tip) is not True
        or revision != root
        and repository.is_ancestor(root, revision) is not True
    ):
        return CommandResult(
            operation_id=identity,
            local=LocalOutcome.REFUSED,
            evidence=("Requested commit is outside verified shared planning history.",),
        )
    if requested is not None and revision != shared.valid_tip:
        admitted = _code_pin(repository, checked.policy.revision)
        validator = installation.store.model_copy(update={"code_default_ref": admitted})
        if repository.resolve_commit_ref(admitted) != checked.policy.revision:
            raise ValueError("Validated code pin is unavailable.")
        historical = validate_history(validator, revision, repository=repository)
        if historical.outcome != LocalOutcome.COMPLETED or historical.tip != revision:
            return CommandResult(
                operation_id=identity,
                local=LocalOutcome.INTEGRITY_ERROR
                if historical.outcome == LocalOutcome.COMPLETED
                else historical.outcome,
                evidence=(
                    "The selected historical snapshot lacks independent admission.",
                    historical.reason or "Historical validation failed.",
                ),
            )
    profile = load_profile(checked.policy)
    snapshot = repository.read_tree(revision)
    inventory = read_source_inventory(
        story,
        snapshot.revision,
        checked.policy.source.digest,
        lambda path: repository.read_blobs(snapshot.tree, (path,)).get(path),
    )
    origin = _terminal_origin(repository, snapshot, inventory)
    if inventory.terminal is not None and origin is None:
        inventory = inventory.model_copy(
            update={
                "terminal": None,
                "missing": (*inventory.missing, "terminal-publication"),
            }
        )
    return DeliverySourceResult(
        operation_id=identity,
        local=LocalOutcome.COMPLETED,
        evidence=(
            f"Delivery source inventory for story {story} at {snapshot.revision}.",
        ),
        store_uuid=installation.store.store_uuid,
        verified_shared_tip=shared.valid_tip,
        workflow_id=profile.id,
        workflow_digest=profile.source.digest,
        terminal_publication_commit=origin,
        inventory=inventory,
    )


def _terminal_origin(repository, snapshot, inventory: SourceInventory) -> str | None:
    terminal = inventory.terminal
    if terminal is None:
        return None
    record_path = _record_path(terminal.operation)
    close_path = _close_path(inventory.story, terminal.operation)
    proof_path = delivery_proof_path(inventory.story, terminal.delivery_proof_digest)
    journal_path = story_event_path(inventory.story)
    current = repository.read_blobs(snapshot.tree, (record_path, journal_path))
    raw = current.get(record_path)
    if raw is None:
        return None
    try:
        record = _Record.model_validate_json(raw)
        if (
            record.command.operation_id != terminal.operation
            or record.command.local != LocalOutcome.COMPLETED
            or record.authorization is None
            or not record.authorization.allowed
            or record.authorization.origin != AuthorityOrigin.REGISTERED
            or record.authorization.extension is not None
        ):
            return None
        origin = repository.record_origin(snapshot, record_path)
        if repository.parent(origin) != record.base:
            return None
        original = repository.read_blobs(
            origin.tree, (record_path, close_path, journal_path, proof_path)
        )
        parent = repository.read_tree(record.base)
        previous = repository.read_blobs(
            parent.tree, (record_path, close_path, journal_path, proof_path)
        )
        journal, close = original.get(journal_path), original.get(close_path)
        full = current.get(journal_path)
        before = previous.get(journal_path)
        if (
            not full
            or not before
            or not journal
            or not close
            or previous.get(record_path) is not None
            or previous.get(close_path) is not None
            or previous.get(proof_path) is None
            or previous.get(proof_path) != original.get(proof_path)
            or original.get(record_path) != raw
            or sha256(close).hexdigest() != terminal.close_receipt_digest
            or not full.startswith(journal)
            or not journal.startswith(before)
        ):
            return None
        events = [
            validate_envelope(line)
            for line in journal[len(before) :].splitlines(keepends=True)
        ]
        native_batch = tuple(
            row.type for row in events if row.type != "core.action.pending"
        )
        if (
            native_batch
            != (
                "core.signoff.recorded",
                "core.outcome.recorded",
                "core.state.changed",
                "core.attempt.closed",
                "core.attempt.clock.changed",
                "core.session.ended",
            )
            or any(row.operation_id != terminal.operation for row in events)
            or not any(
                row.id == terminal.event and row.type == "core.state.changed"
                for row in events
            )
        ):
            return None
        original_inventory = read_source_inventory(
            inventory.story,
            origin.revision,
            inventory.policy,
            lambda path: repository.read_blobs(origin.tree, (path,)).get(path),
        )
        if original_inventory.terminal == terminal:
            return origin.revision
    except (ValueError, OSError, GitCommandError):
        return None
    return None


@dataclass(frozen=True, slots=True)
class HostedCloseSource:
    installation: Installation
    store: str
    workflow: str
    origin: str
    inventory: SourceInventory
    enrollment: HostedEnrollment
    close: CloseReceipt
    receipt: HostedValidationReceipt
    review_id: str
    source_blobs: dict[str, bytes]


def read_hosted_close(
    story: int,
    *,
    installation: Installation | None = None,
    requested: str | None = None,
) -> HostedCloseSource:
    """Read exact hosted terminal evidence using installed shared planning authority."""
    if installation is None:
        installation, _ = _active_installation(
            Repository(Path.cwd(), "refs/heads/aitm-source-probe")
        )
    result = _read_installed(
        installation, uuid4().hex, story, requested, allow_local_hosted_policy=True
    )
    if not isinstance(result, DeliverySourceResult):
        raise DispatchHold("Verified shared planning and code policy are required.")
    terminal = result.inventory.terminal
    origin = result.terminal_publication_commit
    if terminal is None or origin is None or result.inventory.missing:
        raise DispatchHold(
            "The verified current cycle has no complete original native Close."
        )
    repo = installation.repository
    tree = repo.read_tree(origin).tree
    current = repo.read_tree(result.verified_shared_tip).tree
    journal = story_event_path(story)
    close_path = _close_path(story, terminal.operation)
    proof_path = delivery_proof_path(story, terminal.delivery_proof_digest)
    root = PurePosixPath(journal).parent
    cycle = result.inventory.cycle_first_sequence
    paths = scoped_hosted_enrollment_paths(repo, tree, story, cycle)
    if (
        len(paths) != 1
        or scoped_hosted_enrollment_paths(repo, current, story, cycle) != paths
    ):
        raise DispatchHold(
            "The original native Close requires exactly one hosted enrollment."
        )
    (enrollment_path,) = paths
    raw = _exact_hosted_blobs(
        repo, tree, current, (close_path, proof_path, enrollment_path)
    )
    close = CloseReceipt.model_validate_json(raw[close_path])
    proof = VerifiedDeliveryProof.model_validate_json(raw[proof_path])
    enrollment = HostedEnrollment.model_validate_json(raw[enrollment_path])
    binding = proof.hosted_validation
    if (
        close.content != raw[close_path]
        or sha256(raw[close_path]).hexdigest() != terminal.close_receipt_digest
        or close.delivery_digest != terminal.delivery_proof_digest
        or proof.content != raw[proof_path]
        or proof.digest != terminal.delivery_proof_digest
        or binding is None
        or f"hosted-validation:{binding.digest}" not in close.proof_refs
        or enrollment.content != raw[enrollment_path]
        or enrollment.path != enrollment_path
        or enrollment.store != result.store_uuid
        or enrollment.policy != result.inventory.policy
        or enrollment.core_workflow != result.workflow_digest
        or not enrollment.matches(binding.receipt.sent.claim.scope)
    ):
        raise DispatchHold(
            "The exact native Close, delivery proof and hosted enrollment disagree."
        )
    sent = binding.receipt.sent
    dispatch_path = f"{root}/evidence/hosted-dispatch/{enrollment.operation}.json"
    raw.update(_exact_hosted_blobs(repo, tree, current, (dispatch_path, close.retro)))
    if raw[dispatch_path] != sent.model_dump_json().encode():
        raise DispatchHold(
            "The original native Close does not retain the exact sent claim."
        )
    snapshot = repo.read_tree(origin)
    enrollment_origin = verify_enrollment_origin(repo, snapshot, enrollment)
    dispatch_origin = verify_dispatch_origin(repo, snapshot, sent)
    proof_origin = repo.record_origin(snapshot, proof_path)
    if not (
        enrollment_origin.revision != dispatch_origin.revision != proof_origin.revision
        and repo.is_ancestor(enrollment_origin.revision, dispatch_origin.revision)
        is True
        and repo.is_ancestor(dispatch_origin.revision, proof_origin.revision) is True
    ):
        raise DispatchHold(
            "Hosted enrollment, send and delivery proof lack prospective custody."
        )
    inventory = read_source_inventory(
        story,
        origin,
        result.inventory.policy,
        lambda path: repo.read_blobs(tree, (path,)).get(path),
    )
    before = repo.read_tree(enrollment.planning_commit)
    before_pickup = read_source_inventory(
        story,
        before.revision,
        enrollment.policy,
        lambda path: repo.read_blobs(before.tree, (path,)).get(path),
    )
    enrolled_journal = repo.read_blobs(before.tree, (journal,)).get(journal)
    closed_journal = repo.read_blobs(tree, (journal,)).get(journal)
    if (
        inventory.terminal != terminal
        or inventory.missing
        or before_pickup.cycle_first_sequence != inventory.cycle_first_sequence
        or before_pickup.lifecycle_state not in {"ready-for-plan", "ready-for-planning"}
        or "pickup" not in before_pickup.missing
        or not enrolled_journal
        or not closed_journal
        or not closed_journal.startswith(enrolled_journal)
    ):
        raise DispatchHold(
            "Original native lifecycle does not match the pre-pickup enrollment."
        )
    current_journal = repo.read_blobs(current, (journal,)).get(journal)
    if (
        current_journal is None
        or sha256(current_journal).hexdigest() != result.inventory.journal_sha256
    ):
        raise DispatchHold("Native source journal changed during verified readback.")
    raw[journal] = current_journal
    return HostedCloseSource(
        installation,
        result.store_uuid,
        result.workflow_digest,
        origin,
        inventory,
        enrollment,
        close,
        binding.receipt,
        proof.review.review_id,
        raw,
    )


def _exact_hosted_blobs(
    repo, original: str, current: str, paths: tuple[str, ...]
) -> dict[str, bytes]:
    original_blobs = repo.read_blobs(original, paths)
    current_blobs = repo.read_blobs(current, paths)
    result = {}
    for path in paths:
        data = original_blobs.get(path)
        if (
            data is None
            or data != current_blobs.get(path)
            or not repo.has_regular_blob(original, path)
            or not repo.has_regular_blob(current, path)
        ):
            raise DispatchHold(
                "Verified planning changed an original native Close dependency."
            )
        result[path] = data
    return result
