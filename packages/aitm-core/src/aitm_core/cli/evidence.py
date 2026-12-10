"""Installed sign-off and retained-evidence reconciliation commands."""

import argparse
from pathlib import Path
from uuid import uuid4

from aitm_core.cli.phase_ports import installed_hosted_phase_ports
from aitm_core.evidence import LocalCompletionHold, reconcile_evidence
from aitm_core.managed.lifecycle_runtime import HostedPhaseRequest
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.lifecycle import SigningAgent
from aitm_core.recovery import reopen_evidence
from aitm_core.reviews.activation import ReviewAuthority, ReviewUnavailable
from aitm_core.services import ServicePorts, UnavailablePort
from aitm_core.setup.init import _active_installation
from aitm_core.signoff import RetroInput, SignoffRefused, signoff
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.workspace import (
    AuthorityUnavailable,
    BindingConflict,
    Workspace,
    read_workspace,
)


def handle(
    route: tuple[str, ...],
    arguments: tuple[str, ...],
    *,
    ports: ServicePorts | None = None,
) -> CommandResult:
    identity = uuid4().hex
    if route == ("reopen",):
        parser = argparse.ArgumentParser(prog="aitm reopen", exit_on_error=False)
        parser.add_argument("story", type=int)
        parser.add_argument(
            "--for", dest="purpose", choices=("evidence",), required=True
        )
        parser.add_argument("--reason", required=True)
        parser.add_argument("--session", required=True)
        try:
            args = parser.parse_args(arguments)
            installation, _ = _active_installation(
                Repository(Path.cwd(), "refs/heads/aitm-closeout-probe")
            )
            return reopen_evidence(
                installation,
                story=args.story,
                reason=args.reason,
                session=args.session,
                ports=ports,
            )
        except (OSError, UnavailablePort) as error:
            return CommandResult(
                operation_id=identity,
                local=LocalOutcome.UNAVAILABLE,
                evidence=(str(error),),
            )
        except (ValueError, argparse.ArgumentError, GitCommandError) as error:
            return CommandResult(
                operation_id=identity,
                local=LocalOutcome.REFUSED,
                evidence=(str(error),),
            )
    closing = route == ("signoff",)
    parser = argparse.ArgumentParser(
        prog=f"aitm {' '.join(route)}", exit_on_error=False
    )
    parser.add_argument("story_argument", type=int, nargs="?")
    parser.add_argument("--story", type=int)
    parser.add_argument("--binding", required=True)
    parser.add_argument("--generation", type=int, required=True)
    parser.add_argument("--session", required=True)
    if closing:
        parser.add_argument("--retro", required=True)
        parser.add_argument("--confidence", required=True, type=int)
        parser.add_argument("--unverified", action="store_true")
    try:
        args = parser.parse_args(arguments)
        if (args.story is None) == (args.story_argument is None):
            raise SignoffRefused("Select one story to close or reconcile.")
        story = args.story if args.story is not None else args.story_argument
        installation, _ = _active_installation(
            Repository(Path.cwd(), "refs/heads/aitm-closeout-probe")
        )
        if closing:
            root = installation.repository.root
            raw = read_workspace(root, args.retro)
            if raw is None:
                raise ReviewUnavailable("The authored retrospective is unavailable.")
            retro = RetroInput(
                story=story,
                path=args.retro,
                content=raw,
                confidence=args.confidence,
                by=SigningAgent(kind="agent", harness="aitm-cli", session=args.session),
                advisory_unverified=args.unverified,
            )
        selected = installed_hosted_phase_ports(
            installation,
            HostedPhaseRequest(
                "signoff" if closing else "evidence.reconcile",
                story,
                args.binding,
                args.generation,
                args.session,
            ),
            existing=ports,
        )
        authority = ReviewAuthority(
            Workspace(installation),
            story,
            args.binding,
            args.generation,
            args.session,
            selected,
        )
        if closing:
            return signoff(authority, retro).command
        result = reconcile_evidence(authority)
        recovery = getattr(result, "recovery_command", None)
        if recovery is not None:
            return recovery
        if result.activation is not None and (
            result.activation.command.local != LocalOutcome.COMPLETED
            or result.activation.command.publication == PublicationOutcome.PENDING
        ):
            return result.activation.command
        basis = result.evidence
        if result.spike and result.activation is not None:
            command = result.activation.command
            if basis.requirement is not None:
                requirement = basis.requirement.value
                return command.model_copy(
                    update={
                        "evidence": (*command.evidence, requirement),
                        "pending": (*command.pending, requirement),
                    }
                )
            return command
        if basis.requirement is not None:
            return CommandResult(
                operation_id=identity,
                local=LocalOutcome.UNAVAILABLE,
                pending=(basis.requirement.value,),
                evidence=(basis.requirement.value,),
            )
        assert basis.proof is not None
        return CommandResult(
            operation_id=identity,
            local=LocalOutcome.COMPLETED,
            evidence=(f"Exact retained delivery {basis.proof.digest}.",),
        )
    except LocalCompletionHold as error:
        outcome, reason = error.outcome, str(error)
    except BindingConflict as error:
        outcome, reason = LocalOutcome.CONFLICT, str(error)
    except (OSError, ReviewUnavailable, UnavailablePort, AuthorityUnavailable) as error:
        outcome, reason = LocalOutcome.UNAVAILABLE, str(error)
    except (ValueError, argparse.ArgumentError, GitCommandError) as error:
        outcome, reason = LocalOutcome.REFUSED, str(error)
    return CommandResult(operation_id=identity, local=outcome, evidence=(reason,))
