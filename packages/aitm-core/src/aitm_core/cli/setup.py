"""Installed entry point for Core installation."""

import argparse
from dataclasses import replace
from pathlib import Path
from sys import stderr, stdin
from uuid import uuid4

from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.services import ServicePorts
from aitm_core.setup.adoption import AdoptionProposal, prepare_replacement, reconfigure
from aitm_core.setup.doctor import InstallationDoctor
from aitm_core.setup.hooks import GitHooks
from aitm_core.setup.init import (
    InitRequest,
    _active_installation,
    adopt_committed,
    prepare_init,
    resume_init,
)
from aitm_core.setup.journal import read_proposal, state_directory
from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.remote import GitRemoteAdapter
from aitm_core.store.state_filesystem import STATE_FILESYSTEM


def _confirm(label, warning):
    if not stdin.isatty():
        return False
    for line in warning:
        print(line, file=stderr)
    print(f"Type {label} to accept these risks: ", file=stderr, end="", flush=True)
    return stdin.readline().rstrip("\r\n") == label


def handle(
    _route: tuple[str, ...], arguments: tuple[str, ...], *, json_output=False
) -> CommandResult:
    parser = argparse.ArgumentParser(
        prog="aitm init", exit_on_error=False, allow_abbrev=False
    )
    parser.add_argument("--accept-planning-risk", action="store_true")
    parser.add_argument("--revoke-planning-risk", action="store_true")
    parser.add_argument("--local", action="store_true")
    parser.add_argument("--reconfigure", action="store_true")
    parser.add_argument("--replacement-branch")
    parser.add_argument("--default-branch")
    parser.add_argument("--code-remote")
    parser.add_argument("--planning-remote")
    parser.add_argument("--planning-branch")
    parser.add_argument("--review-policy", type=Path)
    parser.add_argument("--workflow", type=Path)
    try:
        options = parser.parse_args(arguments)
        if (options.accept_planning_risk or options.revoke_planning_risk) and len(
            arguments
        ) != 1:
            raise ValueError("Use a planning risk option by itself.")
        if options.accept_planning_risk and (json_output or not stdin.isatty()):
            raise ValueError("Risk acceptance requires interactive, non-JSON setup.")
        repo = Repository(Path.cwd(), "refs/heads/aitm-bootstrap-probe")
        if options.local and options.code_remote:
            raise ValueError("--local cannot select a code remote.")
        descriptor = state_directory(repo) / "installation.json"
        saved = None
        if options.accept_planning_risk or options.revoke_planning_risk:
            from aitm_core.setup.protection import revoke_repository

            if options.revoke_planning_risk:
                revoke_repository(repo)
                return CommandResult(
                    operation_id=uuid4().hex,
                    local=LocalOutcome.COMPLETED,
                    evidence=("Local planning risk acceptance cleared.",),
                )
            if not descriptor.exists():
                raise ValueError("Run aitm init before accepting planning risk.")
        if descriptor.exists():
            installation, _ = _active_installation(repo)
            saved = installation
            anchor = installation.store
        else:
            saved = read_proposal(repo)
            anchor = saved.anchor if saved else None
        remote = (
            None
            if options.local
            else options.code_remote
            or (saved.code_remote if saved is not None else "origin")
        )
        branch = options.default_branch or (
            anchor.code_default_ref.removeprefix("refs/heads/") if anchor else None
        )
        if branch is None:
            if remote is None:
                raise ValueError("Select --default-branch for local installation.")
            refs = (
                GitRemoteAdapter(repo).read_default_head(remote).decode().splitlines()
            )
            names = [
                line.removeprefix("ref: refs/heads/").removesuffix("\tHEAD")
                for line in refs
                if line.startswith("ref: refs/heads/") and line.endswith("\tHEAD")
            ]
            if len(names) != 1:
                raise ValueError(
                    "Select --default-branch because the remote default is ambiguous."
                )
            branch = names[0]
        name = options.planning_branch
        if name is None and anchor is not None:
            name = anchor.planning_ref.removeprefix("refs/heads/")
        if name is None and stdin.isatty() and options.workflow is not None:
            print("Planning branch [planning]: ", end="", file=stderr, flush=True)
            name = stdin.readline().strip()
        request = InitRequest(
            repository=repo.root,
            default_branch=branch,
            planning_branch=name or "planning",
            code_remote=remote,
            planning_remote=options.planning_remote
            or (
                anchor.planning_remote
                if anchor is not None and not options.reconfigure
                else None
            ),
            review_policy=STATE_FILESYSTEM.read_input_text(options.review_policy)
            if options.review_policy
            else None,
            workflow=STATE_FILESYSTEM.read_input_text(options.workflow)
            if options.workflow
            else None,
        )
        if options.replacement_branch is not None:
            if not options.reconfigure:
                raise ValueError("--replacement-branch requires --reconfigure.")
            return prepare_replacement(request, options.replacement_branch).command
        if options.reconfigure:
            return reconfigure(AdoptionProposal(request)).command
        ports = ServicePorts(
            confirm_planning_risk=_confirm if options.accept_planning_risk else None,
            init_hooks=GitHooks(),
            init_doctor=InstallationDoctor(),
        )
        existing = adopt_committed(
            request, check_branch=options.planning_branch is not None, ports=ports
        )
        if existing is not None:
            return existing.command
        if options.accept_planning_risk:
            raise ValueError("Cannot accept risk during bootstrap.")
        if remote is not None and request.planning_remote is None:
            request = replace(request, planning_remote=remote)
        proposal = prepare_init(request)
        return resume_init(request, proposal.operation_id, ports).command
    except (
        argparse.ArgumentError,
        GitCommandError,
        ValidationRejected,
        ValueError,
    ) as error:
        outcome = LocalOutcome.INTEGRITY_ERROR
        reason = str(error)
    except OSError as error:
        outcome = LocalOutcome.UNAVAILABLE
        reason = str(error)
    return CommandResult(operation_id=uuid4().hex, local=outcome, evidence=(reason,))
