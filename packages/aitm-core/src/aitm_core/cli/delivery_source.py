"""Read the delivery source inventory from an installed trusted planning route."""

import argparse
import re
from hashlib import sha256
from pathlib import Path
from uuid import uuid4

from aitm_core.delivery.record import delivery_proof_path
from aitm_core.delivery.source_inventory import SourceInventory, read_source_inventory
from aitm_core.machine.profile import load_profile
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.models.events import validate_envelope
from aitm_core.models.operations import AuthorityOrigin, story_event_path
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _active_installation
from aitm_core.signoff import _close_path
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.fetch import Freshness, _code_pin
from aitm_core.store.git_backend import _Record, _record_path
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
    checked = preflight_policy(installation)
    shared = checked.views.shared
    if (
        checked.outcome != LocalOutcome.COMPLETED
        or checked.policy is None
        or checked.views.code_freshness != Freshness.FRESH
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
