"""Installed read-only legacy migration preview."""

import argparse
import json

from aitm_core.migration.inventory import inventory_v0
from aitm_core.migration.v0 import map_v0
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.models.migration import (
    CutoverBuildContext,
    CutoverBuilder,
    MigrationDeclarationRef,
    MigrationInventory,
)
from aitm_core.store.objects import GitCommandError


def describe_migration(
    inventory: MigrationInventory,
    *,
    declaration: MigrationDeclarationRef | None = None,
    build_context: CutoverBuildContext | None = None,
    builder: CutoverBuilder | None = None,
) -> dict[str, object]:
    """Describe the observed input or preview an exact declaration with the bound builder."""
    mapped = map_v0(inventory)
    predicted: dict[str, object] = {
        "status": "unavailable",
        "payload_tree_hash": None,
    }
    if declaration is not None and declaration.input_tip != inventory.input_tip:
        raise ValueError("migration declaration does not bind the exact input tip")
    cutover_blocked = any(
        item.affected_operation == "cutover" for item in mapped.blockers
    )
    if declaration and build_context and builder and not cutover_blocked:
        preview = builder.preview(inventory, declaration, build_context)
        predicted = {
            "status": "available",
            "payload_tree_hash": preview.payload_tree_hash,
            "file_hashes": preview.file_hashes,
        }
    return {
        "input_tip": inventory.input_tip,
        "legacy_root": inventory.legacy_root,
        "input_tree": inventory.input_tree,
        "inventory": {
            "files": [file.model_dump(mode="json") for file in inventory.files],
            "shapes": [shape.model_dump(mode="json") for shape in inventory.shapes],
            "story_count": len(inventory.headers),
            "event_count": len(inventory.records),
        },
        "transformations": {
            "story_count": len(mapped.stories),
            "event_count": len(mapped.events),
            "reciprocal_dependencies": len(mapped.dependencies),
            "reciprocal_parentage": len(mapped.parentage),
            "resolved_plan_entry_aliases": len(mapped.issuance_aliases),
            "kind_backfills": sum(
                getattr(story.kind, "basis", None) == "header-backfill"
                for story in mapped.stories
            ),
        },
        "deviations": {
            "opaque_event_count": len(mapped.opaque),
            "unverified_actor_count": sum(
                event.actor is None for event in mapped.events
            ),
            "unresolved_worktree_count": sum(
                story.legacy_host_association == "unresolved"
                for story in mapped.stories
            ),
            "required": [
                blocker.model_dump(mode="json", exclude_none=True)
                for blocker in mapped.blockers
            ],
        },
        "predicted_output": predicted,
    }


def handle(path: tuple[str, ...], arguments: tuple[str, ...]) -> CommandResult:
    """Inventory a pinned legacy planning commit without writing repository state."""
    parser = argparse.ArgumentParser(prog="aitm migrate v0", exit_on_error=False)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--tip", required=True)
    try:
        parameters = parser.parse_args(arguments)
    except argparse.ArgumentError:
        return CommandResult(
            operation_id="migrate-v0",
            local=LocalOutcome.REFUSED,
            evidence=("Expected migrate v0 --dry-run --tip COMMIT.",),
        )
    if not parameters.dry_run:
        return CommandResult(
            operation_id="migrate-v0",
            local=LocalOutcome.REFUSED,
            evidence=("Legacy migration currently exposes only --dry-run.",),
        )
    try:
        inventory = inventory_v0(parameters.tip)
    except (GitCommandError, OSError, ValueError):
        return CommandResult(
            operation_id="migrate-v0",
            local=LocalOutcome.INTEGRITY_ERROR,
            evidence=("Could not read an exact, valid legacy planning commit.",),
        )
    report = describe_migration(inventory)
    return CommandResult(
        operation_id=f"migrate-v0:{inventory.input_tip}",
        local=LocalOutcome.COMPLETED,
        evidence=(json.dumps(report, ensure_ascii=False, indent=2),),
    )
