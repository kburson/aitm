"""Evaluate an epic's accepted child scope against one pinned planning snapshot."""

from dataclasses import dataclass
from hashlib import sha256
from json import dumps
from typing import Literal

from pydantic import Field, model_validator

from aitm_core.decomposition import DecompositionUnavailable, pin_accepted_document
from aitm_core.delivery.record import delivery_proof_path, read_delivery_proof
from aitm_core.events import StoryState, core_reducers, fold
from aitm_core.machine.guards import GuardCall, GuardDecision
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.decomposition import DecompositionMap, EntryKey, PlanEntry, Text
from aitm_core.models.events import EventEnvelope, validate_envelope
from aitm_core.models.evidence import DeliveryVerified, GuardEvaluated, OutcomeRecorded
from aitm_core.models.identity import IdentityFact
from aitm_core.models.lifecycle import LifecycleState, Positive
from aitm_core.models.operations import ReadExpectation, story_event_path
from aitm_core.reducers.evidence import EvidenceState, ObservedFact
from aitm_core.store.backend import Blobs

CURRENT = "aggregate-required-scope-current"


class ScopeResolution(IdentityFact):
    story: Positive
    disposition: Literal["abandoned", "superseded", "duplicate"]
    reason: Text
    replacement: Positive | None = None
    resolved_dependents: tuple[EntryKey, ...] = ()

    @model_validator(mode="after")
    def check_resolution(self):
        if (self.disposition != "abandoned") != (self.replacement is not None):
            raise ValueError("Scope resolution and replacement disagree.")
        if self.replacement == self.story:
            raise ValueError("Scope cannot be resolved by the same story.")
        if len(self.resolved_dependents) != len(set(self.resolved_dependents)):
            raise ValueError("Scope resolution repeats a dependent.")
        return self


class AggregatePlan(IdentityFact):
    integration_owner: EntryKey | None = None
    upstream: DeliveryTarget | None = None
    scope_resolutions: dict[EntryKey, ScopeResolution] = Field(default_factory=dict)

    @model_validator(mode="after")
    def check_upstream(self):
        if (self.integration_owner is None) != (self.upstream is None):
            raise ValueError(
                "Integration scope requires both owner and upstream target."
            )
        return self


@dataclass(frozen=True, slots=True)
class Child:
    life: LifecycleState
    state: StoryState
    terminal: EventEnvelope | None


@dataclass(frozen=True, slots=True)
class PinnedScope:
    header: dict
    entries: dict[EntryKey, PlanEntry]
    children: dict[EntryKey, Child]
    reads: tuple[ReadExpectation, ...]


def _child(raw: bytes, number: int) -> Child:
    lines = raw.splitlines(keepends=True)
    state = fold(lines, core_reducers())
    life = state.domains.get("lifecycle")
    if state.story_id != number or not isinstance(life, LifecycleState):
        raise ValueError("Child event history has a different identity.")
    terminal = None
    if life.workflow_state.terminal:
        terminal = next(
            (
                event
                for line in reversed(lines)
                if (event := validate_envelope(line)).type == "core.state.changed"
            ),
            None,
        )
    return Child(life, state, terminal)


def _facts(child: Child, label: str) -> tuple[ObservedFact, ...]:
    evidence = child.state.domains.get("evidence")
    return evidence.facts.get(label, ()) if isinstance(evidence, EvidenceState) else ()


def _delivery_candidates(child: Child) -> tuple[ObservedFact, ...]:
    if child.terminal is None:
        return ()
    transition = child.life.transitions[-1]
    if transition.disposition != "delivered" or transition.attempt is None:
        return ()
    return tuple(
        row
        for row in _facts(child, "core.delivery.verified")
        if isinstance(row.payload, DeliveryVerified)
        and row.payload.attempt == transition.attempt
        and row.payload.receipt_digest is not None
        and row.envelope.sequence < child.terminal.sequence
        and row.envelope.policy_digest == child.terminal.policy_digest
    )


def delivery_evidence_paths(epic: LifecycleState, blobs: Blobs) -> tuple[str, ...]:
    """Find the immutable C39 receipt paths in the already pinned child logs."""
    return tuple(
        dict.fromkeys(
            delivery_proof_path(number, row.payload.receipt_digest)
            for number in epic.relationships.children
            if (raw := blobs.get(story_event_path(number)))
            for row in _delivery_candidates(_child(raw, number))
        )
    )


def _delivery_reads(child: Child, blobs: Blobs) -> tuple[ReadExpectation, ...] | None:
    terminal = child.terminal
    if terminal is None or child.life.transitions[-1].disposition != "delivered":
        return None
    if child.life.kind == "epic":
        return (
            ()
            if any(
                isinstance(row.payload, GuardEvaluated)
                and row.envelope.operation_id == terminal.operation_id
                and row.payload.guard == "core.closeout.terminal-disposition-valid"
                and row.payload.ok
                and row.payload.code == CURRENT
                for row in _facts(child, "core.guard.evaluated")
            )
            else None
        )

    outcomes = tuple(
        row.payload
        for row in _facts(child, "core.outcome.recorded")
        if isinstance(row.payload, OutcomeRecorded)
        and row.envelope.operation_id == terminal.operation_id
        and row.envelope.policy_digest == terminal.policy_digest
        and row.payload.phase == "close"
        and row.payload.disposition == "delivered"
        and row.payload.workflow == child.life.workflow_state
    )
    if len(outcomes) != 1:
        return None
    delivered = []
    for row in _delivery_candidates(child):
        fact = row.payload
        path = delivery_proof_path(child.life.story_id, fact.receipt_digest)
        if {path, f"delivery:{row.envelope.id}"} - set(outcomes[0].proof_refs):
            continue
        proof = read_delivery_proof(blobs.get(path), fact)
        if (
            proof is not None
            and proof.review.story == child.life.story_id
            and proof.target == child.life.graduation.delivery_target
            and (proof.method == "archive") == (child.life.kind == "spike")
        ):
            delivered.append(ReadExpectation(path=path, digest=proof.digest))
    return tuple(delivered) if len(delivered) == 1 else None


def _resolved(
    entry: EntryKey,
    resolution: ScopeResolution,
    child: Child,
    entries: dict[EntryKey, PlanEntry],
    children: dict[EntryKey, Child],
    delivered: set[EntryKey],
) -> bool:
    if child.terminal is None or child.life.story_id != resolution.story:
        return False
    transition = child.life.transitions[-1]
    if (transition.disposition, transition.replacement_story) != (
        resolution.disposition,
        resolution.replacement,
    ):
        return False
    if resolution.replacement is not None and not any(
        key in delivered and record.life.story_id == resolution.replacement
        for key, record in children.items()
    ):
        return False
    affected = {
        key
        for key, record in children.items()
        if entry in entries[key].dependencies
        or child.life.story_id in record.life.relationships.blocked_by
    }
    return set(resolution.resolved_dependents) == affected


def pin_aggregate_scope(call: GuardCall) -> PinnedScope | GuardDecision:
    """Reuse the C29 pickup proof for evaluation of required completion."""
    epic = call.story
    design = epic.accepted_documents.get("design")
    if design is None or design.policy_digest != call.policy_digest:
        return GuardDecision("unavailable", "aggregate-design-unavailable")
    _, design_read = pin_accepted_document(
        epic.story_id, design, call.blobs.get(design.path)
    )
    plan = epic.accepted_documents.get("plan")
    if epic.kind != "epic" or plan is None or plan.policy_digest != call.policy_digest:
        raise DecompositionUnavailable(
            "Current accepted aggregate plan is unavailable."
        )
    header, plan_read = pin_accepted_document(
        epic.story_id, plan, call.blobs.get(plan.path)
    )
    raw_entries = header.get("decomposition")
    if raw_entries is None:
        return GuardDecision("unavailable", "accepted-decomposition-unavailable")
    entries = DecompositionMap.model_validate_json(dumps(raw_entries)).root
    if not epic.relationships.children:
        return GuardDecision("blocked", "accepted-child-scope-empty")

    children = {}
    reads = [design_read, plan_read]
    for number in epic.relationships.children:
        if number == epic.story_id:
            return GuardDecision("blocked", "aggregate-self-target")
        path = story_event_path(number)
        raw = call.blobs.get(path)
        if not raw:
            return GuardDecision(
                "unavailable", "child-evidence-unavailable", str(number)
            )
        child = _child(raw, number)
        graduation = child.life.graduation
        parent, _, key = graduation.source_id.partition(":")
        if (
            parent != str(epic.story_id)
            or key not in entries
            or key in children
            or graduation.source_kind != "plan-entry"
            or graduation.parent != epic.story_id
            or child.life.relationships.parent != epic.story_id
            or graduation.source_digest != entries[key].digest
            or child.life.kind != entries[key].kind
        ):
            return GuardDecision("blocked", "stale-child-scope", str(number))
        children[key] = child
        reads.append(ReadExpectation(path=path, digest=sha256(raw).hexdigest()))
    if children.keys() != entries.keys():
        return GuardDecision("blocked", "accepted-child-scope-incomplete")
    return PinnedScope(header, entries, children, tuple(reads))


def aggregate_children(call: GuardCall) -> GuardDecision:
    """Compose only accepted child scope, verified delivery, and explicit resolutions."""
    pinned = pin_aggregate_scope(call)
    if isinstance(pinned, GuardDecision):
        return pinned
    entries, children = pinned.entries, pinned.children
    reads = list(pinned.reads)
    scope = AggregatePlan.model_validate_json(
        dumps(pinned.header.get("aggregation", {}))
    )
    if (
        set(scope.scope_resolutions) - entries.keys()
        or scope.integration_owner is not None
        and scope.integration_owner not in entries
    ):
        return GuardDecision("blocked", "aggregate-plan-scope-invalid")

    delivered = set()
    for key, child in children.items():
        proof_reads = _delivery_reads(child, call.blobs)
        if proof_reads is not None:
            delivered.add(key)
            reads.extend(proof_reads)

    owner = scope.integration_owner
    if owner is not None:
        nominated = children[owner].life
        if (
            nominated.kind not in {"story", "defect"}
            or nominated.graduation.delivery_target != scope.upstream
            or call.story.graduation.delivery_target not in (None, scope.upstream)
        ):
            return GuardDecision(
                "blocked", "aggregate-integration-target-mismatch", owner
            )
        if owner not in delivered or owner in scope.scope_resolutions:
            return GuardDecision(
                "blocked", "aggregate-integration-delivery-required", owner
            )

    for key, child in children.items():
        resolution = scope.scope_resolutions.get(key)
        if resolution is not None:
            if not _resolved(key, resolution, child, entries, children, delivered):
                return GuardDecision(
                    "blocked", "aggregate-scope-resolution-inapplicable", key
                )
        elif key not in delivered:
            return GuardDecision("blocked", "aggregate-required-child-undelivered", key)
    return GuardDecision("pass", CURRENT, reads=tuple(reads))
