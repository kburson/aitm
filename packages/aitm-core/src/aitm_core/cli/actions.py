"""Installed explicit replay of an exact retained action key."""

import argparse
from pathlib import Path
from uuid import uuid4

from aitm_core.events import UnavailableReducer
from aitm_core.machine.actions import ActionKey, ActionRunner
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.services import INSTALLED_PENDING_ACTIONS, ServicePorts, UnavailablePort
from aitm_core.setup.init import _active_installation
from aitm_core.store.objects import GitCommandError, Repository


def handle(
    route: tuple[str, ...],
    arguments: tuple[str, ...],
    *,
    ports: ServicePorts | None = None,
) -> CommandResult:
    parser = argparse.ArgumentParser(prog="aitm actions retry", exit_on_error=False)
    parser.add_argument("story", type=int, nargs="?")
    parser.add_argument("origin_operation", nargs="?")
    parser.add_argument("owner", nargs="?")
    parser.add_argument("action_id", nargs="?")
    parser.add_argument("target_version", type=int, nargs="?")
    parser.add_argument("owner_version", nargs="?")
    services = ports or ServicePorts()
    try:
        parsed, unknown = parser.parse_known_args(arguments)
        if (
            unknown
            or not all(vars(parsed).values())
            or min(parsed.story, parsed.target_version) < 1
        ):
            raise ValueError(
                "Provide the story, origin operation, owner, action ID, target version and owner version."
            )
        if services.action_retry is not INSTALLED_PENDING_ACTIONS:
            raise UnavailablePort("action_retry")
        installation, _ = _active_installation(
            Repository(Path.cwd(), "refs/heads/aitm-actions-probe")
        )
        return ActionRunner(installation, parsed.story, services).retry_action(
            ActionKey(**vars(parsed))
        )
    except (OSError, UnavailableReducer, UnavailablePort) as error:
        local = LocalOutcome.UNAVAILABLE
        reason = str(error)
    except (ValueError, GitCommandError, argparse.ArgumentError) as error:
        local = LocalOutcome.INTEGRITY_ERROR
        reason = str(error)
    return CommandResult(operation_id=uuid4().hex, local=local, evidence=(reason,))
