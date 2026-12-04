"""Installed planning-history inspection commands."""

import argparse
from pathlib import Path
from uuid import uuid4

from aitm_core.models.common import (
    CommandResult,
    LocalOutcome,
    StoreAnchor,
)
from aitm_core.store.gate import COOPERATIVE_LIMIT
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.state_filesystem import STATE_FILESYSTEM
from aitm_core.store.validation import validate_history


def handle(route: tuple[str, ...], arguments: tuple[str, ...]) -> CommandResult:
    identity = uuid4().hex
    repairing = route == ("planning", "repair")
    parser = argparse.ArgumentParser(
        prog=f"aitm planning {route[-1]}", exit_on_error=False
    )
    if repairing:
        parser.add_argument("--expected-tip", required=True)
    parser.add_argument("--anchor", type=Path)
    parser.add_argument("--repository", type=Path, default=Path.cwd())
    parser.add_argument("--tip")
    parser.add_argument("--refresh", action="store_true")
    parser.add_argument("--installation", type=Path)
    try:
        options = parser.parse_args(arguments)
        if options.anchor is None:
            return CommandResult(
                operation_id=identity,
                local=LocalOutcome.UNAVAILABLE,
                evidence=(
                    "Supply the trusted store anchor with --anchor.",
                    COOPERATIVE_LIMIT,
                ),
            )
        anchor = StoreAnchor.model_validate_json(STATE_FILESYSTEM.read(options.anchor))
        repository = Repository(options.repository, anchor.planning_ref)
        if repairing:
            from aitm_core.services import load_installation
            from aitm_core.store.repair import RepairConflict, repair

            installation = load_installation(repository, anchor, options.installation)
            try:
                return repair(installation, options.expected_tip).command
            except RepairConflict as error:
                return CommandResult(
                    operation_id=identity,
                    local=LocalOutcome.CONFLICT,
                    evidence=(str(error),),
                )
        if options.refresh:
            return _refresh_validation(identity, repository, anchor, options)
        tip = options.tip or repository.tip().revision
        report = validate_history(anchor, tip, repository=repository)
    except (argparse.ArgumentError, ValueError) as error:
        return CommandResult(
            operation_id=identity,
            local=LocalOutcome.INTEGRITY_ERROR,
            evidence=(str(error),),
        )
    except (GitCommandError, OSError) as error:
        return CommandResult(
            operation_id=identity,
            local=LocalOutcome.UNAVAILABLE,
            evidence=(str(error),),
        )
    message = report.reason or f"Validated planning history at {report.tip}."
    return CommandResult(
        operation_id=identity,
        local=report.outcome,
        evidence=(message, COOPERATIVE_LIMIT),
    )


def _refresh_validation(
    identity: str,
    repository: Repository,
    anchor: StoreAnchor,
    options: argparse.Namespace,
) -> CommandResult:
    from aitm_core.services import load_installation, preflight_policy

    installation = load_installation(repository, anchor, options.installation)
    preflight = preflight_policy(installation)
    views = preflight.views
    evidence = (*preflight.evidence, COOPERATIVE_LIMIT)
    if preflight.outcome != LocalOutcome.COMPLETED:
        return CommandResult(
            operation_id=identity,
            local=preflight.outcome,
            publication=preflight.publication,
            evidence=evidence,
        )
    admitted = installation.policy_ref(views.local)
    tip = options.tip or views.planning.observed_commit
    if admitted is None or tip is None:
        return CommandResult(
            operation_id=identity,
            local=LocalOutcome.UNAVAILABLE,
            publication=preflight.publication,
            evidence=(*evidence, "No admitted code and planning view is available."),
        )
    validator_anchor = anchor.model_copy(update={"code_default_ref": admitted})
    report = validate_history(validator_anchor, tip, repository=repository)
    message = report.reason or f"Validated planning history at {report.tip}."
    return CommandResult(
        operation_id=identity,
        local=report.outcome,
        publication=preflight.publication,
        evidence=(*evidence, message),
    )
