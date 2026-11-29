"""Publish installed implementation holder transitions before enabling the lease."""

from __future__ import annotations

from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
from typing import TYPE_CHECKING

import rfc8785
from pydantic import BaseModel, ConfigDict

from aitm_core.events import core_reducers, fold
from aitm_core.models.attempts import ImplementationRebound
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import LocalOutcome
from aitm_core.models.events import EventActor
from aitm_core.models.evidence import (
    ImplementationSession,
    SessionEnded,
    SessionStarted,
)
from aitm_core.models.operations import (
    AuthorityOrigin,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.relationships import EventContext
from aitm_core.rules.trips import _append, current_attempt
from aitm_core.services import ServicePorts, mutate, preflight_policy
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.fetch import Freshness, _direct_ref, _is_ancestor
from aitm_core.store.gate import _atomic_write
from aitm_core.store.publication import PublicationStatus, Publisher
from aitm_core.store.workspace import AuthorityUnavailable, BindingConflict

if TYPE_CHECKING:
    from aitm_core.store.workspace import BindRequest, Workspace


class ImplementationClaim(BaseModel):
    """A pinned operation and its locally staged lease and authored export."""

    model_config = ConfigDict(extra="forbid", frozen=True)
    prior: Binding | None
    binding: Binding
    operation: Operation
    export: str | None


def claim_identity(
    workspace: Workspace, request: BindRequest, prior: tuple[str, int] | None
) -> str:
    coordinates = [
        workspace.installation.store.store_uuid,
        request.scope.model_dump(mode="json"),
        workspace._coordinates(),
        str(request.purpose),
        request.session,
        request.attempt,
        request.branch,
        request.branch_mode,
        request.source.model_dump(mode="json") if request.source is not None else None,
        request.paths,
        (
            [request.participant.namespace, request.participant.provider]
            if request.participant is not None
            else None
        ),
        prior,
    ]
    return "implementation-" + sha256(rfc8785.dumps(coordinates)).hexdigest()


def prepare_claim(
    workspace: Workspace,
    request: BindRequest,
    candidate: Binding,
    prior: Binding | None,
    identity: str,
    export: Path | None,
) -> ImplementationClaim:
    checked = preflight_policy(workspace.installation)
    repo = workspace.repo
    snapshot = repo.tip()
    policy = checked.policy
    if (
        checked.outcome != LocalOutcome.COMPLETED
        or policy is None
        or snapshot.revision != candidate.planning.commit
        or checked.views.planning.observed_commit != snapshot.revision
    ):
        raise AuthorityUnavailable(
            "Implementation binding needs a current planning basis."
        )
    assert isinstance(candidate.scope, StoryRef)
    assert candidate.attempt and candidate.source and candidate.branch
    story = candidate.scope.story
    path = story_event_path(story)
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    if raw is None:
        raise AuthorityUnavailable("Implementation binding requires a retained story.")
    state = fold(raw.splitlines(keepends=True), core_reducers())
    attempt = current_attempt(state)
    transition = prior is not None and prior.attempt == candidate.attempt
    starts = state.domains.get("evidence")
    history = () if starts is None else starts.facts.get("core.session.started", ())
    if transition:
        if (
            attempt is None
            or attempt.closed
            or attempt.clock_mode != "active"
            or attempt.initial_implementation_event is None
            or (attempt.started.attempt, attempt.generation, attempt.binding)
            != (candidate.attempt, prior.generation, prior.identity)
            or (candidate.branch, candidate.source) != (prior.branch, prior.source)
        ):
            raise BindingConflict(
                "Recovery requires a retained current active implementation attempt."
            )
    elif (
        attempt is not None
        and not attempt.closed
        or any(
            row.payload.attempt == candidate.attempt
            and getattr(row.payload, "implementation", None) is not None
            for row in history
        )
    ):
        raise BindingConflict(
            "A fresh implementation binding needs unclaimed attempt authority."
        )

    owner = OperationOwner(
        actor=EventActor(kind="tool", harness="aitm-cli", session=request.session),
        binding=prior.identity if transition else None,
        generation=prior.generation if transition else None,
    )
    now = datetime.now(UTC)
    context = EventContext(identity, owner, now.isoformat(), policy.source.digest)
    started = SessionStarted(
        session=candidate.session,
        generation=candidate.generation,
        attempt=candidate.attempt,
        purpose=candidate.purpose,
        binding=candidate.identity,
        worktree=candidate.worktree,
        branch=candidate.branch,
        head=candidate.source.commit,
        allowed_paths=tuple(item.path for item in candidate.paths),
        implementation=ImplementationSession(
            authority_store=candidate.anchor.store_uuid,
            source=candidate.source,
            participant=request.participant,
        ),
    )
    rows = [("core.session.started", started, "holder")]
    if transition:
        ended = SessionEnded(
            session=prior.session,
            generation=prior.generation,
            attempt=prior.attempt,
            binding=prior.identity,
            reason="implementation-recovery",
        )
        changed = ImplementationRebound(
            attempt=candidate.attempt,
            generation=candidate.generation,
            prior_generation=prior.generation,
            prior_binding=prior.identity,
            binding=candidate.identity,
            source=candidate.source,
            branch=candidate.branch,
            recovery_id=identity,
            observed_at=now,
        )
        rows.insert(0, ("core.session.ended", ended, "retired"))
        rows.append(("core.attempt.implementation-rebound", changed, "rebound"))
    reads = (ReadExpectation(path=path, digest=sha256(raw).hexdigest()),)
    operation = Operation(
        operation_id=identity,
        owner=owner,
        policy_digest=policy.source.digest,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind="core.binding.implementation",
            version=1,
            related_preconditions=reads,
            payload=started.model_dump_json().encode(),
        ),
        change=RelatedWriteSet(
            read_set=reads, events=(_append(context, state, raw, rows),)
        ),
    )
    return ImplementationClaim(
        prior=prior,
        binding=candidate,
        operation=operation,
        export=str(export) if export is not None else None,
    )


def complete_claim(workspace: Workspace, claim: ImplementationClaim) -> Binding:
    """Re-observe the exact stable intent before making the staged lease usable."""
    repo = workspace.repo
    installation = workspace.installation
    operation = claim.operation
    binding = claim.binding
    publisher = Publisher(installation)
    checked = preflight_policy(installation)
    if (
        checked.outcome != LocalOutcome.COMPLETED
        or checked.policy is None
        or checked.policy.source.digest != operation.policy_digest
        or checked.views.code_freshness not in {Freshness.LOCAL_ONLY, Freshness.FRESH}
    ):
        raise AuthorityUnavailable(
            "The staged implementation policy is no longer current."
        )
    snapshot = repo.tip()
    if publisher.record(snapshot, operation) is None:

        def authorize(owner, change):
            return WriteAuthorization(
                allowed=owner == operation.owner and change == operation.change,
                origin=AuthorityOrigin.REGISTERED,
            )

        basis = repo.read_tree(binding.planning.commit)
        result = mutate(
            installation,
            operation,
            basis,
            ports=ServicePorts(write_authorization=authorize),
        )
        if result.command.local != LocalOutcome.COMPLETED:
            raise AuthorityUnavailable(
                result.reason
                or "The staged implementation operation has no verified commit."
            )
    if installation.store.planning_remote is not None:
        shared = preflight_policy(installation).views.shared
        verified = (
            shared is not None
            and shared.status == ContinuityStatus.VERIFIED
            and shared.valid_tip is not None
            and publisher.record(repo.read_tree(shared.valid_tip), operation)
            is not None
        )
        if not verified:
            publication = publisher.publish(operation.operation_id)
            if (
                publication.status != PublicationStatus.PUBLISHED
                or publication.shared_tip is None
                or publisher.record(repo.read_tree(publication.shared_tip), operation)
                is None
            ):
                raise AuthorityUnavailable(
                    "The staged implementation operation awaits verified publication."
                )
    assert isinstance(binding.scope, StoryRef)
    path = story_event_path(binding.scope.story)
    raw = repo.read_blobs(repo.tip().tree, (path,))[path]
    events = operation.change.events[0].records
    if raw is None or any(event not in raw.splitlines() for event in events):
        raise AuthorityUnavailable(
            "The exact session handoff is absent from the current planning ref."
        )
    state = fold(raw.splitlines(keepends=True), core_reducers())
    attempt = current_attempt(state)
    matching_attempt = attempt is not None and (
        attempt.started.attempt,
        attempt.generation,
        attempt.binding,
    ) == (binding.attempt, binding.generation, binding.identity)
    rebound = claim.prior is not None and claim.prior.attempt == binding.attempt
    if (
        rebound
        and (not matching_attempt or attempt.closed or attempt.clock_mode != "active")
        or attempt is not None
        and not rebound
        and not (
            matching_attempt
            and not attempt.closed
            or attempt.closed
            and attempt.started.attempt != binding.attempt
        )
    ):
        raise AuthorityUnavailable(
            "The committed implementation handoff is no longer current."
        )
    if (
        binding.branch is None
        or binding.source is None
        or (tip := _direct_ref(repo, binding.branch)) is None
        or _is_ancestor(repo, binding.source.commit, tip) is not True
    ):
        raise AuthorityUnavailable(
            "The staged implementation branch no longer retains its source."
        )
    workspace._observe(binding)
    workspace.persist(binding)
    return binding


def retain_claim(path: Path, claim: ImplementationClaim) -> None:
    # The operation consists of UTF-8 event envelopes and an intent object.
    # Preserve those exact bytes through the local claim's JSON decoding.
    wire = claim.model_dump(mode="json")
    operation = claim.operation
    wire["operation"]["intent"]["payload"] = operation.intent.payload.decode()
    for row, append in zip(
        wire["operation"]["change"]["events"], operation.change.events, strict=True
    ):
        row["records"] = tuple(raw.decode() for raw in append.records)
    _atomic_write(path, wire)
