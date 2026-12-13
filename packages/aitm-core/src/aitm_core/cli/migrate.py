"""Installed read-only legacy migration preview."""

import argparse
import json
from pathlib import Path

from aitm_core.migration.inventory import inventory_v0
from aitm_core.migration.prepare import (
    AdoptionConflict,
    adoption_installation,
    prepare_repository_adoption,
)
from aitm_core.migration.v0 import map_v0
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.migration import (
    CutoverBuildContext,
    CutoverBuilder,
    MigrationDeclarationRef,
    MigrationInventory,
)
from aitm_core.store.objects import GitCommandError, Repository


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


def _ref(branch: str) -> str:
    return branch if branch.startswith("refs/heads/") else f"refs/heads/{branch}"


def _coordinates(
    parameters: argparse.Namespace,
) -> tuple[Repository, str | None]:
    repository = Repository(Path.cwd(), "refs/heads/planning")
    installation = adoption_installation(repository)
    planning = parameters.planning_branch or (
        installation.store.planning_ref if installation is not None else repository.ref
    )
    repository = Repository(repository.root, _ref(planning))
    default = parameters.default_branch
    if default is None and installation is not None:
        default = installation.store.code_default_ref
    if default is None:
        remote_default = repository._run(
            "symbolic-ref", "-q", "refs/remotes/origin/HEAD"
        )
        observed = remote_default.stdout.decode().strip()
        if remote_default.returncode == 0 and observed.startswith(
            "refs/remotes/origin/"
        ):
            default = observed.removeprefix("refs/remotes/origin/")
    return repository, _ref(default) if default is not None else None


def _prepare(parameters: argparse.Namespace) -> CommandResult:
    if parameters.expected_tip is None or parameters.tip is not None:
        return CommandResult(
            operation_id="migrate-v0",
            local=LocalOutcome.REFUSED,
            evidence=("Prepare requires --expected-tip COMMIT.",),
        )
    try:
        repository, default = _coordinates(parameters)
        if default is None:
            return CommandResult(
                operation_id="migrate-v0",
                local=LocalOutcome.REFUSED,
                evidence=("Select --default-branch for this repository.",),
            )
        proposal = prepare_repository_adoption(
            repository,
            parameters.expected_tip,
            code_ref=default,
            template_path=parameters.config_template,
            retained_path=parameters.retained_proposal,
            deviations=tuple(parameters.allow_deviation),
        )
    except AdoptionConflict as error:
        return CommandResult(
            operation_id="migrate-v0",
            local=LocalOutcome.CONFLICT,
            evidence=(str(error),),
        )
    except (GitCommandError, OSError, ValueError):
        return CommandResult(
            operation_id="migrate-v0",
            local=LocalOutcome.INTEGRITY_ERROR,
            evidence=(
                "Could not prepare legacy adoption from the selected references and configuration.",
            ),
        )
    return CommandResult(
        operation_id=proposal.adoption_id,
        local=LocalOutcome.CONFLICT
        if proposal.renewal_required
        else LocalOutcome.COMPLETED,
        evidence=(proposal.model_dump_json(by_alias=True, indent=2),),
        recovery="Commit a renewed adoption declaration for the observed tip."
        if proposal.renewal_required
        else None,
    )


def _apply(parameters: argparse.Namespace) -> CommandResult:
    from aitm_core.migration.apply import apply_installed_cutover
    from aitm_core.store.git_backend import ValidationRejected

    if parameters.expected_tip is None or parameters.tip is not None:
        return CommandResult(
            operation_id="migrate-v0",
            local=LocalOutcome.REFUSED,
            evidence=("Apply requires --expected-tip COMMIT.",),
        )
    try:
        repository, default = _coordinates(parameters)
        if default is None:
            return CommandResult(
                operation_id="migrate-v0",
                local=LocalOutcome.REFUSED,
                evidence=("Select --default-branch for this repository.",),
            )
        result = apply_installed_cutover(repository, parameters.expected_tip, default)
    except (AdoptionConflict, ValidationRejected) as error:
        return CommandResult(
            operation_id="migrate-v0",
            local=LocalOutcome.CONFLICT,
            evidence=(str(error),),
        )
    except (GitCommandError, OSError, ValueError):
        return CommandResult(
            operation_id="migrate-v0",
            local=LocalOutcome.INTEGRITY_ERROR,
            evidence=(
                "The exact committed cutover input or result could not be validated.",
            ),
        )
    return CommandResult(
        operation_id=result.migration_id,
        local=LocalOutcome.COMPLETED,
        publication=result.publication,
        evidence=(result.model_dump_json(indent=2),),
        recovery="Rerun apply with the same expected tip to verify publication."
        if result.publication == PublicationOutcome.PENDING
        else None,
    )


def handle(path: tuple[str, ...], arguments: tuple[str, ...]) -> CommandResult:
    """Inventory or prepare a pinned legacy source without writing its ref."""
    parser = argparse.ArgumentParser(
        prog="aitm migrate v0", exit_on_error=False, add_help=False
    )
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--prepare", action="store_true")
    mode.add_argument("--apply", action="store_true")
    parser.add_argument("--tip")
    parser.add_argument("--expected-tip")
    parser.add_argument("--default-branch")
    parser.add_argument("--planning-branch")
    parser.add_argument("--config-template", type=Path)
    parser.add_argument("--retained-proposal", type=Path)
    parser.add_argument("--allow-deviation", action="append", default=[])
    try:
        parameters = parser.parse_args(arguments)
    except argparse.ArgumentError:
        return CommandResult(
            operation_id="migrate-v0",
            local=LocalOutcome.REFUSED,
            evidence=(
                "Use migrate v0 --dry-run --tip COMMIT or --prepare/--apply --expected-tip COMMIT.",
            ),
        )
    if parameters.prepare:
        return _prepare(parameters)
    if parameters.apply:
        return _apply(parameters)
    if parameters.tip is None or parameters.expected_tip is not None:
        return CommandResult(
            operation_id="migrate-v0",
            local=LocalOutcome.REFUSED,
            evidence=("Dry run requires --tip COMMIT.",),
        )
    try:
        repository, default = _coordinates(parameters)
        inventory = inventory_v0(parameters.tip, reader=repository)
        report = describe_migration(inventory)
        if default is not None and not any(
            row["affected_operation"] == "cutover"
            for row in report["deviations"]["required"]
        ):
            from aitm_core.migration.apply import cutover_preview

            bound = cutover_preview(repository, inventory, default)
            if bound is not None:
                builder, declaration, context = bound
                report = describe_migration(
                    inventory,
                    declaration=declaration,
                    build_context=context,
                    builder=builder,
                )
    except (GitCommandError, OSError, ValueError):
        return CommandResult(
            operation_id="migrate-v0",
            local=LocalOutcome.INTEGRITY_ERROR,
            evidence=("Could not read an exact, valid legacy planning commit.",),
        )
    return CommandResult(
        operation_id=f"migrate-v0:{inventory.input_tip}",
        local=LocalOutcome.COMPLETED,
        evidence=(json.dumps(report, ensure_ascii=False, indent=2),),
    )
