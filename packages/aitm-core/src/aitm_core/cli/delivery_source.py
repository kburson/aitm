"""Read the delivery source inventory from an installed trusted planning route."""

import argparse
import re
from pathlib import Path
from uuid import uuid4

from aitm_core.delivery.source_inventory import SourceInventory, read_source_inventory
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.services import preflight_policy
from aitm_core.setup.init import _active_installation
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.fetch import Freshness
from aitm_core.store.objects import GitCommandError, Repository


class DeliverySourceResult(CommandResult):
    store_uuid: str
    verified_shared_tip: str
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
    snapshot = repository.read_tree(revision)
    inventory = read_source_inventory(
        story,
        snapshot.revision,
        checked.policy.source.digest,
        lambda path: repository.read_blobs(snapshot.tree, (path,)).get(path),
    )
    return DeliverySourceResult(
        operation_id=identity,
        local=LocalOutcome.COMPLETED,
        evidence=(
            f"Delivery source inventory for story {story} at {snapshot.revision}.",
        ),
        store_uuid=installation.store.store_uuid,
        verified_shared_tip=shared.valid_tip,
        inventory=inventory,
    )
