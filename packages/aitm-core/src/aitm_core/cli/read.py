"""Installed read routes for a pinned planning snapshot."""

import argparse
from collections.abc import Callable
from pathlib import Path
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from aitm_core.context import ContextPacket, discuss
from aitm_core.events import UnavailableReducer
from aitm_core.index.build import IndexView, index_snapshot
from aitm_core.index.query import Query, query
from aitm_core.index.schema import IndexRow
from aitm_core.index.storage import SQLITE_INDEX, IndexStorage, IndexStorageError
from aitm_core.models.common import CommandResult, LocalOutcome, StoreAnchor
from aitm_core.models.directive import DirectiveView
from aitm_core.services import load_installation, refresh
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.state_filesystem import STATE_FILESYSTEM

from .read_repository import ReadRepository

type Explain = Callable[[IndexRow, IndexView], tuple[str, ...]]


class ExplainGuard(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    guard: str
    slot: str
    status: Literal["pass", "fail", "unknown"]
    code: str
    reason: str | None = None


class ExplainEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    workflow: str
    workflow_revision: str
    policy_revision: str
    policy_digest: str
    mode: str
    source: str | None
    target: str | None
    operation: str | None
    outcome: LocalOutcome
    reason: str | None
    guards: tuple[ExplainGuard, ...]
    pending_actions: tuple[str, ...]
    next_command: tuple[str, ...]
    required_inputs: tuple[str, ...]
    directives: tuple[DirectiveView, ...] = Field(
        default=(), exclude_if=lambda value: not value
    )


class ReadEvidence(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    commit: str
    tree: str
    code_freshness: str
    shared_freshness: str
    shared_commit: str | None
    matches_shared_tip: bool | None
    source: str
    rows: tuple[IndexRow, ...] = ()
    context: ContextPacket | None = None
    transition: ExplainEvidence | None = Field(
        default=None, exclude_if=lambda value: value is None
    )


class ReadResult(CommandResult):
    read: ReadEvidence


def handle(
    route: tuple[str, ...],
    arguments: tuple[str, ...],
    *,
    explanation: Explain | Literal["installed"] | None = "installed",
    storage: IndexStorage | None = None,
) -> CommandResult:
    identity = uuid4().hex
    action = route[-1]
    parser = argparse.ArgumentParser(
        prog=f"aitm {' '.join(route)}", exit_on_error=False
    )
    if action in {"show", "explain", "discuss", "reconcile-housekeeping"}:
        parser.add_argument("story", type=int)
    if action == "explain":
        parser.add_argument("--audit-housekeeping", action="store_true")
    if action == "reconcile-housekeeping":
        parser.add_argument("--decision", required=True)
        parser.add_argument("--choice", choices=("restore", "adopt", "defer"))
    if action == "search":
        parser.add_argument("terms", nargs="+")
    parser.add_argument("--anchor", type=Path)
    parser.add_argument("--repository", type=Path, default=Path.cwd())
    parser.add_argument("--installation", type=Path)
    parser.add_argument("--refresh", action="store_true")
    try:
        options = parser.parse_args(arguments)
        if options.anchor is None:
            return CommandResult(
                operation_id=identity,
                local=LocalOutcome.UNAVAILABLE,
                evidence=("Supply the trusted store anchor with --anchor.",),
            )
        return _read(
            identity,
            action,
            options,
            explanation,
            SQLITE_INDEX if storage is None else storage,
        )
    except (argparse.ArgumentError, ValueError) as error:
        outcome = LocalOutcome.INTEGRITY_ERROR
        message = str(error)
    except (
        GitCommandError,
        OSError,
        IndexStorageError,
        UnavailableReducer,
    ) as error:
        outcome = LocalOutcome.UNAVAILABLE
        message = str(error)
    return CommandResult(operation_id=identity, local=outcome, evidence=(message,))


def _read(
    identity: str,
    action: str,
    options: argparse.Namespace,
    explanation: Explain | Literal["installed"] | None,
    storage: IndexStorage,
) -> CommandResult:
    story = getattr(options, "story", None)
    if story is not None and story < 1:
        raise ValueError("query requires a positive story ID")
    anchor = StoreAnchor.model_validate_json(STATE_FILESYSTEM.read(options.anchor))
    factory = (
        ReadRepository
        if not options.refresh and action in {"show", "list", "explain"}
        else Repository
    )
    repository = factory(options.repository, anchor.planning_ref)
    installation = load_installation(repository, anchor, options.installation)
    views = refresh(installation, cached=not options.refresh)
    revision = views.planning.observed_commit
    if revision is None:
        return CommandResult(
            operation_id=identity,
            local=LocalOutcome.UNAVAILABLE,
            evidence=("No local planning snapshot is available.",),
        )
    snapshot = repository.read_tree(revision)
    database = repository.common_directory() / "aitm" / "index.sqlite"
    view = IndexView(snapshot, repository, database, storage=storage)
    if action == "rebuild":
        view = index_snapshot(
            snapshot, repository=repository, database=database, storage=storage
        )

    search = " ".join(options.terms) if action == "search" else None
    result = query(view, Query(text=search, story=story, stories_only=action == "list"))
    shared = views.shared.status.value if views.shared is not None else "unknown"
    shared_commit = views.shared.valid_tip if views.shared is not None else None
    matches_shared_tip = (
        result.commit == shared_commit if shared_commit is not None else None
    )
    details = ReadEvidence(
        commit=result.commit,
        tree=result.tree,
        source=result.source,
        code_freshness=views.code_freshness.value,
        shared_freshness=shared,
        shared_commit=shared_commit,
        matches_shared_tip=matches_shared_tip,
        rows=result.rows,
    )
    freshness = (
        f"Pinned planning tree {result.tree} at {result.commit}.",
        f"Code freshness {details.code_freshness}. Shared planning {shared}.",
    )
    if matches_shared_tip is False:
        freshness += (
            f"This local view differs from the last validated shared commit {shared_commit}.",
        )
    outcome = LocalOutcome.COMPLETED
    if action == "explain" and explanation is None:
        outcome = LocalOutcome.UNAVAILABLE
        details = details.model_copy(update={"rows": ()})
        messages = ("The required transition explanation capability is unavailable.",)
    elif story is not None and not result.rows:
        outcome = LocalOutcome.UNAVAILABLE
        messages = (f"Story {story} is absent from the pinned planning tree.",)
    elif action == "reconcile-housekeeping":
        from aitm_core.cli.dispatch import reconciliation
        from aitm_core.cli.explanation import reconciliation_host

        host = reconciliation_host(installation, views, revision, story)
        messages = reconciliation(
            host,
            story,
            options.decision,
            options.choice,
            revision,
            installation.store.store_uuid,
        )
    elif action == "explain" and options.audit_housekeeping:
        from aitm_core.cli.explanation import audit_installed

        outcome, messages = audit_installed(story, snapshot, installation, views)
    elif action == "explain":
        assert explanation is not None
        if explanation == "installed":
            from aitm_core.cli.explanation import explain_installed

            assert story is not None
            transition, messages = explain_installed(
                identity, story, snapshot, installation, views
            )
            if transition is None:
                outcome = LocalOutcome.UNAVAILABLE
            else:
                details = details.model_copy(update={"transition": transition})
        else:
            messages = explanation(result.rows[0], view)
    elif action == "discuss":
        assert story is not None
        packet = discuss(story, view)
        details = details.model_copy(update={"context": packet})
        messages = (packet.title, packet.description, packet.suggested_invocation)
    elif action == "rebuild":
        messages = ("Rebuilt the index for the pinned planning tree.",)
    elif action == "show":
        row = result.rows[0]
        messages = (f"#{row.story_id} {row.title} ({row.state})", row.text)
    else:
        messages = tuple(row.title for row in result.rows) or ("No matching records.",)
    return ReadResult(
        operation_id=identity,
        local=outcome,
        evidence=(*messages, *freshness),
        read=details,
    )
