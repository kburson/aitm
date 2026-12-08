"""Issue and reconcile Core children from a reviewed parent plan entry."""

from dataclasses import replace
from hashlib import sha256

import rfc8785

from aitm_core.decomposition import (
    FrozenDecomposition,
    effective_entry_source,
    prepare_decomposition,
    prepare_plan_entry,
    reconcile_plan_entry,
)
from aitm_core.graduation import (
    CandidateFinalization,
    GraduatedRecord,
    GraduationConflict,
    GraduationService,
    completed_record,
    graduation_path,
    ordinary_finalization,
)
from aitm_core.models.common import LocalOutcome
from aitm_core.models.config import DeliveryTarget
from aitm_core.models.identity import FrozenFinalization, IdentityFact, PlanEntrySource
from aitm_core.models.lifecycle import Estimate, LinkChange, PlanEntryReconciled
from aitm_core.models.operations import (
    FinalizationIntent,
    Operation,
    OperationCategory,
    Positive,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.providers.backlog import GraduationIntent
from aitm_core.relationships import EventContext, checked_relations, read_graph
from aitm_core.rules.trips import _append, current_attempt
from aitm_core.services import backend
from aitm_core.store.backend import Snapshot
from aitm_core.store.workspace import Workspace

ENTRY_FINALIZER = "core.graduation.plan-entry"


class MissingDependency(ValueError):
    def __init__(self, entries: tuple[str, ...]):
        super().__init__("Plan-entry dependencies require issued siblings.")
        self.entries = entries


class EntryTerms(IdentityFact):
    estimate: Estimate
    dependencies: tuple[Positive, ...]


def source_pin(source: PlanEntrySource) -> str:
    return sha256(rfc8785.dumps(source.model_dump(mode="json"))).hexdigest()


def _pin(service: GraduationService, parent: int, expected_plan: str):
    prepared = service.policy()
    assert prepared.policy is not None
    snapshot = service.snapshot(prepared)
    repo = service.installation.repository
    store = backend(repo, service.installation.store)
    return prepare_decomposition(
        store, snapshot, parent, expected_plan, prepared.policy.source.digest
    ), prepared.policy


def _dependencies(repo, parent: FrozenDecomposition, key: str):
    missing, numbers, reads = [], [], []
    for dependency in parent.entry(key).dependencies:
        source = prepare_plan_entry(parent, dependency)
        record = completed_record(repo, parent.snapshot, source)
        if record is None:
            missing.append(dependency)
            continue
        if record.intent.parent != parent.parent:
            raise GraduationConflict("A dependency no longer belongs to this epic.")
        path = graduation_path(source)
        raw = repo.read_blobs(parent.snapshot.tree, (path,))[path]
        assert raw is not None
        numbers.append(record.issue.number)
        reads.append(ReadExpectation(path=path, digest=sha256(raw).hexdigest()))
    if missing:
        raise MissingDependency(tuple(missing))
    return tuple(sorted(set(numbers))), tuple(reads)


def _link_changes(lifecycles, child, old_dependencies, new_dependencies):
    left = lifecycles[child].relationships
    updated = left.model_copy(
        update={
            "blocked_by": tuple(
                sorted(
                    (set(left.blocked_by) - set(old_dependencies))
                    | set(new_dependencies)
                )
            ),
        }
    )
    changes = {child: updated} if updated != left else {}
    for number in set(left.blocked_by).symmetric_difference(updated.blocked_by):
        if number not in lifecycles:
            raise GraduationConflict("A required dependency story is unavailable.")
        right = lifecycles[number].relationships
        followers = set(right.blocking)
        if number in updated.blocked_by:
            followers.add(child)
        else:
            followers.discard(child)
        changes[number] = right.model_copy(
            update={"blocking": tuple(sorted(followers))}
        )
    return changes


def _finalize(repo, request: FinalizationIntent, candidate: CandidateFinalization):
    terms = EntryTerms.model_validate_json(request.payload)
    graph = read_graph(repo, candidate.snapshot)
    child = candidate.child
    states = candidate.tails
    lifecycles = {
        number: state.domains["lifecycle"] for number, state in states.items()
    }
    changes = _link_changes(lifecycles, child, (), terms.dependencies)
    rows = {
        number: [
            (
                "core.link.changed",
                LinkChange(before=lifecycles[number].relationships, after=after),
                "plan-dependency",
            )
        ]
        for number, after in changes.items()
    }
    rows.setdefault(child, []).append(
        ("core.estimate.set", terms.estimate, "decomposition-estimate")
    )
    related = tuple(
        _append(
            candidate.events,
            states[number],
            (graph.logs.get(story_event_path(number)) or b"")
            + b"".join(wire + b"\n" for wire in candidate.records.get(number, ())),
            events,
        )
        for number, events in sorted(rows.items())
    )
    raw_logs = {append.path: graph.logs.get(append.path) for append in related}
    return RelatedWriteSet(
        events=related,
        read_set=tuple(
            ReadExpectation(
                path=path, digest=sha256(raw).hexdigest() if raw is not None else None
            )
            for path, raw in raw_logs.items()
        ),
    )


def install_entry_finalizer(service: GraduationService) -> GraduationService:
    repo = service.installation.repository
    return replace(
        service,
        registry=service.registry.register_candidate_finalizer(
            ENTRY_FINALIZER,
            1,
            lambda request, candidate: _finalize(repo, request, candidate),
        ),
    )


def prepare_entry(
    service: GraduationService,
    parent_id: int,
    key: str,
    expected_plan: str,
    operation: str,
    target: DeliveryTarget,
) -> tuple[
    PlanEntrySource, GraduationIntent, FinalizationIntent, GraduatedRecord | None
]:
    service.check_target(target)
    parent, _ = _pin(service, parent_id, expected_plan)
    repo = service.installation.repository
    source = prepare_plan_entry(parent, key)
    existing = completed_record(repo, parent.snapshot, source)
    if existing is not None:
        graph = read_graph(repo, parent.snapshot)
        life = graph.stories.get(existing.issue.number)
        if (
            life is None
            or effective_entry_source(existing, life) != source
            or existing.intent.delivery_target != target
        ):
            raise GraduationConflict(
                "The issued child needs explicit plan-entry reconciliation."
            )
        frozen = existing.intent.finalization
        return (
            source,
            existing.intent,
            (frozen.to_intent() if frozen is not None else ordinary_finalization()),
            existing,
        )

    entry = parent.entry(key)
    numbers, reads = _dependencies(repo, parent, key)
    finalization = FinalizationIntent(
        kind=ENTRY_FINALIZER,
        version=1,
        related_preconditions=(*parent.reads, *reads),
        payload=EntryTerms(estimate=entry.proposal, dependencies=numbers)
        .model_dump_json()
        .encode(),
    )
    intent = GraduationIntent(
        operation_id=operation,
        issuer=service.installation.issuer,
        shared=service.installation.store.planning_remote is not None,
        source=source,
        delivery_target=target,
        kind=entry.kind,
        parent=parent_id,
        finalization=FrozenFinalization.from_intent(finalization),
    )
    return source, intent, finalization, None


def validate_entry_authority(
    installation, snapshot: Snapshot, policy: str, intent: GraduationIntent
) -> None:
    source = intent.source
    if not isinstance(source, PlanEntrySource) or intent.finalization is None:
        raise GraduationConflict("The plan-entry authority is unavailable.")
    request = intent.finalization.to_intent()
    repo = installation.repository
    store = backend(repo, installation.store)
    parent = prepare_decomposition(
        store, snapshot, source.parent, source.plan_digest, policy
    )
    entry = parent.entry(source.entry_key)
    numbers, reads = _dependencies(repo, parent, source.entry_key)
    if (
        request.kind != ENTRY_FINALIZER
        or request.version != 1
        or source != prepare_plan_entry(parent, source.entry_key)
        or intent.kind != entry.kind
        or intent.parent != source.parent
        or request.related_preconditions != (*parent.reads, *reads)
        or EntryTerms.model_validate_json(request.payload)
        != EntryTerms(estimate=entry.proposal, dependencies=numbers)
    ):
        raise GraduationConflict(
            "The current plan entry differs from the frozen issuance."
        )


def reconcile_decomposition(
    service: GraduationService,
    child: int,
    expected_source: str,
    expected_plan: str,
    operation_id: str,
):
    repo = service.installation.repository
    initial = service.snapshot(service.policy())
    graph = read_graph(repo, initial)
    life = graph.stories.get(child)
    if (
        life is None
        or life.graduation.source_kind != "plan-entry"
        or life.graduation.parent is None
    ):
        raise GraduationConflict("The story has no issued plan entry.")
    parent_id = life.graduation.parent
    _, _, key = life.graduation.source_id.partition(":")
    parent, policy = _pin(service, parent_id, expected_plan)
    if parent.snapshot != initial:
        raise GraduationConflict("Planning moved while pinning the reconciliation.")
    proposed = prepare_plan_entry(parent, key)
    issuance = completed_record(repo, initial, proposed)
    if issuance is None or issuance.issue.number != child:
        raise GraduationConflict("The retained issuance does not identify this child.")
    prior = effective_entry_source(issuance, life)
    history = life.plan_entry_reconciliations
    if (
        prior is not None
        and prior == proposed
        and history
        and source_pin(history[-1].previous) == expected_source
    ):
        return service.result(
            operation_id,
            initial,
            LocalOutcome.COMPLETED,
            "The reconciliation is already published.",
        ), prior
    if prior is None or source_pin(prior) != expected_source:
        raise GraduationConflict("The expected child provenance is stale.")
    active = current_attempt(graph.states[child])
    if life.workflow_state.terminal or active is not None and not active.closed:
        raise GraduationConflict(
            "Reconciliation requires a nonterminal child without an open attempt."
        )
    updated = reconcile_plan_entry(child, prior, parent, store=initial.store).current
    if updated == prior:
        return service.result(
            operation_id,
            initial,
            LocalOutcome.COMPLETED,
            "Plan-entry provenance is current.",
        ), prior
    if parent.entry(key).kind != life.kind:
        raise GraduationConflict(
            "A plan-entry change cannot change the issued story kind."
        )
    frozen = issuance.intent.finalization
    previous_dependencies = (
        history[-1].dependencies
        if history
        else EntryTerms.model_validate_json(frozen.to_intent().payload).dependencies
        if frozen is not None and frozen.kind == ENTRY_FINALIZER
        else ()
    )
    numbers, dependency_reads = _dependencies(repo, parent, key)
    changes = _link_changes(graph.stories, child, previous_dependencies, numbers)
    checked_relations(graph, changes)
    context = EventContext(
        operation_id, service.owner, service.stamp, policy.source.digest
    )
    rows = {
        number: [
            (
                "core.link.changed",
                LinkChange(before=graph.stories[number].relationships, after=after),
                "plan-dependency",
            )
        ]
        for number, after in changes.items()
    }
    reconciliation = PlanEntryReconciled(
        previous=prior, current=updated, dependencies=numbers
    )
    rows.setdefault(child, []).append(
        ("core.plan-entry.reconciled", reconciliation, "reconciled")
    )
    events = tuple(
        _append(
            context, graph.states[number], graph.logs[story_event_path(number)], facts
        )
        for number, facts in sorted(rows.items())
    )
    marker = graduation_path(proposed)
    raw = repo.read_blobs(initial.tree, (marker,))[marker]
    assert raw is not None
    reads = dict.fromkeys(
        (
            *parent.reads,
            *dependency_reads,
            ReadExpectation(path=marker, digest=sha256(raw).hexdigest()),
            *(
                ReadExpectation(path=path, digest=sha256(data).hexdigest())
                for path, data in graph.logs.items()
            ),
        )
    )
    operation = Operation(
        operation_id=operation_id,
        owner=service.owner,
        policy_digest=policy.source.digest,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind="core.plan-entry.reconcile",
            version=1,
            related_preconditions=tuple(reads),
            payload=reconciliation.model_dump_json().encode(),
        ),
        change=RelatedWriteSet(read_set=tuple(reads), events=events),
    )
    with Workspace(service.installation).lock():
        return service.commit(operation, initial), updated
