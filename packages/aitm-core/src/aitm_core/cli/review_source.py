"""Installed intake and activation for portable independent source reviews."""

import argparse
from pathlib import Path
from uuid import uuid4

from aitm_core.cli.phase_ports import installed_hosted_phase_ports
from aitm_core.cli.review_turns import _mapping
from aitm_core.managed.lifecycle_runtime import HostedPhaseRequest
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.source_review import SourceReviewRecord
from aitm_core.reviews.activation import (
    ReviewAuthority,
    ReviewUnavailable,
    SourceReviewInput,
    reconcile_review,
    record_source_review,
)
from aitm_core.services import ServicePorts, UnavailablePort
from aitm_core.setup.init import _active_installation
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.state_filesystem import STATE_FILESYSTEM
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
    parser = argparse.ArgumentParser(
        prog=f"aitm {' '.join(route)}", exit_on_error=False
    )
    parser.add_argument("--story", required=True, type=int)
    parser.add_argument("--evidence", required=True, type=Path)
    parser.add_argument("--identity-map", required=True, type=Path)
    parser.add_argument("--binding", required=True)
    parser.add_argument("--generation", required=True, type=int)
    parser.add_argument("--session", required=True)
    try:
        args = parser.parse_args(arguments)
        root = args.evidence.resolve(strict=True).parent
        raw = STATE_FILESYSTEM.read(args.evidence)
        record = SourceReviewRecord.model_validate_json(raw)
        if record.story != args.story or record.verdict != route[-1]:
            raise ValueError(
                "The story and verdict must match the source-review envelope."
            )
        responses = {}
        for reference in (
            *record.responses,
            *((record.proof,) if record.proof else ()),
        ):
            content = read_workspace(root, reference.path)
            if content is None:
                raise ReviewUnavailable(
                    f"Review evidence is unavailable: {reference.path}"
                )
            responses[reference.path] = content
        installation, _ = _active_installation(
            Repository(Path.cwd(), "refs/heads/aitm-review-source-probe")
        )
        selected = installed_hosted_phase_ports(
            installation,
            HostedPhaseRequest(
                "review.pass" if route[-1] == "pass" else "review.changes",
                args.story,
                args.binding,
                args.generation,
                args.session,
            ),
            existing=ports,
        )
        authority = ReviewAuthority(
            Workspace(installation),
            args.story,
            args.binding,
            args.generation,
            args.session,
            selected,
        )
        retained = record_source_review(
            authority,
            SourceReviewInput(
                raw, responses, _mapping(args.identity_map), record.verdict
            ),
        ).command
        if (
            retained.local != LocalOutcome.COMPLETED
            or retained.publication == PublicationOutcome.PENDING
        ):
            return retained
        activated = reconcile_review(
            authority, record.record_id if record.verdict == "pass" else None
        ).command
        return activated.model_copy(
            update={
                "evidence": (
                    f"Retained source review {record.record_id}.",
                    *activated.evidence,
                )
            }
        )
    except BindingConflict as error:
        outcome = LocalOutcome.CONFLICT
        reason = str(error)
    except (ReviewUnavailable, UnavailablePort, OSError, AuthorityUnavailable) as error:
        outcome = LocalOutcome.UNAVAILABLE
        reason = str(error)
    except (argparse.ArgumentError, ValueError, GitCommandError) as error:
        outcome = LocalOutcome.REFUSED
        reason = str(error)
    return CommandResult(operation_id=uuid4().hex, local=outcome, evidence=(reason,))
