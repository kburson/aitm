"""Compare ordinary completion evidence against the configured Review admission."""

from typing import TYPE_CHECKING, Literal

from aitm_core.machine.guards import GuardDecision
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.models.attempts import ExecutionCandidate
from aitm_core.models.events import validate_envelope
from aitm_core.models.evidence import GuardEvaluated
from aitm_core.models.source_review import CodeReviewSource

if TYPE_CHECKING:
    from aitm_core.evidence import CloseEvidence
    from aitm_core.signoff import RetroInput


def local_completion_phase(profile, edge) -> bool:
    """Recognize the committed immediate preparation-free authored close phase."""
    if (
        edge is None
        or edge not in profile.ordinary_edges
        or edge.source != HOSTED_DELIVERY.review
        or edge.target == profile.lifecycle.terminal
        or edge.kind != "normal"
        or edge.operation is not None
        or edge.prepare
    ):
        return False
    states = {row.id: row for row in profile.states}
    phase = states[edge.target]
    terminal = states[profile.lifecycle.terminal]
    return (
        HOSTED_DELIVERY.delivered_guard in phase.on_enter
        and HOSTED_DELIVERY.terminal_guard in terminal.on_enter
        and any(
            final.source == edge.target
            and final.target == terminal.id
            and final.operation == HOSTED_DELIVERY.finalize
            and not final.prepare
            and HOSTED_DELIVERY.closeout_guard in (*phase.on_exit, *final.guards)
            for final in profile.ordinary_edges
        )
    )


def retained_local_phase(view, use, delivery_sequence, proof_reads):
    """Authenticate the one exact intervening authored close phase and guard."""
    from hashlib import sha256
    from json import dumps

    from aitm_core.evidence import LocalCompletionHold
    from aitm_core.machine.profile import load_profile
    from aitm_core.models.common import LocalOutcome
    from aitm_core.models.lifecycle import StateChange
    from aitm_core.models.operations import (
        AuthorityOrigin,
        EventAppend,
        FinalizationIntent,
        Operation,
        OperationCategory,
        PreflightOutcome,
        ReadExpectation,
        RelatedWriteSet,
        story_event_path,
    )
    from aitm_core.store.git_backend import _Record, _record_path

    later = tuple(
        event
        for raw in view.raw.splitlines(keepends=True)
        if (event := validate_envelope(raw)).sequence > delivery_sequence
    )
    transitions = tuple(event for event in later if event.type == "core.state.changed")
    if not transitions and view.life.workflow_state.state_id == HOSTED_DELIVERY.review:
        return None
    if len(transitions) != 1 or any(
        event.type
        in {
            "core.review.invalidated",
            "core.session.started",
            "core.session.ended",
            "core.attempt.implementation-rebound",
            "core.attempt.clock.changed",
        }
        for event in later
    ):
        raise LocalCompletionHold("local-delivery-phase-unavailable")
    (entered,) = transitions
    change = StateChange.model_validate_json(dumps(entered.data))
    profile = load_profile(view.policy)
    edge = next(
        (
            edge
            for edge in profile.ordinary_edges
            if edge.source == HOSTED_DELIVERY.review
        ),
        None,
    )
    guards = tuple(
        row
        for row in view.evidence.facts.get("core.guard.evaluated", ())
        if row.envelope.operation_id == entered.operation_id
    )
    if (
        edge is None
        or not local_completion_phase(profile, edge)
        or (change.edge.source, change.edge.target, change.edge.kind)
        != (edge.source, edge.target, edge.kind)
        or change.from_state.state_id != edge.source
        or change.to_state.state_id != edge.target
        or change.to_state != view.life.workflow_state
        or change.attempt != view.attempt.started.attempt
        or change.disposition is not None
        or entered.actor != view.authority.owner.actor
        or entered.policy_digest != view.policy.source.digest
        or len(guards) != 1
    ):
        raise LocalCompletionHold("local-delivery-phase-unavailable")
    (guard,) = guards
    path = _record_path(entered.operation_id)
    raw = view.repo.read_blobs(view.snapshot.tree, (path,))[path]
    if raw is None or not view.repo.has_regular_blob(view.snapshot.tree, path):
        raise LocalCompletionHold("local-delivery-phase-unavailable")
    retained = _Record.model_validate_json(raw)
    if (
        guard.payload.local_delivery_phase != use
        or guard.payload.workflow != change.to_state
        or not delivery_sequence < guard.envelope.sequence < entered.sequence
        or not guard.envelope.read_set_digest
        == entered.read_set_digest
        == guard.payload.read_set_digest
        or retained.command.operation_id != entered.operation_id
        or retained.command.local != LocalOutcome.COMPLETED
        or retained.guards != (guard.payload,)
        or retained.preflight is None
        or retained.preflight.outcome != PreflightOutcome.PASSED
        or retained.preflight.origin != AuthorityOrigin.REGISTERED
        or retained.authorization is None
        or not retained.authorization.allowed
        or retained.authorization.origin != AuthorityOrigin.REGISTERED
    ):
        raise LocalCompletionHold("local-delivery-phase-unavailable")
    journal = story_event_path(view.story)
    parent = view.repo.read_tree(retained.base)
    origin = view.repo.record_origin(view.snapshot, path)
    related = tuple(
        dict.fromkeys(
            (
                *(
                    story_event_path(number)
                    for number in view.life.relationships.blocked_by
                ),
                *(document.path for document in view.life.accepted_documents.values()),
                journal,
            )
        )
    )
    blobs = view.repo.read_blobs(parent.tree, (*related, path))
    before = blobs[journal]
    records = tuple(
        event.raw_record.removesuffix(b"\n") for event in (guard.envelope, entered)
    )
    if (
        before is None
        or blobs[path] is not None
        or view.repo.parent(origin) != parent.revision
        or view.repo.is_ancestor(origin.revision, view.snapshot.revision) is not True
        or view.repo.read_blobs(origin.tree, (journal,))[journal]
        != before.removesuffix(b"\n") + b"\n" + b"\n".join(records) + b"\n"
    ):
        raise LocalCompletionHold("local-delivery-phase-unavailable")
    read_map = {
        name: ReadExpectation(
            path=name,
            digest=sha256(blobs[name]).hexdigest() if blobs[name] is not None else None,
        )
        for name in related
    }
    read_map.update((read.path, read) for read in proof_reads)
    reads = tuple(read_map.values())
    expected = Operation(
        operation_id=entered.operation_id,
        owner=view.authority.owner,
        policy_digest=view.policy.source.digest,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind="state.transition",
            version=1,
            payload=change.model_dump_json(by_alias=True).encode(),
            related_preconditions=reads,
        ),
        change=RelatedWriteSet(
            read_set=reads, events=(EventAppend(story=view.story, records=records),)
        ),
        guards=(guard.payload,),
    )
    if (
        expected.request_digest != retained.request_digest
        or expected.change.read_set_digest != guard.payload.read_set_digest
    ):
        raise LocalCompletionHold("local-delivery-phase-unavailable")
    return guard.envelope, ReadExpectation(path=path, digest=sha256(raw).hexdigest())


def prior_review_entry(view, before_sequence: int | None = None):
    evaluated = view.evidence.facts.get("core.guard.evaluated", ())
    for raw in reversed(view.raw.splitlines()):
        event = validate_envelope(raw)
        if before_sequence is not None and event.sequence >= before_sequence:
            continue
        if event.type != "core.state.changed":
            continue
        if event.data.get("from", {}).get("state_id") == HOSTED_DELIVERY.review:
            return None
        entered = event.data.get("to", {})
        if entered.get("state_id") != HOSTED_DELIVERY.review:
            continue
        if entered.get("revision") != view.policy.workflow.digest:
            return None
        if event.policy_digest != view.policy.source.digest:
            return None
        return next(
            (
                guard
                for guard in reversed(evaluated)
                if isinstance(guard.payload, GuardEvaluated)
                and guard.envelope.operation_id == event.operation_id
                and guard.payload.guard == HOSTED_DELIVERY.candidate_guard
                and guard.payload.ok
                and guard.payload.policy_digest == view.policy.source.digest
                and guard.envelope.sequence < event.sequence
            ),
            None,
        )
    return None


def candidate_admission_matches(
    guard: GuardEvaluated,
    source: CodeReviewSource,
    *,
    attempt: str,
    generation: int,
    candidate: ExecutionCandidate,
) -> bool:
    """Check the admitted inputs without consulting mutable provider state."""
    if (source.head, source.tree) != (candidate.source.commit, candidate.source.tree):
        return False
    if (
        guard.source_commits is not None
        and guard.source_commits.candidate != candidate.source
    ):
        return False
    composed = getattr(guard, "composed_source", None)
    if composed is not None and (
        composed.attempt,
        composed.generation,
        composed.upstream.repository,
        composed.upstream.ref,
        composed.upstream_source.commit,
        composed.candidate,
    ) != (
        attempt,
        generation,
        source.repository,
        source.scope,
        source.base,
        candidate.source,
    ):
        return False
    admission = guard.candidate_admission
    if admission is None:
        # Pre-C79 histories have no managed-capture/hosted witness to compare.
        return True
    return (admission.attempt, admission.generation, admission.candidate) == (
        attempt,
        generation,
        candidate,
    ) and (admission.repository, admission.target, admission.base) == (
        source.repository,
        source.scope,
        source.base,
    )


def evaluate_completion_exit(
    identifier: str,
    basis: "CloseEvidence",
    disposition: Literal["delivered", "unverified"],
    proposed_close: "RetroInput | None",
) -> GuardDecision | None:
    """Evaluate the ordinary closeout slots from the proposed atomic sign-off."""
    if identifier not in (
        HOSTED_DELIVERY.closeout_guard,
        HOSTED_DELIVERY.terminal_guard,
        HOSTED_DELIVERY.delivered_guard,
    ):
        return None
    if proposed_close is None:
        return GuardDecision("unavailable", "authored-retrospective-required")
    if disposition == "delivered":
        if basis.proof is None:
            reason = (
                basis.requirement.value
                if basis.requirement
                else "verified-delivery-required"
            )
            return GuardDecision("unavailable", reason)
        return GuardDecision("pass", "ordinary-completion-current", reads=basis.reads)
    if identifier == HOSTED_DELIVERY.delivered_guard:
        return GuardDecision("blocked", "verified-delivery-required")
    if not proposed_close.advisory_unverified or basis.proof is not None:
        return GuardDecision("blocked", "terminal-disposition-mismatch")
    return GuardDecision("pass", "explicit-unverified-completion")
