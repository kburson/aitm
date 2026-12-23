"""Installed observation of independently authorized delivery."""

import argparse
from pathlib import Path
from uuid import uuid4

from aitm_core.delivery.intent import DeliveryIntent
from aitm_core.delivery.mutate import execute_delivery
from aitm_core.delivery.reconcile import reconcile_delivery
from aitm_core.delivery.record import record_archive, record_delivery
from aitm_core.delivery.remote import installed_observer
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.reviews.activation import ReviewAuthority, ReviewUnavailable
from aitm_core.services import ServicePorts, UnavailablePort
from aitm_core.setup.init import _active_installation
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.state_filesystem import STATE_FILESYSTEM
from aitm_core.store.workspace import BindingConflict, Workspace


def handle(
    _route: tuple[str, ...],
    arguments: tuple[str, ...],
    *,
    ports: ServicePorts | None = None,
) -> CommandResult:
    parser = argparse.ArgumentParser(prog="aitm deliver", exit_on_error=False)
    parser.add_argument("--story", required=True, type=int)
    parser.add_argument("--review")
    parser.add_argument("--merge-base")
    parser.add_argument("--method", choices=("fast-forward", "merge", "archive"))
    managed = parser.add_mutually_exclusive_group()
    managed.add_argument("--managed-intent", type=Path)
    managed.add_argument("--reconcile-intent", type=Path)
    parser.add_argument("--binding", required=True)
    parser.add_argument("--generation", required=True, type=int)
    parser.add_argument("--session", required=True)
    try:
        args = parser.parse_args(arguments)
        intent_path = args.managed_intent or args.reconcile_intent
        if args.method == "archive" and (
            not args.review or args.merge_base is not None or intent_path is not None
        ):
            raise ValueError(
                "Archive observation requires a review and no Git integration flags."
            )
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
        if args.method == "archive":
            return record_archive(authority, args.review).command
        if intent_path is None:
            if not all((args.review, args.merge_base, args.method)):
                raise ValueError(
                    "Ordinary observation requires one review, merge base and method."
                )
            return record_delivery(
                authority,
                args.review,
                args.merge_base,
                args.method,
                observer_factory=installed_observer
                if ports is None and args.method == "merge"
                else None,
            ).command
        if any((args.review, args.merge_base, args.method)):
            raise ValueError(
                "A managed intent supplies its own exact review, merge base and method."
            )
        raw = STATE_FILESYSTEM.read(intent_path)
        intent = DeliveryIntent.model_validate_json(raw)
        if raw != intent.content:
            raise ValueError(
                "Managed intent bytes must be in their canonical retained form."
            )
        action = (
            execute_delivery if args.managed_intent is not None else reconcile_delivery
        )
        result = action(authority, intent)
        planning = result.planning
        if planning is not None and result.status == "verified":
            return planning.command
        status = {
            "verified": LocalOutcome.COMPLETED,
            "conflict": LocalOutcome.CONFLICT,
            "refused": LocalOutcome.REFUSED,
            "historical": LocalOutcome.CONFLICT,
            "pending": LocalOutcome.UNAVAILABLE,
        }[result.status]
        evidence = planning.command.evidence if planning is not None else ()
        if result.reason:
            evidence = (*evidence, result.reason)
        if result.proof is not None:
            evidence = (*evidence, f"Exact historical delivery {result.proof.digest}.")
        if planning is not None:
            return planning.command.model_copy(
                update={"local": status, "evidence": evidence}
            )
        return CommandResult(
            operation_id=intent.operation, local=status, evidence=evidence
        )
    except BindingConflict as error:
        outcome, reason = LocalOutcome.CONFLICT, str(error)
    except (OSError, ReviewUnavailable, UnavailablePort) as error:
        outcome, reason = LocalOutcome.UNAVAILABLE, str(error)
    except (ValueError, argparse.ArgumentError, GitCommandError) as error:
        outcome, reason = LocalOutcome.REFUSED, str(error)
    return CommandResult(operation_id=uuid4().hex, local=outcome, evidence=(reason,))


def metrics_close(service, *, recover=False):
    """Opt-in verification reads native proof independently of v1 delivery effects."""
    return service.recover() if recover else service.reconcile()
