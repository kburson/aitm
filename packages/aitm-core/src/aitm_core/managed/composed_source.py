"""Prove an integration owner's exact source from retained child deliveries."""

from collections.abc import Callable
from dataclasses import dataclass, replace
from hashlib import sha256
from json import dumps

from aitm_core.aggregation import (
    AggregatePlan,
    _child,
    _delivery_reads,
    _resolved,
    delivery_evidence_paths,
    pin_aggregate_scope,
)
from aitm_core.delivery.proofs import VerifiedDeliveryProof
from aitm_core.delivery.trees import clean_integration_tree, commit_and_parents
from aitm_core.events import UnavailableReducer
from aitm_core.machine.guards import GuardCall, GuardDecision
from aitm_core.managed.incarnations import (
    Incarnation,
    IncarnationRecord,
    ManagedConflict,
    _SourceOwner,
)
from aitm_core.managed.provision import (
    BootstrapProvenance,
    _ProvisionIntent,
    provision_intent_path,
    read_provision_readback,
)
from aitm_core.models.attempts import AttemptRecord, SourceSnapshot
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.evidence import ComposedSourceReceipt
from aitm_core.models.operations import ReadExpectation, story_event_path
from aitm_core.providers.githost import FetchResult
from aitm_core.store.backend import Backend, Snapshot
from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.objects import GitCommandError, Repository, UnknownTree
from aitm_core.store.remote import read_enumerated_direct_ref


@dataclass(frozen=True, slots=True)
class ComposedSourceObservation:
    """Current qualified resource and upstream readback from managed authority."""

    snapshot: Snapshot
    resource: IncarnationRecord
    upstream: FetchResult
    upstream_incarnation: str | None


type ComposedSourcePort = Callable[[GuardCall], ComposedSourceObservation | None]


@dataclass(frozen=True, slots=True)
class CompositionHistory:
    deliveries: tuple[str, ...]
    bootstrap: str | None
    refresh: str | None


def _first_parent_range(repo: Repository, base: str, tip: str) -> list[str] | None:
    if base == tip:
        return []
    history = repo.replay_revisions(base, tip)
    if not history or repo.commit_header_parents(history[0])[:1] != (base,):
        return None
    return history


def _child_history(repo: Repository, proof: VerifiedDeliveryProof) -> list[str]:
    if proof.result is None or proof.previous_target is None:
        raise ValueError("A component delivery requires an exact Git result.")
    result, parents = commit_and_parents(repo, proof.result.commit)
    history = _first_parent_range(repo, proof.previous_target, result.commit)
    if (
        result != proof.result
        or parents != proof.ordered_parents
        or not history
        or any(
            commit_and_parents(repo, row.source.commit)[0] != row.source
            or commit_and_parents(repo, row.result.commit)[0] != row.result
            for row in proof.mapping
        )
    ):
        raise ValueError("The component delivery mapping is stale or inexplicable.")
    if proof.method == "fast-forward":
        return history
    mapped = list(dict.fromkeys(row.result.commit for row in proof.mapping))
    if (
        mapped != history
        or proof.method != "rebase"
        and len(history) != 1
        or proof.method in {"rebase", "squash"}
        and any(len(repo.commit_header_parents(revision)) != 1 for revision in history)
    ):
        raise ValueError("The component mapping leaves unexplained result history.")
    return history


def reconcile_history(
    repo: Repository,
    resource: Incarnation,
    current_upstream: SourceSnapshot,
    candidate: SourceSnapshot,
    proofs: tuple[VerifiedDeliveryProof, ...],
    bootstrap: BootstrapProvenance | None,
) -> CompositionHistory:
    """Explain every first-parent step using verified results and a qualified refresh."""
    if (
        read_enumerated_direct_ref(repo, resource.source.ref) != candidate.commit
        or commit_and_parents(repo, candidate.commit)[0] != candidate
        or commit_and_parents(repo, current_upstream.commit)[0] != current_upstream
    ):
        raise ValueError("The composed source or upstream snapshot is stale.")
    if candidate.tree == current_upstream.tree:
        raise ValueError("The composed source delta is empty.")
    initial, _ = commit_and_parents(repo, resource.target_base)
    if repo.is_ancestor(initial.commit, current_upstream.commit) is not True:
        raise ValueError(
            "The current upstream has no qualified advance from the initial base."
        )

    if resource.source_head != initial.commit:
        original, parents = commit_and_parents(repo, resource.source_head)
        if (
            bootstrap is None
            or (bootstrap.commit, bootstrap.parent, bootstrap.unchanged_tree)
            != (original.commit, initial.commit, initial.tree)
            or original.tree != initial.tree
            or parents != (initial.commit,)
        ):
            raise ValueError(
                "The provisioning bootstrap lacks exact recorded provenance."
            )
    elif bootstrap is not None:
        raise ValueError("The resource has no recorded bootstrap change.")

    by_base = {proof.previous_target: proof for proof in proofs}
    if (
        not proofs
        or len(by_base) != len(proofs)
        or len({proof.review.story for proof in proofs}) != len(proofs)
        or any(
            proof.target != resource.source or proof.result is None for proof in proofs
        )
    ):
        raise ValueError(
            "Component receipts are empty, ambiguous or target a different ref."
        )

    current = current_upstream.commit
    history = _first_parent_range(repo, current, candidate.commit)
    has_current_upstream = history is not None
    if history is None:
        current = initial.commit
        history = _first_parent_range(repo, current, candidate.commit)
    if not history:
        raise ValueError("The candidate does not cover its pinned upstream history.")

    used = []
    observed_bootstrap = refresh = None
    step = 0
    while step < len(history):
        revision = history[step]
        if (
            bootstrap is not None
            and revision == bootstrap.commit
            and current == initial.commit
        ):
            observed_bootstrap = revision
        elif (
            proof := by_base.get(current)
        ) is not None and proof.result.commit in history[step:]:
            mapped = _child_history(repo, proof)
            if history[step : step + len(mapped)] != mapped:
                raise ValueError(
                    "The candidate has unexplained history inside a component mapping."
                )
            used.append(proof.digest)
            step += len(mapped)
            current = mapped[-1]
            continue
        elif not has_current_upstream:
            result, parents = commit_and_parents(repo, revision)
            if parents != (
                current,
                current_upstream.commit,
            ) or result.tree != clean_integration_tree(
                repo, current, current_upstream.commit, initial.commit
            ):
                raise ValueError(
                    "The candidate does not contain the exact refreshed upstream."
                )
            refresh = revision
            has_current_upstream = True
        else:
            raise ValueError("The candidate contains unexplained history.")
        step += 1
        current = revision
    if not has_current_upstream:
        raise ValueError("The candidate has not incorporated the current upstream.")
    if len(used) != len(proofs):
        raise ValueError(
            "The candidate leaves unexplained component delivery receipts."
        )
    return CompositionHistory(tuple(used), observed_bootstrap, refresh)


def _resource_basis(
    store: Backend, call: GuardCall, observed: ComposedSourceObservation
):
    record = observed.resource
    resource = record.incarnation
    owner = _SourceOwner.from_incarnation(resource)
    next_record = record.model_copy(update={"revision": record.revision + 1})
    paths = (owner.path, record.path, next_record.path, provision_intent_path(resource))
    blobs = dict(store.read(call.snapshot, paths))
    owner_raw, record_raw, next_raw, provision_raw = (blobs[path] for path in paths)
    if (
        owner_raw is None
        or _SourceOwner.model_validate_json(owner_raw) != owner
        or record_raw is None
        or IncarnationRecord.model_validate_json(record_raw) != record
        or next_raw is not None
        or provision_raw is None
        or record.settled_branch_proof is None
        or record.draft is None
        or record.draft.state != "settled"
    ):
        raise ValueError("Current managed resource authority is unavailable.")
    intent = _ProvisionIntent.model_validate_json(provision_raw)
    if intent.incarnation != resource or intent.path != paths[-1]:
        raise ValueError("Retained provisioning identifies another incarnation.")

    def retained(path: str) -> bytes | None:
        blobs.update(store.read(call.snapshot, (path,)))
        return blobs[path]

    read_provision_readback(record, "branch", retained)
    read_provision_readback(record, "draft", retained)
    return intent, tuple(
        ReadExpectation(
            path=path, digest=sha256(raw).hexdigest() if raw is not None else None
        )
        for path, raw in blobs.items()
    )


def _components(store: Backend, call: GuardCall, resource: Incarnation):
    parent_number = call.story.relationships.parent
    if parent_number is None or parent_number == call.story.story_id:
        raise ValueError("The story has no qualified integration parent.")
    parent_path = story_event_path(parent_number)
    parent_raw = store.read(call.snapshot, (parent_path,))[parent_path]
    if parent_raw is None:
        raise ValueError("The accepted integration parent is unavailable.")
    epic = _child(parent_raw, parent_number).life
    paths = (
        *(document.path for document in epic.accepted_documents.values()),
        *(story_event_path(number) for number in epic.relationships.children),
    )
    blobs = dict(store.read(call.snapshot, paths))
    blobs.update(store.read(call.snapshot, delivery_evidence_paths(epic, blobs)))
    scope = pin_aggregate_scope(replace(call, story=epic, blobs=blobs))
    if isinstance(scope, GuardDecision):
        raise ValueError(scope.reason or scope.code)
    plan = AggregatePlan.model_validate_json(dumps(scope.header.get("aggregation", {})))
    owner_key = plan.integration_owner
    owner = scope.children.get(owner_key) if owner_key is not None else None
    if (
        owner is None
        or owner.life != call.story
        or plan.upstream != resource.target
        or call.story.delivery_target != resource.target
        or owner_key in plan.scope_resolutions
        or set(plan.scope_resolutions) - scope.children.keys()
    ):
        raise ValueError(
            "The accepted Plan does not designate this owner and upstream."
        )

    deliveries = {}
    reads = [
        ReadExpectation(path=parent_path, digest=sha256(parent_raw).hexdigest()),
        *scope.reads,
    ]
    for key, child in scope.children.items():
        if key == owner_key:
            continue
        proof_reads = _delivery_reads(child, blobs)
        if proof_reads:
            proof = VerifiedDeliveryProof.model_validate_json(
                blobs[proof_reads[0].path]
            )
            if proof.target == resource.source and proof.result is not None:
                deliveries[key] = proof
                reads.extend(proof_reads)
    for key, child in scope.children.items():
        if key == owner_key:
            continue
        disposition = plan.scope_resolutions.get(key)
        if disposition is not None:
            if not _resolved(
                key, disposition, child, scope.entries, scope.children, set(deliveries)
            ):
                raise ValueError("The accepted component disposition is not verified.")
        elif key not in deliveries:
            raise ValueError(
                "A required component delivery is missing or targets another ref."
            )
    return tuple(deliveries.values()), tuple(reads)


def observe_composed_source(
    call: GuardCall,
    repo: Repository,
    store: Backend,
    binding: Binding,
    attempt: AttemptRecord,
    candidate: SourceSnapshot,
    observed: ComposedSourceObservation,
) -> GuardDecision:
    """Qualify source at the current C76 guard call using immutable Core evidence."""
    record, upstream = observed.resource, observed.upstream
    resource = record.incarnation
    target = upstream.observation
    custody = record.custody
    if (
        observed.snapshot != call.snapshot
        or call.story.kind not in {"story", "defect"}
        or binding.scope != StoryRef(story=call.story.story_id)
        or binding.branch != resource.source.ref
        or resource.key.story != call.story.story_id
        or custody.kind != "session"
        or (custody.principal, custody.attempt, custody.generation)
        != (binding.session, binding.attempt, binding.generation)
        or upstream.target.repository != resource.target.repository
        or upstream.target.ref.name != resource.target.ref
        or resource.target_incarnation != observed.upstream_incarnation
        or call.story.delivery_target != resource.target
        or target is None
        or target.observed_commit is None
        or not upstream.evidence
        or record.retirement.fence is not None
        or attempt.source is None
    ):
        return GuardDecision("blocked", "composed-source-resource-mismatch")
    try:
        intent, resource_reads = _resource_basis(store, call, observed)
        proofs, component_reads = _components(store, call, resource)
        current_upstream = commit_and_parents(repo, target.observed_commit)[0]
        if commit_and_parents(repo, attempt.source.commit)[0] != attempt.source or (
            attempt.source.commit != resource.source_head
            and repo.is_ancestor(attempt.source.commit, candidate.commit) is not True
        ):
            return GuardDecision("blocked", "composed-source-attempt-baseline-stale")
        history = reconcile_history(
            repo, resource, current_upstream, candidate, proofs, intent.bootstrap
        )
    except (
        GitCommandError,
        ManagedConflict,
        OSError,
        UnknownTree,
        UnavailableReducer,
        ValidationRejected,
    ) as error:
        return GuardDecision("unavailable", "composed-source-unavailable", str(error))
    except ValueError as error:
        return GuardDecision("blocked", "composed-source-unqualified", str(error))
    return GuardDecision(
        "pass",
        "candidate-source-composed",
        reads=(*resource_reads, *component_reads),
        composed_source=ComposedSourceReceipt(
            story=call.story.story_id,
            attempt=attempt.started.attempt,
            generation=attempt.generation,
            binding=binding.identity,
            attempt_source=attempt.source,
            branch=resource.source.ref,
            incarnation=resource.identity,
            upstream=resource.target,
            upstream_incarnation=observed.upstream_incarnation,
            provisioned_base=resource.target_base,
            upstream_source=current_upstream,
            candidate=candidate,
            deliveries=history.deliveries,
            bootstrap=history.bootstrap,
            refresh=history.refresh,
        ),
    )
