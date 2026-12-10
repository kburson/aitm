"""Installed registration and validation routes for Spike artifacts."""

import argparse
from pathlib import Path
from uuid import uuid4

from aitm_core.deliverables import (
    DeliverableOperationError,
    register_deliverable,
    validate_deliverable,
    validation_inputs,
)
from aitm_core.models.binding import StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.services import ServicePorts
from aitm_core.setup.init import _active_installation
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.workspace import AuthorityUnavailable, BindingConflict, Workspace


def handle(route, arguments, *, ports=None):
    parser = argparse.ArgumentParser(
        prog=f"aitm {' '.join(route)}", exit_on_error=False
    )
    parser.add_argument("--story", type=int, required=True)
    parser.add_argument("--binding", required=True)
    parser.add_argument("--generation", type=int, required=True)
    parser.add_argument("--session", required=True)
    adding = route == ("deliverable", "add")
    if adding:
        parser.add_argument("--path", required=True)
    else:
        parser.add_argument("--retry", action="store_true")
    try:
        args = parser.parse_args(arguments)
        installation, _ = _active_installation(
            Repository(Path.cwd(), "refs/heads/aitm-deliverable-probe")
        )
        binding = Workspace(installation).require(
            StoryRef(story=args.story), args.binding, args.generation, args.session
        )
        ports = ports or ServicePorts()
        if adding:
            result = register_deliverable(
                binding, args.path, installation=installation, ports=ports
            )
            evidence = f"Registration {result.registration_event_id} identifies {result.deliverable_id}."
        else:
            ref, checks = validation_inputs(
                binding, installation=installation, ports=ports
            )
            result = validate_deliverable(
                ref,
                checks,
                installation=installation,
                binding=binding,
                retry=args.retry,
                ports=ports,
            )
            evidence = f"Validation {result.validation_event_id} retained at {result.reference.path} ({result.reference.digest})."
        return result.command.model_copy(
            update={"evidence": (*result.command.evidence, evidence)}
        )
    except DeliverableOperationError as error:
        return error.command
    except (AuthorityUnavailable, OSError, GitCommandError) as error:
        outcome, reason = LocalOutcome.UNAVAILABLE, str(error)
    except (argparse.ArgumentError, BindingConflict, ValueError, SystemExit) as error:
        outcome, reason = LocalOutcome.REFUSED, str(error)
    return CommandResult(operation_id=uuid4().hex, local=outcome, evidence=(reason,))
