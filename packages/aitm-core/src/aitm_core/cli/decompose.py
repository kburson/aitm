"""Installed plan-entry issuance and scoped reconciliation."""

import argparse
from pathlib import Path
from uuid import uuid4

from aitm_core.cli.stories import ScopedIssuer, _external, _unavailable
from aitm_core.decompose import (
    MissingDependency,
    install_entry_finalizer,
    prepare_entry,
    reconcile_decomposition,
    source_pin,
)
from aitm_core.decomposition import DecompositionUnavailable
from aitm_core.graduation import GraduationConflict, GraduationService
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.events import EventActor
from aitm_core.models.operations import OperationOwner
from aitm_core.providers.backlog import LocalGraduationAuthority
from aitm_core.providers.identity import (
    IdentityAuthority,
    IdentityConflict,
    IdentityProvider,
)
from aitm_core.providers.local import LocalBacklog
from aitm_core.relationships import GraphConflict
from aitm_core.setup.init import _active_installation
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.workspace import BindingConflict


class EntryCommand(CommandResult):
    issue: int | None = None
    source_pin: str | None = None


def handle(
    route: tuple[str, ...],
    arguments: tuple[str, ...],
    *,
    identity_provider: IdentityProvider | None = None,
    plan_entry_issuer: ScopedIssuer | None = None,
    local_authority: LocalGraduationAuthority | None = None,
) -> CommandResult:
    reconcile = route == ("decompose", "reconcile")
    parser = argparse.ArgumentParser(
        prog="aitm " + " ".join(route), exit_on_error=False
    )
    parser.add_argument("story", type=int)
    parser.add_argument("--expected-plan", required=True)
    if reconcile:
        parser.add_argument("--expected-source", required=True)
    else:
        parser.add_argument("--entry", required=True)
        parser.add_argument("--target")
    operation_id = uuid4().hex
    try:
        args = parser.parse_args(arguments)
        installation, _ = _active_installation(
            Repository(Path.cwd(), "refs/heads/aitm-graduation-probe")
        )
        service = install_entry_finalizer(
            GraduationService(
                installation,
                OperationOwner(actor=EventActor(kind="tool", harness="aitm-cli")),
            )
        )
        if plan_entry_issuer is not None:
            if (
                reconcile
                or installation.issuer.backlog == "local"
                or local_authority is not None
                or identity_provider is not None
            ):
                return _unavailable(operation_id)
            identity_provider = plan_entry_issuer
        if reconcile:
            applied, current = reconcile_decomposition(
                service,
                args.story,
                args.expected_source,
                args.expected_plan,
                operation_id,
            )
            return EntryCommand(
                **applied.command.model_dump(),
                issue=args.story,
                source_pin=source_pin(current),
            )
        if local_authority is None and identity_provider is None:
            if installation.issuer.backlog != "local":
                raise DecompositionUnavailable(
                    "The installed graduation authority is unavailable."
                )
            local_authority = LocalBacklog(service)
        target = DeliveryTarget(
            repository=installation.code_repository,
            ref=args.target
            or installation.code_remote_ref
            or installation.store.code_default_ref,
        )
        source, intent, finalization, existing = prepare_entry(
            service,
            args.story,
            args.entry,
            args.expected_plan,
            operation_id,
            target,
        )
        if (
            plan_entry_issuer is not None
            and plan_entry_issuer.allows(intent) is not True
        ):
            return _unavailable(operation_id)
        if existing is not None:
            return EntryCommand(
                operation_id=operation_id,
                local=LocalOutcome.COMPLETED,
                issue=existing.issue.number,
                source_pin=source_pin(source),
                evidence=("The existing plan entry is current.",),
            )
        if local_authority is not None:
            result = local_authority.graduate(intent, finalization)
            command, issue = (
                result.command,
                result.issue.number if result.issue else None,
            )
        else:
            assert identity_provider is not None
            authority = IdentityAuthority(installation, identity_provider)
            external = _external(service, authority, authority.reserve_identity(intent))
            command, issue = external, external.issue
        return EntryCommand(
            **command.model_dump(exclude={"issue"}),
            issue=issue,
            source_pin=source_pin(source),
        )
    except MissingDependency as error:
        return CommandResult(
            operation_id=operation_id,
            local=LocalOutcome.UNAVAILABLE,
            pending=error.entries,
            evidence=(str(error),),
        )
    except (
        GraduationConflict,
        GraphConflict,
        BindingConflict,
        IdentityConflict,
    ) as error:
        outcome, detail = LocalOutcome.CONFLICT, str(error)
    except (GitCommandError, OSError, DecompositionUnavailable) as error:
        outcome, detail = LocalOutcome.UNAVAILABLE, str(error)
    except (argparse.ArgumentError, ValueError) as error:
        outcome, detail = LocalOutcome.INTEGRITY_ERROR, str(error)
    return CommandResult(operation_id=operation_id, local=outcome, evidence=(detail,))
