"""Protect an attempt with an unresolved or verified delivery observation."""

from collections.abc import Mapping
from hashlib import sha256
from json import dumps
from pathlib import PurePosixPath

from aitm_core.events import StoryState
from aitm_core.models.attempts import AttemptClosed
from aitm_core.models.events import validate_envelope
from aitm_core.models.evidence import (
    ActionCompleted,
    ActionFailed,
    ActionScope,
    ActivityRecorded,
    DeliveryAdmitted,
    DeliveryVerified,
)
from aitm_core.models.lifecycle import LinkChange, StateChange
from aitm_core.models.operations import (
    AuthorityOrigin,
    Operation,
    OperationCategory,
    PreflightOutcome,
    PreflightResult,
    repository_path,
    story_event_path,
    story_scope,
)
from aitm_core.reducers.evidence import EvidenceState
from aitm_core.rules.trips import current_attempt, facts


def _affected_stories(operation: Operation) -> set[int]:
    change = operation.change
    # A dispatch probe has no writes yet. Its pinned story journal is its scope.
    if not change.events and not change.writes:
        return {
            story
            for item in change.read_set
            if (story := story_scope(item.path)) is not None
            and item.path == story_event_path(story)
        }
    return {append.story for append in change.events} | {
        story for item in change.writes if (story := story_scope(item.path)) is not None
    }


def _observation(operation: Operation, story: int, claim: DeliveryAdmitted) -> bool:
    from aitm_core.delivery.record import delivery_proof_path, read_delivery_proof

    appends, writes = operation.change.events, operation.change.writes
    if (
        operation.guards
        or operation.pending_actions
        or len(appends) != 1
        or len(writes) != 1
    ):
        return False
    append, write = appends[0], writes[0]
    if append.story != story or len(append.records) != 1:
        return False
    event = validate_envelope(append.records[0])
    if event.type != "core.delivery.verified":
        return False
    fact = DeliveryVerified.model_validate_json(dumps(event.data))
    proof = read_delivery_proof(write.content, fact)
    if proof is None or proof.authority != "managed-git" or proof.result is None:
        return False
    return (
        operation.intent.payload == proof.content
        and proof.review.story == story
        and proof.review.policy_digest == operation.policy_digest
        and write.path == delivery_proof_path(story, proof.digest)
        and operation.owner.binding == claim.binding
        and (
            fact.attempt,
            fact.generation,
            proof.target.ref,
            proof.previous_target,
            proof.result.commit,
        )
        == (claim.attempt, claim.generation, claim.target, claim.previous, claim.result)
        and f"delivery-claim:{claim.claim}" in proof.proof_refs
        and (
            proof.application is None
            or any(
                read.path == claim.path and read.digest == claim.claim
                for read in operation.change.read_set
            )
        )
    )


def _closeout(
    operation: Operation, state: StoryState, verified: DeliveryVerified
) -> bool:
    from aitm_core.signoff import CloseReceipt, _close_path

    receipt = CloseReceipt.model_validate_json(operation.intent.payload)
    active = current_attempt(state)
    if active is None or state.story_id is None or verified.receipt_digest is None:
        return False
    if (
        receipt.content != operation.intent.payload
        or receipt.operation != operation.operation_id
        or receipt.story != state.story_id
        or (receipt.attempt, receipt.generation)
        != (verified.attempt, active.generation)
        or (operation.owner.binding, operation.owner.generation)
        != (active.binding, active.generation)
        or receipt.policy != operation.policy_digest
        or receipt.disposition != "delivered"
        or receipt.delivery_digest != verified.receipt_digest
    ):
        return False
    retro_root = PurePosixPath(story_event_path(receipt.story)).parent / "retro"
    if not PurePosixPath(repository_path(receipt.retro)).is_relative_to(retro_root):
        return False
    close_path = _close_path(receipt.story, operation.operation_id)
    writes = {item.path: item.content for item in operation.change.writes}
    from aitm_core.housekeeping.routes import manifest_path

    allowed = {close_path, receipt.retro}
    audit = manifest_path(receipt.story, receipt.operation)
    if audit in writes:
        if (
            not writes[audit]
            or sha256(writes[audit]).hexdigest() != receipt.housekeeping
        ):
            return False
        allowed.add(audit)
    if writes.get(close_path) != receipt.content or writes.keys() - allowed:
        return False
    if receipt.retro in writes:
        content = writes[receipt.retro]
        if content is None or sha256(content).hexdigest() != receipt.retro_digest:
            return False
    elif not any(
        row.path == receipt.retro and row.digest == receipt.retro_digest
        for row in operation.change.read_set
    ):
        return False
    appends = tuple(
        validate_envelope(raw)
        for item in operation.change.events
        if item.story == receipt.story
        for raw in item.records
    )
    permitted = {
        "core.signoff.recorded",
        "core.outcome.recorded",
        "core.state.changed",
        "core.attempt.closed",
        "core.attempt.clock.changed",
        "core.session.ended",
        "core.action.pending",
        "core.execution.recorded",
        "core.link.changed",
    }
    if any(
        event.type not in permitted
        or (
            event.type == "core.execution.recorded"
            and event.data.get("phase") != "cancel-requested"
        )
        for event in appends
    ):
        return False
    links = [event for event in appends if event.type == "core.link.changed"]
    origin = receipt.expansion_origin
    if len(links) != int(origin is not None):
        return False
    if origin is not None:
        relationships = state.domains["lifecycle"].relationships
        expected = relationships.model_copy(
            update={
                "blocking": tuple(
                    number for number in relationships.blocking if number != origin
                )
            }
        )
        if origin not in relationships.blocking or LinkChange.model_validate_json(
            dumps(links[0].data)
        ) != LinkChange(before=relationships, after=expected):
            return False
    transitions = [event for event in appends if event.type == "core.state.changed"]
    closures = [event for event in appends if event.type == "core.attempt.closed"]
    if len(transitions) != 1 or len(closures) != 1:
        return False
    change = StateChange.model_validate_json(dumps(transitions[0].data))
    closure = AttemptClosed.model_validate_json(dumps(closures[0].data))
    return (
        (closure.attempt, closure.generation, closure.disposition)
        == (receipt.attempt, receipt.generation, "delivered")
        and change.edge.kind == "terminal"
        and change.from_state == state.domains["lifecycle"].workflow_state
        and change.to_state == receipt.workflow
        and change.to_state.terminal
        and change.disposition == "delivered"
        and change.attempt == verified.attempt
    )


def _terminal_action(operation: Operation, state: StoryState) -> bool:
    evidence = state.domains.get("evidence")
    if not isinstance(evidence, EvidenceState) or operation.change.writes:
        return False
    if operation.owner.actor.harness != "aitm-action-runner":
        return False
    appends = operation.change.events
    if appends:
        if (
            len(appends) != 1
            or appends[0].story != state.story_id
            or len(appends[0].records) != 1
        ):
            return False
        event = validate_envelope(appends[0].records[0])
        schema = {
            "core.action.completed": ActionCompleted,
            "core.action.failed": ActionFailed,
        }.get(event.type)
        if schema is None:
            return False
        action = schema.model_validate_json(operation.intent.payload)
        if action != schema.model_validate_json(dumps(event.data)):
            return False
    else:
        action = ActionScope.model_validate_json(operation.intent.payload)
    recorded = evidence.actions.get(action.key)
    scope = ActionScope.model_validate(
        action.model_dump(include=set(ActionScope.model_fields))
    )
    return (
        recorded is not None
        and recorded.pending == scope
        and action.workflow.terminal
        and state.domains["lifecycle"].workflow_state == action.workflow
    )


def _permitted(
    operation: Operation,
    state: StoryState,
    claim: DeliveryAdmitted | None,
    verified: DeliveryVerified | None,
) -> bool:
    if operation.intent.version != 1 or operation.owner.extension is not None:
        return False
    kind, category = operation.intent.kind, operation.category
    if kind == "workspace-sync" and category == OperationCategory.AUTHORED_SYNC:
        return not (operation.change.writes or operation.change.events)
    if category == OperationCategory.REVIEW_INTAKE:
        from aitm_core.reviews.source import qualified_review_intake

        return qualified_review_intake(operation)
    if category != OperationCategory.NORMAL:
        return False
    if kind == "delivery.observe" and claim is not None and verified is None:
        assert state.story_id is not None
        return _observation(operation, state.story_id, claim)
    if kind == "housekeeping.record" and verified is not None:
        from aitm_core.housekeeping.operations import root

        active = current_attempt(state)
        writes = operation.change.writes
        return bool(
            active
            and state.story_id
            and verified.receipt_digest
            and (operation.owner.binding, operation.owner.generation)
            == (active.binding, active.generation)
            and not operation.change.events
            and not operation.guards
            and not operation.pending_actions
            and len(writes) == 1
            and writes[0].path.startswith(root(state.story_id) + "/")
            and writes[0].content == operation.intent.payload
        )
    if kind == "closeout.signoff" and verified is not None:
        return _closeout(operation, state, verified)
    if kind == "core.action.result" and verified is not None:
        return _terminal_action(operation, state)
    # Retain a late activity observation without resuming an attempt or launching work.
    if kind == "core.activity.recorded" and not (
        operation.change.writes or operation.guards or operation.pending_actions
    ):
        appends = operation.change.events
        if (
            len(appends) != 1
            or appends[0].story != state.story_id
            or len(appends[0].records) != 1
        ):
            return False
        event = validate_envelope(appends[0].records[0])
        if event.type != "core.activity.recorded":
            return False
        activity = ActivityRecorded.model_validate_json(dumps(event.data))
        active = current_attempt(state)
        return active is not None and activity.attempt == active.started.attempt
    return False


def installed_local_phase(installation, checked, profile, context, states):
    """Qualify the exact installed scope; called again inside the native Git gate."""
    from aitm_core.evidence import local_delivery_guard
    from aitm_core.machine.completion_guards import local_completion_phase
    from aitm_core.machine.guards import GuardCall
    from aitm_core.machine.obligations import HOSTED_DELIVERY
    from aitm_core.machine.profile import WorkflowEdge
    from aitm_core.models.binding import StoryRef
    from aitm_core.store.workspace import BindingConflict, Workspace
    from aitm_core.verification.local_candidate import local_code

    op, snapshot = context.operation, context.snapshot
    if op.intent.kind not in {"state.transition", "local-delivery-phase.probe"}:
        return None
    scope = _affected_stories(op)
    if len(scope) != 1 or op.owner.extension is not None:
        return None
    (story,) = scope
    state = states.get(story)
    if state is None:
        return None
    claims, results = _retained_delivery(state)
    life = state.domains["lifecycle"]
    policy = checked.policy
    if claims or len(results) != 1 or not local_code(installation, policy, life.kind):
        return None
    if (
        op.intent.version != 1
        or op.category != OperationCategory.NORMAL
        or op.change.writes
        or op.pending_actions
        or op.intent.related_preconditions != op.change.read_set
        or policy is None
        or (
            op.policy_digest,
            life.workflow_state.workflow_id,
            life.workflow_state.revision,
        )
        != (policy.source.digest, profile.id, profile.source.digest)
        or op.owner.actor.harness != "aitm-cli"
        or op.owner.actor.session is None
    ):
        return None
    active = current_attempt(state)
    if (
        active is None
        or active.closed
        or active.clock_mode != "review-stopped"
        or (active.binding, active.generation, active.started.attempt)
        != (op.owner.binding, op.owner.generation, results[0].attempt)
    ):
        return None
    probe = op.intent.kind == "local-delivery-phase.probe"
    change = None
    try:
        if probe:
            proposed = WorkflowEdge.model_validate_json(op.intent.payload)
            if op.guards or op.change.events:
                return None
            edge = proposed
        else:
            change = StateChange.model_validate_json(op.intent.payload)
            edge = next(
                (
                    item
                    for item in profile.ordinary_edges
                    if (item.source, item.target)
                    == (change.edge.source, change.edge.target)
                ),
                None,
            )
    except ValueError:
        return None
    if edge is None or not local_completion_phase(profile, edge):
        return None
    if life.workflow_state.state_id != edge.source:
        return None
    workspace = Workspace(installation)
    try:
        binding = workspace.require(
            StoryRef(story=story),
            op.owner.binding,
            op.owner.generation,
            op.owner.actor.session,
        )
    except BindingConflict as error:
        return PreflightResult(outcome=PreflightOutcome.UNAVAILABLE, reason=str(error))
    decision = local_delivery_guard(
        GuardCall(
            HOSTED_DELIVERY.delivered_guard,
            1,
            "onEnter",
            snapshot,
            life,
            edge,
            {},
            op.policy_digest,
        ),
        workspace,
        binding,
        checked,
        profile,
    )
    if decision.status != "pass":
        return PreflightResult(
            outcome=PreflightOutcome.UNAVAILABLE
            if decision.status == "unavailable"
            else PreflightOutcome.BLOCKED,
            reason=decision.code,
        )
    if not probe and not _phase_batch(
        op,
        life,
        active,
        edge,
        change,
        decision,
        profile,
        policy.config.enforcement.mode,
    ):
        return None
    return PreflightResult(
        outcome=PreflightOutcome.PASSED, origin=AuthorityOrigin.REGISTERED
    )


def _phase_batch(op, life, active, edge, change, decision, profile, mode):
    destination = next(row for row in profile.states if row.id == edge.target)
    source = next(row for row in profile.states if row.id == edge.source)
    if (
        source.on_exit
        or edge.guards
        or destination.on_enter != ("core.delivery.verified",)
    ):
        return False
    if (
        len(op.change.events) != 1
        or len(op.guards) != 1
        or change.from_state != life.workflow_state
        or change.to_state.state_id != edge.target
        or change.to_state.terminal
        or change.to_state.label != destination.label
        or change.to_state.capability is not None
        or change.mode != mode
        or (change.to_state.workflow_id, change.to_state.revision)
        != (change.from_state.workflow_id, change.from_state.revision)
        or (change.edge.workflow_id, change.edge.revision)
        != (change.to_state.workflow_id, change.to_state.revision)
        or change.edge.id != f"{edge.source}->{edge.target}"
        or change.edge.kind != edge.kind
        or change.disposition is not None
        or change.replacement_story is not None
        or change.attempt != active.started.attempt
        or not set(decision.reads).issubset(op.change.read_set)
    ):
        return False
    (append,) = op.change.events
    (guard,) = op.guards
    if (
        append.story != life.story_id
        or len(append.records) != 2
        or guard.guard != "core.delivery.verified"
        or guard.slot != "onEnter"
        or guard.guard_version != "1"
        or guard.operation != op.operation_id
        or guard.policy_digest != op.policy_digest
        or guard.read_set_digest != op.change.read_set_digest
        or guard.mode != change.mode
        or guard.workflow != change.to_state
        or not guard.ok
        or guard.local_delivery_phase != decision.local_delivery_phase
        or guard.code != decision.code
    ):
        return False
    held_guard, held_change = map(validate_envelope, append.records)
    return (
        held_guard.type == "core.guard.evaluated"
        and held_change.type == "core.state.changed"
        and held_guard.data == guard.model_dump(mode="json")
        and held_change.data == change.model_dump(mode="json", by_alias=True)
    )


def _retained_delivery(
    state: StoryState,
) -> tuple[tuple[DeliveryAdmitted, ...], tuple[DeliveryVerified, ...]]:
    active = current_attempt(state)
    if active is None:
        return (), ()
    attempt = active.started.attempt
    return (
        tuple(
            row
            for row in facts(state, "core.delivery.admitted")
            if row.attempt == attempt
        ),
        tuple(
            row
            for row in facts(state, "core.delivery.verified")
            if row.attempt == attempt
        ),
    )


def implementation_binding_hold(state: StoryState) -> str | None:
    """Reject a new binding before it can stage any worktree or ref effects."""
    claims, results = _retained_delivery(state)
    if results:
        return "verified-delivery-mutation-fenced"
    if claims:
        return "delivery-observation-unresolved"
    return None


def admit_after_delivery_observation(
    snapshot: Mapping[int, StoryState],
    operation: Operation,
    *,
    phase: PreflightResult | None = None,
) -> PreflightResult:
    """Admit only exact recovery and compatible evidence once delivery is in flight."""
    protected = False
    for story in sorted(_affected_stories(operation)):
        state = snapshot.get(story)
        if state is None:
            continue
        claims, results = _retained_delivery(state)
        if not claims and not results:
            continue
        if (
            len(claims) > 1
            or len(results) > 1
            or (
                claims
                and results
                and (
                    claims[0].target != results[0].target
                    or claims[0].result != results[0].result_ref
                )
            )
        ):
            return PreflightResult(
                outcome=PreflightOutcome.UNAVAILABLE,
                reason="delivery-observation-conflicting",
            )
        protected = True
        if phase is not None and results and not claims:
            return phase
        try:
            permitted = _permitted(
                operation,
                state,
                claims[0] if claims else None,
                results[0] if results else None,
            )
        except ValueError:
            permitted = False
        if not permitted:
            return PreflightResult(
                outcome=PreflightOutcome.BLOCKED,
                reason="verified-delivery-mutation-fenced"
                if results
                else "delivery-observation-unresolved",
            )
    return (
        PreflightResult(
            outcome=PreflightOutcome.PASSED, origin=AuthorityOrigin.REGISTERED
        )
        if protected
        else PreflightResult(outcome=PreflightOutcome.NOT_APPLICABLE)
    )
