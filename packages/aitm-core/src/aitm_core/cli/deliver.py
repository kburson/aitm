"""Installed observation of independently authorized delivery."""

import argparse
from pathlib import Path
from uuid import uuid4

from aitm_core.delivery.record import record_delivery
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.reviews.activation import ReviewAuthority, ReviewUnavailable
from aitm_core.services import ServicePorts, UnavailablePort
from aitm_core.setup.init import _active_installation
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.workspace import BindingConflict, Workspace


def handle(
    _route: tuple[str, ...],
    arguments: tuple[str, ...],
    *,
    ports: ServicePorts | None = None,
) -> CommandResult:
    parser = argparse.ArgumentParser(prog="aitm deliver", exit_on_error=False)
    parser.add_argument("--story", required=True, type=int)
    parser.add_argument("--review", required=True)
    parser.add_argument("--merge-base", required=True)
    parser.add_argument("--method", required=True, choices=("fast-forward", "merge"))
    parser.add_argument("--binding", required=True)
    parser.add_argument("--generation", required=True, type=int)
    parser.add_argument("--session", required=True)
    try:
        args = parser.parse_args(arguments)
        installation, _ = _active_installation(
            Repository(Path.cwd(), "refs/heads/aitm-delivery-probe")
        )
        authority = ReviewAuthority(
            Workspace(installation),
            args.story,
            args.binding,
            args.generation,
            args.session,
            ports or ServicePorts(),
        )
        return record_delivery(
            authority, args.review, args.merge_base, args.method
        ).command
    except BindingConflict as error:
        outcome, reason = LocalOutcome.CONFLICT, str(error)
    except (OSError, ReviewUnavailable, UnavailablePort) as error:
        outcome, reason = LocalOutcome.UNAVAILABLE, str(error)
    except (ValueError, argparse.ArgumentError, GitCommandError) as error:
        outcome, reason = LocalOutcome.REFUSED, str(error)
    return CommandResult(operation_id=uuid4().hex, local=outcome, evidence=(reason,))
