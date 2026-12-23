"""Join an independently reviewed issued-child checklist to current JIT and custody."""

import rfc8785

from aitm_core.decomposition import (
    pin_accepted_document,
    prepare_decomposition,
    prepare_plan_entry,
)
from aitm_core.documents import _parse
from aitm_core.events import UnavailableReducer, core_reducers, fold
from aitm_core.graduation import GraduatedRecord, graduation_path
from aitm_core.jit import Baseline, Coverage, assess_jit
from aitm_core.machine.guards import GuardDecision
from aitm_core.machine.jit_scope import (
    AcceptedEntry,
    JitScopeRecord,
    ScopeReviews,
    evaluate_jit_scope,
)
from aitm_core.machine.local_pickup import observe_implementation_holder
from aitm_core.machine.pickup_basis import (
    ChildJitBasis,
    PickupBasisRequest,
    SourceObservation,
    evaluate_pickup_basis,
)
from aitm_core.models.attempts import BindingPurpose, Positive, Text
from aitm_core.models.binding import StoryRef
from aitm_core.models.decomposition import PlanEntry
from aitm_core.models.events import validate_envelope
from aitm_core.models.operations import story_event_path
from aitm_core.models.plan_entry import IdentityFact, PlanEntrySource


class ChildPlan(IdentityFact):
    entry: PlanEntrySource
    parent_generation: Positive
    proposed: PlanEntry
    coverage: tuple[Text, ...]
    checklist: Text


def _require(ok):
    if not ok:
        raise ValueError("issued child evidence is not current")


def _journal(store, call, number):
    path = story_event_path(number)
    raw = store.read(call.snapshot, (path,))[path]
    if not raw:
        raise ValueError("missing history")
    lines = raw.splitlines(keepends=True)
    state = fold(lines, core_reducers())
    _require(state.story_id == number)
    return state.domains["lifecycle"], lines


def _documents(store, call, life, reads):
    def pin(role):
        accepted = life.accepted_documents[role]
        _require(
            accepted.role == role
            and accepted.policy_digest == call.policy_digest
            and set(accepted.levels) & {"spr", "xpr"}
            and accepted.review_refs
            and all(r.strip() for r in accepted.review_refs)
        )
        raw = store.read(call.snapshot, (accepted.path,))[accepted.path]
        header, read = pin_accepted_document(life.story_id, accepted, raw)
        reads.append(read)
        return accepted, header, raw

    pin("design")
    return pin("plan")


def _coverage(call, lease, lines, plan, header, details):
    latest = next(
        (
            event
            for line in reversed(lines)
            if (event := validate_envelope(line)).type == "core.jit.recorded"
        ),
        None,
    )
    jit = call.story.jit
    _require(
        latest
        and latest.policy_digest == call.policy_digest
        and jit
        and jit.outcome == "accepted"
        and jit.baseline_kind == "source"
        and jit.baseline_snapshot
        and jit.code_baseline == jit.baseline_snapshot.commit
        and jit.reviewed_revisions == (jit.code_baseline,)
        and jit.coverage_paths == details.coverage
        and header.get("source")
        == f"source:{jit.code_baseline}:{jit.baseline_snapshot.tree}"
    )
    child = Coverage(
        baseline=Baseline(kind="source", snapshot=jit.baseline_snapshot),
        plan_digest=jit.plan_digest,
        plan_generation=jit.plan_generation,
        attempt=jit.attempt,
        attempt_generation=jit.attempt_generation,
        paths=jit.coverage_paths,
        complete=jit.coverage_status == "complete",
    )
    current = Baseline(kind="source", snapshot=lease.source)
    _require(
        assess_jit(
            child,
            current,
            plan_digest=plan.canonical_digest,
            plan_generation=plan.plan_generation,
            attempt=lease.attempt,
            attempt_generation=lease.generation,
        ).applicable
    )
    return child, SourceObservation(current)


def _qualify(call, store, lease, installation, owner, workflow):
    story = call.story
    n = story.story_id
    target = story.delivery_target
    _require(
        story.kind in ("story", "defect")
        and story.graduation.source_kind == "plan-entry"
        and story.workflow_state.state_id == "plan"
        and story.workflow_state.revision == workflow
        and target
        and target.repository == installation.code_repository
        and lease.anchor == installation.store
        and lease.scope == StoryRef(story=n)
        and lease.purpose == BindingPurpose.IMPLEMENTATION
        and lease.active
        and lease.attempt
        and lease.source
        and lease.branch
        and (lease.identity, lease.generation, lease.session)
        == (owner.binding, owner.generation, owner.actor.session)
    )
    child, lines = _journal(store, call, n)
    _require(child == story)
    holder = observe_implementation_holder(installation, lease, call, b"".join(lines))
    _require(isinstance(holder, str))
    reads = []
    plan, header, raw = _documents(store, call, child, reads)
    body = _parse(raw).body
    details = ChildPlan.model_validate_json(body)
    canonical = rfc8785.dumps(details.model_dump(mode="json", exclude_unset=True))
    _require(body in (canonical, canonical + b"\n") and details.checklist.strip())
    coverage, source = _coverage(call, lease, lines, plan, header, details)
    entry = details.entry
    _require(
        story.relationships.parent == entry.parent
        and story.graduation.parent == entry.parent
        and n != entry.parent
    )
    parent, _ = _journal(store, call, entry.parent)
    _require(
        parent.kind == "epic"
        and parent.workflow_state.state_id == "dev"
        and parent.workflow_state.revision == workflow
        and parent.workflow_state.workflow_id == story.workflow_state.workflow_id
        and parent.relationships.children.count(n) == 1
    )
    parent_plan, _, _ = _documents(store, call, parent, reads)
    frozen = prepare_decomposition(
        store, call.snapshot, entry.parent, entry.plan_digest, call.policy_digest
    )
    proposed = frozen.entry(entry.entry_key)
    _require(
        frozen.plan_generation == details.parent_generation
        and prepare_plan_entry(frozen, entry.entry_key) == entry
        and proposed == details.proposed
        and proposed.kind == story.kind
    )
    path = graduation_path(entry)
    record = GraduatedRecord.model_validate_json(
        store.read(call.snapshot, (path,))[path]
    )
    _require(
        record.issue.issuer == installation.issuer
        and record.issue.number == n
        and story.graduation.source_intent == record.intent.operation_id
        and story.graduation.issue
        == f"{installation.issuer.backlog}:{installation.issuer.backlog_repository}#{n}"
        and record.intent.delivery_target == target
        and record.workflow_digest == workflow
    )
    # Only the parent coordinates change after independently validating child coverage.
    projected = coverage.model_copy(
        update=dict(
            plan_digest=frozen.plan_digest, plan_generation=frozen.plan_generation
        )
    )
    basis = ChildJitBasis(
        entry, projected, source, lease.attempt, lease.generation, details.checklist
    )
    result = evaluate_pickup_basis(
        store, call.snapshot, PickupBasisRequest(n, call.policy_digest, basis)
    )
    _require(
        result.kind == "child-jit"
        and result.status == "current"
        and result.scope_required
        and result.entry == proposed
        and result.source == lease.source
    )
    scope = evaluate_jit_scope(
        AcceptedEntry(
            entry,
            proposed,
            parent_plan.path,
            frozen.plan_generation,
            call.policy_digest,
        ),
        JitScopeRecord(entry, details.proposed, details.checklist),
        ScopeReviews(),
    )
    _require(scope.status == "current" and not scope.changes)
    return GuardDecision(
        "pass",
        "issued-child-jit-current",
        reads=tuple(dict.fromkeys((*reads, *result.reads))),
        source=lease.source,
        plan_generation=plan.plan_generation,
    )


def qualify_child(call, store, lease, installation, owner, workflow):
    try:
        return _qualify(call, store, lease, installation, owner, workflow)
    except (KeyError, ValueError, UnavailableReducer, TypeError):
        return GuardDecision("blocked", "issued-child-evidence-not-current")
