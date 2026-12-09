"""Installed adapter for scoped worktree bindings."""

import argparse
from pathlib import Path
from typing import Callable, get_args
from uuid import uuid4

from aitm_core.models.attempts import (
    BindingPurpose,
    EvidenceOperation,
    RecoveryAuthority,
    SourceSnapshot,
)
from aitm_core.models.binding import StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.recovery_binding import bind_evidence
from aitm_core.reviews.topology import Participant
from aitm_core.setup.init import _active_installation
from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.workspace import (
    AuthorityRef,
    AuthorityUnavailable,
    BindingConflict,
    BindRequest,
    Workspace,
)


def handle(
    _route: tuple[str, ...],
    arguments: tuple[str, ...],
    *,
    authority_lookup: Callable[[str], RecoveryAuthority | None] | None = None,
) -> CommandResult:
    parser = argparse.ArgumentParser(prog="aitm bind", exit_on_error=False)
    parser.add_argument("story", type=int)
    parser.add_argument("--session", required=True)
    parser.add_argument("--session-namespace")
    parser.add_argument("--session-provider")
    parser.add_argument("--path", action="append", default=[])
    purpose = parser.add_mutually_exclusive_group()
    for option in ("implementation", "deliverable", "evidence"):
        purpose.add_argument(
            f"--{option}", action="store_const", const=option, dest="purpose"
        )
    parser.add_argument("--attempt")
    parser.add_argument("--authority")
    parser.add_argument(
        "--capability", action="append", choices=get_args(EvidenceOperation), default=[]
    )
    parser.add_argument("--branch")
    parser.add_argument(
        "--branch-mode",
        choices=("existing", "create", "scrap", "refactor"),
        default="existing",
    )
    parser.add_argument("--commit")
    parser.add_argument("--tree")
    parser.add_argument("--recover")
    parser.add_argument("--generation", type=int)
    identity = uuid4().hex
    try:
        options = parser.parse_args(arguments)
        if bool(options.commit) != bool(options.tree) or bool(options.recover) != (
            options.generation is not None
        ):
            raise ValueError("Provide complete source or recovery coordinates.")
        repo = Repository(Path.cwd(), "refs/heads/aitm-binding-probe")
        installation, _ = _active_installation(repo)
        source = (
            SourceSnapshot(commit=options.commit, tree=options.tree)
            if options.commit
            else None
        )
        if options.purpose == "evidence" and authority_lookup is None:
            if not options.authority:
                raise AuthorityUnavailable(
                    "Evidence binding requires existing recovery authority."
                )
            if (
                options.path
                or options.branch is not None
                or options.branch_mode != "existing"
                or options.attempt is not None
                or source is not None
                or options.recover is not None
                or options.capability
                or options.session_namespace is not None
                or options.session_provider is not None
            ):
                raise ValueError(
                    "Evidence binding derives all scope and permits no authored, branch or legacy recovery options."
                )
            return bind_evidence(
                installation,
                story=options.story,
                identity=options.authority,
                session=options.session,
            )
        authority = None
        if options.authority is not None:
            if authority_lookup is None:
                raise AuthorityUnavailable("Evidence authority lookup is unavailable.")
            authority = AuthorityRef(options.authority, authority_lookup)
        participant = None
        if (
            options.session_namespace is not None
            or options.session_provider is not None
        ):
            if (
                options.purpose not in {"implementation", "deliverable"}
                or not (options.session_namespace or "").strip()
                or not (options.session_provider or "").strip()
            ):
                raise ValueError(
                    "Comparable session claims require implementation or deliverable, namespace and provider."
                )
            participant = Participant(
                options.session_namespace, options.session, options.session_provider
            )
        request = BindRequest(
            installation,
            StoryRef(story=options.story),
            BindingPurpose(options.purpose or "planning"),
            options.session,
            tuple(options.path),
            options.attempt,
            options.branch,
            source,
            options.branch_mode,
            authority,
            tuple(options.capability),
            participant,
        )
        workspace = Workspace(installation)
        if options.recover is None:
            binding = workspace.bind_purpose(
                request.purpose, authority, request=request
            )
            evidence = (binding.model_dump_json(),)
        else:
            binding, export = workspace.recover_binding(
                request, options.recover, options.generation
            )
            evidence = (binding.model_dump_json(), str(export))
        return CommandResult(
            operation_id=binding.identity,
            local=LocalOutcome.COMPLETED,
            evidence=evidence,
        )
    except BindingConflict as error:
        return CommandResult(
            operation_id=identity, local=LocalOutcome.CONFLICT, evidence=(str(error),)
        )
    except (OSError, AuthorityUnavailable) as error:
        return CommandResult(
            operation_id=identity,
            local=LocalOutcome.UNAVAILABLE,
            evidence=(str(error),),
        )
    except (
        ValueError,
        GitCommandError,
        ValidationRejected,
        argparse.ArgumentError,
    ) as error:
        return CommandResult(
            operation_id=identity,
            local=LocalOutcome.INTEGRITY_ERROR,
            evidence=(str(error),),
        )
