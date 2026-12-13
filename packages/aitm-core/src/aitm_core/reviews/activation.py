"""Record and activate qualified reviews through the installed planning CAS."""

from dataclasses import dataclass, replace
from datetime import UTC, datetime
from hashlib import sha256
from uuid import uuid4

from aitm_core.config import PolicySnapshot
from aitm_core.events import StoryState, core_reducers, fold
from aitm_core.ext.registry import RegistryStatus, load_extensions
from aitm_core.machine.completion_guards import (
    candidate_admission_matches,
    prior_review_entry,
)
from aitm_core.machine.guards import GuardCall
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.profile import load_profile
from aitm_core.machine.rework import last_review_exit
from aitm_core.machine.source_guards import evaluate_source_exit
from aitm_core.models.attempts import (
    AttemptRecord,
    BindingPurpose,
    ClockChanged,
    ExecutionRecorded,
)
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome
from aitm_core.models.events import EventActor
from aitm_core.models.evidence import (
    CandidateAdmissionEvidence,
    ComposedSourceReceipt,
    LocalCandidateAdmissionEvidence,
    ReviewActivated,
    ReviewInvalidated,
    ReviewRecorded,
)
from aitm_core.models.lifecycle import LifecycleState
from aitm_core.models.operations import (
    AuthorityOrigin,
    BlobWrite,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    ReadExpectation,
    RelatedWriteSet,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.models.source_review import (
    CodeReviewSource,
    ReviewBindingHistory,
    ReviewObservation,
    ReviewRecovery,
    SourceReviewRecord,
)
from aitm_core.models.verification import CaptureManifest
from aitm_core.reducers.evidence import EvidenceState, implementation_participants
from aitm_core.relationships import EventContext
from aitm_core.reviews import deliverable as spike_review
from aitm_core.reviews.source import (
    ReviewCapsule,
    capsule_path,
    outstanding,
    read_capsule,
    validate_outstanding,
)
from aitm_core.reviews.source_record import SourceReviewRefusal, validate_source_review
from aitm_core.reviews.topology import (
    IdentityBinding,
    IdentityMapping,
    IdentityRelation,
    compare_participants,
    resolve_participant,
)
from aitm_core.rules.trips import _append, current_attempt, expansion_child
from aitm_core.services import (
    PolicyPreflight,
    ServicePorts,
    backend,
    mutate,
    preflight_policy,
)
from aitm_core.store.backend import OperationResult, Snapshot
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.workspace import Workspace
from aitm_core.verification.capture import manifest_applicable
from aitm_core.verification.guards import (
    VerificationBasis,
    candidate_guard,
    latest_managed_pre_push,
)
from aitm_core.verification.local_candidate import (
    LocalCandidateBasis,
    LocalCandidateHold,
    local_code,
    qualify_local_candidate,
    read_local_effectiveness,
)
from aitm_core.verification.receipts import read_retained_capture


class ReviewUnavailable(ValueError):
    """A required authoritative review input is unavailable."""


class MissingReviewCapsule(SourceReviewRefusal):
    """An event names a capsule absent from the pinned planning snapshot."""

    def __init__(self, *, terminal: bool):
        super().__init__("Retained review capsule is missing or changed.")
        self.terminal = terminal


class ReviewCustodyMismatch(SourceReviewRefusal):
    """The local lease and retained attempt name different authority."""


@dataclass(frozen=True, slots=True)
class ReviewAuthority:
    workspace: Workspace
    story: int
    binding: str
    generation: int
    session: str
    ports: ServicePorts = ServicePorts()

    @property
    def owner(self) -> OperationOwner:
        return OperationOwner(
            actor=EventActor(kind="tool", harness="aitm-cli", session=self.session),
            binding=self.binding,
            generation=self.generation,
        )

    def require(self) -> Binding:
        return self.workspace.require(
            StoryRef(story=self.story), self.binding, self.generation, self.session
        )


@dataclass(frozen=True, slots=True)
class SourceReviewInput:
    record: bytes
    responses: dict[str, bytes]
    identities: IdentityMapping
    verdict: str
    observation: ReviewObservation | None = None


@dataclass(frozen=True, slots=True)
class _View:
    authority: ReviewAuthority
    policy: PolicySnapshot
    snapshot: Snapshot
    binding: Binding
    state: StoryState
    life: LifecycleState
    attempt: AttemptRecord | None
    evidence: EvidenceState
    raw: bytes
    capsules: dict[str, tuple[bytes, ReviewCapsule]]
    publication: PublicationOutcome
    checked: PolicyPreflight

    @property
    def story(self) -> int:
        return self.authority.story

    @property
    def repo(self):
        return self.authority.workspace.repo


def _load(
    authority: ReviewAuthority,
    *,
    allow_closed: bool = False,
    allow_epic: bool = False,
    checked: PolicyPreflight | None = None,
) -> _View:
    workspace = authority.workspace
    bind = authority.require()
    if bind.purpose not in {
        BindingPurpose.IMPLEMENTATION,
        BindingPurpose.DELIVERABLE,
    } and not (allow_epic and bind.purpose == BindingPurpose.PLANNING):
        raise SourceReviewRefusal(
            "Source review requires a current implementation binding or a current Spike deliverable binding."
        )
    stage = checked or preflight_policy(workspace.installation, ports=authority.ports)
    revision = stage.views.planning.observed_commit
    if (
        stage.outcome != LocalOutcome.COMPLETED
        or revision is None
        or stage.policy is None
    ):
        raise ReviewUnavailable("Committed review policy or planning is unavailable.")
    publication = PublicationOutcome.NOT_APPLICABLE
    if workspace.installation.store.planning_remote is not None:
        shared = stage.views.shared
        if (
            shared is None
            or shared.status != ContinuityStatus.VERIFIED
            or shared.valid_tip != revision
        ):
            raise ReviewUnavailable("Shared planning evidence is unavailable.")
        publication = PublicationOutcome.VERIFIED
    snapshot = backend(workspace.repo, workspace.installation.store).read_tree(revision)
    path = story_event_path(authority.story)
    raw = workspace.repo.read_blobs(snapshot.tree, (path,))[path]
    if not raw:
        raise ReviewUnavailable("Story event history is unavailable.")
    state = fold(raw.splitlines(keepends=True), core_reducers())
    life = state.domains.get("lifecycle")
    attempt = current_attempt(state)
    if allow_epic and isinstance(life, LifecycleState) and life.kind == "epic":
        if (
            state.story_id != authority.story
            or bind.purpose != BindingPurpose.PLANNING
            or bind.attempt is not None
            or attempt is not None
        ):
            raise SourceReviewRefusal(
                "Epic sign-off requires its current planning binding."
            )
        return _View(
            authority,
            stage.policy,
            snapshot,
            bind,
            state,
            life,
            None,
            state.domains.get("evidence", EvidenceState(authority.story)),
            raw,
            {},
            publication,
            stage,
        )
    if (
        not isinstance(life, LifecycleState)
        or bind.purpose
        != (
            BindingPurpose.DELIVERABLE
            if life.kind == "spike"
            else BindingPurpose.IMPLEMENTATION
        )
        or attempt is None
        or (attempt.closed and not allow_closed)
    ):
        raise ReviewUnavailable("There is no open attempt eligible for review.")
    if state.story_id != authority.story or (
        bind.attempt,
        bind.generation,
        bind.identity,
        bind.source,
    ) != (attempt.started.attempt, attempt.generation, attempt.binding, attempt.source):
        raise ReviewCustodyMismatch("Review attempt and current binding disagree.")
    evidence = state.domains.get("evidence", EvidenceState(authority.story))
    paths = {
        capsule_path(authority.story, identifier): fact
        for identifier, fact in evidence.reviews.items()
        if fact.capsule_digest is not None
    }
    blobs = workspace.repo.read_blobs(snapshot.tree, tuple(paths))
    capsules = {}
    for name, fact in paths.items():
        blob = blobs[name]
        if blob is None and bind.purpose == BindingPurpose.DELIVERABLE:
            raise MissingReviewCapsule(terminal=life.workflow_state.terminal)
        capsule = read_capsule(blob, fact, story=authority.story)
        assert blob is not None
        capsules[fact.review_id] = (blob, capsule)
    return _View(
        authority,
        stage.policy,
        snapshot,
        bind,
        state,
        life,
        attempt,
        evidence,
        raw,
        capsules,
        publication,
        stage,
    )


def _local_entry(view: _View, admission: LocalCandidateAdmissionEvidence):
    predecessor = prior_review_entry(view)
    if (
        predecessor is None
        or predecessor.payload.slot != "onEnter"
        or predecessor.payload.local_candidate_admission != admission
    ):
        raise ReviewUnavailable(
            "The exact local candidate is absent or changed since Review entry."
        )
    return predecessor


def _local_basis(view: _View) -> LocalCandidateBasis:
    from aitm_core.managed.integration_resource import WORKFLOW_BUILTINS

    profile = load_profile(view.policy)
    registry = load_extensions(
        view.policy,
        view.authority.ports.extension_declarations,
        builtins=WORKFLOW_BUILTINS,
    )
    guard = HOSTED_DELIVERY.candidate_guard
    if (
        registry.resolve(guard).status is not RegistryStatus.ENABLED
        or not any(
            edge.kind == "normal" and edge.target == HOSTED_DELIVERY.review
            for edge in profile.ordinary_edges
        )
        or not any(
            state.id == HOSTED_DELIVERY.review and guard in state.on_enter
            for state in profile.states
        )
    ):
        raise ReviewUnavailable(
            "The committed workflow has no configured local Review admission."
        )
    try:
        basis = qualify_local_candidate(
            view.authority.workspace.installation,
            binding=view.binding,
            checked=view.checked,
            snapshot=view.snapshot,
            raw=view.raw,
        )
    except LocalCandidateHold as error:
        raise ReviewUnavailable(str(error)) from error
    if (
        _in_review(view)
        and _local_entry(view, basis.admission).payload.source_commits
        != basis.source_commits
    ):
        raise ReviewUnavailable(
            "The exact local source proof changed since Review entry."
        )
    return basis


def _review_guard_call(view: _View) -> GuardCall:
    profile = load_profile(view.policy)
    edge = next(
        (
            edge
            for edge in profile.ordinary_edges
            if edge.target == HOSTED_DELIVERY.review
        ),
        None,
    )
    if edge is None:
        raise ReviewUnavailable("The committed workflow has no Review entry.")
    return GuardCall(
        HOSTED_DELIVERY.candidate_guard,
        1,
        "onEnter",
        view.snapshot,
        view.life,
        edge,
        {story_event_path(view.story): view.raw},
        view.policy.source.digest,
    )


def _basis(
    view: _View,
) -> tuple[VerificationBasis | LocalCandidateBasis, CodeReviewSource]:
    if local_code(view.authority.workspace.installation, view.policy, view.life.kind):
        local = _local_basis(view)
        return local, local.source
    provider = view.authority.ports.candidate_verification
    if provider is None:
        raise ReviewUnavailable("The exact review candidate evaluator is unavailable.")
    call = _review_guard_call(view)
    basis = provider.basis(call)
    hosted = basis.hosted if basis is not None else None
    target = view.life.delivery_target
    if basis is None or hosted is None or target is None:
        raise ReviewUnavailable(
            "Literal target and exact review candidate are unavailable."
        )
    candidate = basis.candidate
    if (
        (basis.story, basis.attempt, basis.generation, basis.policy)
        != (
            view.story,
            view.attempt.started.attempt,
            view.attempt.generation,
            view.policy.source.digest,
        )
        or (hosted.repository, hosted.target) != (target.repository, target.ref)
        or hosted.source != candidate.source
        or candidate.capture_manifest is None
    ):
        raise SourceReviewRefusal(
            "Review candidate does not match the committed target or live attempt."
        )
    return basis, CodeReviewSource(
        kind="code",
        repository=hosted.repository,
        scope=hosted.target,
        base=hosted.base,
        head=candidate.source.commit,
        tree=candidate.source.tree,
        input_manifest=candidate.capture_manifest,
    )


def _executions(view: _View, generation: int, source: CodeReviewSource):
    for history in reversed(tuple(view.attempt.executions.values())):
        execution = history[-1]
        if (
            execution.generation == generation
            and execution.phase == "finished"
            and execution.outcome == "passed"
            and execution.action_key == "core.verify.local-pre-push"
            and execution.authority_store == view.binding.anchor.store_uuid
            and execution.authority_ref == view.repo.ref
            and execution.proof
            and execution.candidate is not None
            and (
                execution.candidate.source.commit,
                execution.candidate.source.tree,
                execution.candidate.capture_manifest,
            )
            == (source.head, source.tree, source.input_manifest)
        ):
            yield execution


def _capture(view: _View, source: CodeReviewSource) -> tuple[ExecutionRecorded, bytes]:
    latest = latest_managed_pre_push(view.attempt)
    execution = next(_executions(view, view.attempt.generation, source), None)
    if execution is not None and execution == latest:
        raw = read_retained_capture(
            view.repo, execution, story=view.story, policy=view.policy.source.digest
        )
        if raw is not None and manifest_applicable(
            view.authority.workspace.installation,
            view.binding,
            view.policy,
            CaptureManifest.model_validate_json(raw),
        ):
            return execution, raw
    raise ReviewUnavailable("Exact current managed capture is missing or stale.")


def _findings(view: _View, before: str | None = None):
    records = []
    for identity, (_, capsule) in view.capsules.items():
        if identity == before:
            break
        records.append(SourceReviewRecord.model_validate_json(capsule.record))
    return outstanding(records)


def _validate(
    view: _View,
    source: CodeReviewSource,
    raw: bytes,
    responses: dict[str, bytes],
    identities: IdentityMapping,
    reviewed_capture: bytes,
    *,
    observation: ReviewObservation | None = None,
    recovery: ReviewRecovery | None = None,
):
    record = SourceReviewRecord.model_validate_json(raw)
    holders = implementation_participants(
        view.state,
        view.attempt,
        record.generation,
        authority_store=view.binding.anchor.store_uuid,
    )
    if holders is None:
        raise ReviewUnavailable("Complete implementing session history is unavailable.")
    history = ReviewBindingHistory(
        view.story,
        view.attempt.started.attempt,
        view.attempt.generation,
        source,
        holders,
        identities,
        reviewed_capture,
        retained_record_digests={
            key: sha256(item.record).hexdigest()
            for key, (_, item) in view.capsules.items()
        },
        recovery=recovery,
        observation=observation,
    )
    return validate_source_review(
        raw, responses, history, view.policy.config.review.source
    )


def _apply(
    view: _View,
    rows,
    *,
    write: BlobWrite | None = None,
    still_current=None,
    extra_reads: tuple[ReadExpectation, ...] = (),
) -> OperationResult:
    authority = view.authority
    stamp = datetime.now(UTC).isoformat()
    context = EventContext(
        uuid4().hex, authority.owner, stamp, view.policy.source.digest
    )
    path = story_event_path(view.story)
    blobs = {
        path: view.raw,
        **{
            capsule_path(view.story, identity): blob
            for identity, (blob, _) in view.capsules.items()
        },
    }
    if write is not None:
        if (
            view.repo.read_blobs(view.snapshot.tree, (write.path,))[write.path]
            is not None
        ):
            raise SourceReviewRefusal(
                "A review capsule already exists without matching evidence."
            )
        blobs[write.path] = None
    by_path = {
        name: ReadExpectation(
            path=name, digest=None if blob is None else sha256(blob).hexdigest()
        )
        for name, blob in blobs.items()
    }
    for read in extra_reads:
        if by_path.setdefault(read.path, read) != read:
            raise SourceReviewRefusal("Review read expectations disagree.")
    reads = tuple(by_path[name] for name in sorted(by_path))
    append = _append(context, view.state, view.raw, rows(context))
    kind = "review.source-intake" if write is not None else "review.reconcile"
    category = (
        OperationCategory.REVIEW_INTAKE
        if write is not None
        else OperationCategory.NORMAL
    )
    operation = Operation(
        operation_id=context.operation,
        owner=authority.owner,
        policy_digest=context.policy_digest,
        category=category,
        intent=FinalizationIntent(
            kind=kind, version=1, related_preconditions=reads, payload=append.records[0]
        ),
        change=RelatedWriteSet(
            read_set=reads, writes=() if write is None else (write,), events=(append,)
        ),
    )

    def authorize(owner, change):
        allowed = (
            (owner, change) == (operation.owner, operation.change)
            and authority.require() == view.binding
            and (still_current is None or still_current())
        )
        return WriteAuthorization(allowed=allowed, origin=AuthorityOrigin.REGISTERED)

    return mutate(
        authority.workspace.installation,
        operation,
        view.snapshot,
        ports=replace(authority.ports, write_authorization=authorize),
        categories={(kind, 1): category},
    )


def record_source_review(
    authority: ReviewAuthority, evidence: SourceReviewInput
) -> OperationResult:
    """Validate C73 against both #608 producers and retain the verdict without stopping time."""
    with authority.workspace.lock():
        binding = (
            authority.require() if isinstance(authority, ReviewAuthority) else None
        )
        if binding is not None and binding.purpose == BindingPurpose.EVIDENCE:
            from aitm_core.reviews.recovery import record_recovery_review

            return record_recovery_review(authority, binding, evidence)
        return _record_source_review(authority, evidence)


def _record_source_review(
    authority: ReviewAuthority, evidence: SourceReviewInput
) -> OperationResult:
    view = _load(authority)
    if view.binding.purpose == BindingPurpose.DELIVERABLE:
        return spike_review.record_deliverable_review(view, evidence)
    basis, source = _basis(view)
    local = basis if isinstance(basis, LocalCandidateBasis) else None
    execution, raw_capture = (
        (local.effect.execution, local.effect.raw_manifest)
        if local is not None
        else _capture(view, source)
    )
    valid = _validate(
        view,
        source,
        evidence.record,
        evidence.responses,
        evidence.identities,
        raw_capture,
        observation=evidence.observation,
    )
    record = valid.record
    if record.verdict != evidence.verdict:
        raise SourceReviewRefusal("Review route and retained verdict disagree.")
    prior = view.capsules.get(record.record_id)
    if prior is not None:
        if (prior[1].record, prior[1].files, prior[1].identities) != (
            valid.record_bytes,
            dict(valid.retained_files),
            evidence.identities,
        ):
            raise SourceReviewRefusal(
                "Retained review identity has different evidence."
            )
        return OperationResult(
            CommandResult(
                operation_id=uuid4().hex,
                local=LocalOutcome.COMPLETED,
                publication=view.publication,
            ),
            view.snapshot,
        )
    if record.verdict == "pass":
        validate_outstanding(_findings(view), record.findings)
    assert execution.proof is not None and execution.candidate is not None
    capsule = ReviewCapsule(
        record=valid.record_bytes,
        files=dict(valid.retained_files),
        source_bytes=raw_capture,
        identities=evidence.identities,
        execution_id=execution.execution_id,
        execution_proof=execution.proof,
        policy_digest=view.policy.source.digest,
        observation=evidence.observation,
    )
    path = capsule_path(view.story, record.record_id)
    fact = ReviewRecorded(
        attempt=record.attempt,
        generation=record.generation,
        source=execution.candidate.source,
        review_id=record.record_id,
        verdict=record.verdict,
        reviewer_ref=record.reviewer.provenance,
        proof_refs=(path, execution.proof),
        capsule_digest=capsule.digest,
    )

    def current():
        try:
            return _local_basis(view) == local
        except ReviewUnavailable:
            return False

    return _apply(
        view,
        lambda _: [("core.review.recorded", fact, "verdict")],
        write=BlobWrite(path=path, content=capsule.content),
        still_current=current if local is not None else None,
        extra_reads=local.reads if local is not None else (),
    )


def _in_review(view: _View) -> bool:
    workflow = view.life.workflow_state
    return (
        workflow.workflow_id == load_profile(view.policy).id
        and workflow.revision == view.policy.workflow.digest
        and workflow.state_id == HOSTED_DELIVERY.review
        and view.attempt.started.plan_generation is not None
    )


def _independent(view, record, holder, mapping):
    participant = record.reviewer.participant
    if compare_participants(participant, holder, mapping) != IdentityRelation.DISTINCT:
        return False
    if view.policy.config.review.source.independence == "distinct-session":
        return True
    reviewer = resolve_participant(participant, mapping)
    implementer = resolve_participant(holder, mapping)
    return (
        isinstance(reviewer, IdentityBinding)
        and isinstance(implementer, IdentityBinding)
        and reviewer.provider_family != implementer.provider_family
    )


def _qualify_local_retained(view: _View, identity: str, basis: LocalCandidateBasis):
    recorded = view.evidence.reviews[identity]
    _, capsule = view.capsules[identity]
    predecessor = _local_entry(view, basis.admission)
    if (
        predecessor.payload.source_commits != basis.source_commits
        or capsule.policy_digest != basis.admission.policy_digest
        or recorded.generation != basis.admission.generation
        or recorded.attempt != basis.admission.attempt
        or recorded.verdict != "pass"
        or recorded.source != basis.admission.candidate.source
        or (capsule.execution_id, capsule.execution_proof, capsule.source_bytes)
        != (
            basis.admission.execution_id,
            basis.admission.execution_proof,
            basis.effect.raw_manifest,
        )
    ):
        raise ReviewUnavailable(
            "The retained review no longer matches local admission."
        )
    original = SourceReviewRecord.model_validate_json(capsule.record)
    if original.source != basis.source:
        raise SourceReviewRefusal("The retained review has a different local source.")
    valid = _validate(
        view,
        basis.source,
        capsule.record,
        capsule.files,
        capsule.identities,
        capsule.source_bytes,
        observation=capsule.observation,
    )
    validate_outstanding(_findings(view, identity), valid.record.findings)
    return recorded, recorded.proof_refs, basis.admission


def _current_composed_source(
    view: _View,
    basis: VerificationBasis,
    retained: ComposedSourceReceipt | None,
) -> tuple[ComposedSourceReceipt | None, tuple[ReadExpectation, ...]]:
    if basis.source_proof != "composed":
        if retained is not None:
            raise ReviewUnavailable(
                "The composed Review entry cannot use an ordinary source proof."
            )
        return None, ()
    if retained is None:
        raise ReviewUnavailable(
            "An exact composed-source proof is required from Review entry."
        )
    port = view.authority.ports.composed_source_observation
    call = _review_guard_call(view)
    observed = port(call) if port is not None else None
    if observed is None:
        raise ReviewUnavailable("composed-source-provider-unavailable")
    decision = evaluate_source_exit(
        call,
        view.repo,
        view.binding,
        basis.candidate.source,
        composed=observed,
        store=backend(view.repo, view.authority.workspace.installation.store),
    )
    if decision.status != "pass":
        raise ReviewUnavailable(decision.reason or decision.code)
    if decision.composed_source != retained:
        raise ReviewUnavailable("The composed-source proof changed since Review entry.")
    return retained, decision.reads


def _qualify_retained(
    view: _View,
    identity: str,
    basis: VerificationBasis | LocalCandidateBasis,
    source: CodeReviewSource,
) -> tuple[
    ReviewRecorded,
    tuple[str, ...],
    CandidateAdmissionEvidence | LocalCandidateAdmissionEvidence | None,
    tuple[ReadExpectation, ...],
]:
    if isinstance(basis, LocalCandidateBasis):
        recorded, proofs, admission = _qualify_local_retained(view, identity, basis)
        return recorded, proofs, admission, basis.reads
    _, capsule = view.capsules[identity]
    recorded = view.evidence.reviews[identity]
    record = SourceReviewRecord.model_validate_json(capsule.record)
    if (
        not isinstance(record.source, CodeReviewSource)
        or capsule.policy_digest != view.policy.source.digest
    ):
        raise SourceReviewRefusal(
            "The retained review has a different source or policy."
        )
    current_execution, raw_capture = _capture(view, source)
    generation = view.attempt.generation
    predecessor = prior_review_entry(view)
    admission = (
        predecessor.payload.candidate_admission if predecessor is not None else None
    )
    if predecessor is not None and (
        not candidate_admission_matches(
            predecessor.payload,
            source,
            attempt=view.attempt.started.attempt,
            generation=generation,
            candidate=basis.candidate,
        )
        or (
            admission is not None
            and (
                basis.hosted is None
                or (admission.pull_request, admission.hosted_tested)
                != (basis.hosted.pull_request, basis.hosted.tested)
                or (admission.execution_id, admission.execution_proof)
                != (current_execution.execution_id, current_execution.proof)
            )
        )
    ):
        raise ReviewUnavailable(
            "The exact candidate has changed since Review admission."
        )
    recovery = None
    if recorded.generation != generation:
        original = CaptureManifest.model_validate_json(capsule.source_bytes)
        current = CaptureManifest.model_validate_json(raw_capture)
        if (
            (original.binding, recorded.generation)
            not in {
                (binding, gen)
                for gen, binding in view.attempt.activity_generations[:-1]
            }
            or original.model_copy(
                update={"binding": current.binding, "generation": current.generation}
            )
            != current
            or record.source
            != source.model_copy(
                update={"input_manifest": record.source.input_manifest}
            )
        ):
            raise SourceReviewRefusal(
                "The earlier review has no exact unchanged-source recovery path."
            )
        recovery = ReviewRecovery(recorded.generation, generation, record.source)
        holders = implementation_participants(
            view.state,
            view.attempt,
            generation,
            authority_store=view.binding.anchor.store_uuid,
        )
        if holders is None or any(
            not _independent(view, record, holder, capsule.identities)
            for holder in holders
        ):
            raise SourceReviewRefusal(
                "Review independence does not cover the replacement implementation holders."
            )
    elif raw_capture != capsule.source_bytes or source != record.source:
        raise SourceReviewRefusal("Qualified capture or review source changed.")

    retained_execution = next(
        (
            item
            for item in _executions(view, recorded.generation, record.source)
            if (item.execution_id, item.proof)
            == (capsule.execution_id, capsule.execution_proof)
        ),
        None,
    )
    if retained_execution is None:
        raise ReviewUnavailable(
            "The retained verification execution no longer qualifies."
        )
    valid = _validate(
        view,
        record.source,
        capsule.record,
        capsule.files,
        capsule.identities,
        capsule.source_bytes,
        observation=capsule.observation,
        recovery=recovery,
    )
    validate_outstanding(_findings(view, identity), valid.record.findings)
    if expansion_child(view.state, recorded.attempt) is not None:
        raise SourceReviewRefusal("Review expansion is unresolved.")
    provider = view.authority.ports.candidate_verification
    assert provider is not None
    composed, reads = _current_composed_source(
        view,
        basis,
        predecessor.payload.composed_source if predecessor is not None else None,
    )
    if composed is not None and admission is None:
        raise ReviewUnavailable(
            "Exact local and hosted Test admission is required for composed source."
        )
    guard = candidate_guard(basis, provider.local, provider.hosted, composed=composed)
    if guard.status != "pass":
        raise ReviewUnavailable(guard.reason or guard.code)
    assert current_execution.proof is not None
    proofs = tuple(dict.fromkeys((*recorded.proof_refs, current_execution.proof)))
    return recorded, proofs, admission, reads


def _clock_rows(view: _View, fact: ReviewActivated, target: str):
    stopped = target == "review-stopped"
    label = "activated" if stopped else "invalidated"
    event = f"core.review.{label}"

    def rows(context):
        return [
            (event, fact, label),
            (
                "core.attempt.clock.changed",
                ClockChanged(
                    attempt=fact.attempt,
                    generation=view.attempt.generation,
                    cause_event_id=f"{context.operation}:{label}:{view.story}",
                    **{"from": "active" if stopped else "review-stopped", "to": target},
                    observed_at=datetime.fromisoformat(context.stamp),
                    used_millis=view.attempt.used_millis,
                ),
                "clock",
            ),
        ]

    return rows


def _unchanged(view: _View, message: str) -> OperationResult:
    return OperationResult(
        CommandResult(
            operation_id=uuid4().hex,
            local=LocalOutcome.COMPLETED,
            publication=view.publication,
            evidence=(message,),
        ),
        view.snapshot,
    )


def _same_attempt(view: _View, fact: ReviewRecorded | ReviewActivated) -> bool:
    return fact.attempt == view.attempt.started.attempt


def _activation_source_matches(
    active: ReviewActivated, original: CodeReviewSource, current: CodeReviewSource
) -> bool:
    if active.activation_capture != current.input_manifest:
        return False
    if active.reviewed_generation is None:
        return original == current
    return (
        original.model_copy(update={"input_manifest": active.activation_capture})
        == current
    )


def _reconcile(view: _View, preferred: str | None) -> OperationResult:
    if view.binding.purpose == BindingPurpose.DELIVERABLE:
        return spike_review.reconcile_deliverable(view, preferred)
    candidates = tuple(view.capsules)
    last_exit = last_review_exit(view.raw, HOSTED_DELIVERY.review)
    activation_events = view.evidence.facts.get("core.review.activated", ())
    latest_verdicts = {
        row.payload.review_id: row.envelope.sequence
        for row in view.evidence.facts.get("core.review.recorded", ())
    }
    invalidated = {
        row.payload.review_id
        for row in view.evidence.facts.get("core.review.invalidated", ())
    }
    current = [
        fact
        for fact in view.evidence.effective_reviews.values()
        if _same_attempt(view, fact) and fact.generation == view.attempt.generation
    ]
    state = view.attempt.clock_mode
    if len(current) != int(state == "review-stopped"):
        raise SourceReviewRefusal(
            "Effective review and current attempt clock disagree."
        )
    if current:
        active = current[0]
        active_index = (
            candidates.index(active.review_id) if active.review_id in candidates else -1
        )
        following = candidates[active_index + 1 :]
        later_changes = any(
            _same_attempt(view, view.evidence.reviews[key])
            and view.evidence.reviews[key].verdict == "changes"
            for key in following
        )
        stale = (
            not _in_review(view)
            or active.policy_digest != view.policy.source.digest
            or later_changes
            or any(
                row.payload == active and row.envelope.sequence < last_exit
                for row in activation_events
            )
        )
        local_admission = active.local_candidate_admission
        if not stale and local_admission is not None:
            predecessor = _local_entry(view, local_admission)
            retained = read_local_effectiveness(
                view.authority.workspace.installation,
                snapshot=view.snapshot,
                state=view.state,
                admitted=local_admission,
                before_sequence=predecessor.envelope.sequence,
            )
            if retained is None:
                raise ReviewUnavailable(
                    "The effective local review proof is unavailable."
                )
            return _unchanged(view, "Source review is already effective.")
        if not stale:
            branch = view.binding.branch
            if branch is None:
                raise ReviewUnavailable("Implementation branch is unavailable.")
            observed = view.repo._run("show-ref", "--verify", "--hash", branch)
            if observed.returncode != 0:
                raise ReviewUnavailable("Implementation branch is unavailable.")
            stale = observed.stdout.strip().decode() != active.source.commit
        if not stale:
            basis, source = _basis(view)
            original = view.capsules.get(active.review_id)
            if original is None:
                raise ReviewUnavailable("The effective review has no retained capsule.")
            old = SourceReviewRecord.model_validate_json(original[1].record).source
            stale = not isinstance(
                old, CodeReviewSource
            ) or not _activation_source_matches(active, old, source)
            if not stale:
                _qualify_retained(view, active.review_id, basis, source)
        if not stale:
            return _unchanged(view, "Source review is already effective.")
        invalidation = ReviewInvalidated(**active.model_dump(), resumes_execution=True)
        return _apply(view, _clock_rows(view, invalidation, "active"))
    if not _in_review(view) or state != "active":
        return _unchanged(view, "Verdict retained, pending eligible Review activation.")

    basis, source = _basis(view)
    for identity in reversed(candidates):
        fact = view.evidence.reviews[identity]
        if (
            not _same_attempt(view, fact)
            or latest_verdicts[identity] < last_exit
            or identity in invalidated
        ):
            continue
        if fact.verdict == "changes":
            return _unchanged(
                view, "Changes requested. A new independent pass is required."
            )
        if preferred is not None and preferred != identity:
            continue
        recorded, proofs, admission, reads = _qualify_retained(
            view, identity, basis, source
        )
        generation = view.attempt.generation
        active = ReviewActivated(
            review_id=identity,
            attempt=recorded.attempt,
            generation=generation,
            activation_capture=source.input_manifest,
            candidate_admission=admission
            if isinstance(admission, CandidateAdmissionEvidence)
            else None,
            local_candidate_admission=admission
            if isinstance(admission, LocalCandidateAdmissionEvidence)
            else None,
            reviewed_generation=recorded.generation
            if recorded.generation != generation
            else None,
            source=recorded.source,
            policy_digest=view.policy.source.digest,
            proof_refs=proofs,
            reason="Qualified source review became effective in Review.",
        )

        def applicable():
            try:
                latest_basis, latest_source = _basis(view)
                return (latest_basis, latest_source) == (
                    basis,
                    source,
                ) and _qualify_retained(
                    view, identity, latest_basis, latest_source
                ) == (recorded, proofs, admission, reads)
            except (ReviewUnavailable, SourceReviewRefusal):
                return False

        return _apply(
            view,
            _clock_rows(view, active, "review-stopped"),
            still_current=applicable,
            extra_reads=reads,
        )
    return _unchanged(view, "No eligible retained independent pass.")


def reconcile_review(
    authority: ReviewAuthority, source: str | None = None
) -> OperationResult:
    """Activate or invalidate once, re-reading pinned inputs on each actual CAS retry."""
    with authority.workspace.lock():
        binding = (
            authority.require() if isinstance(authority, ReviewAuthority) else None
        )
        if binding is not None and binding.purpose == BindingPurpose.EVIDENCE:
            from aitm_core.reviews.recovery import observe_recovery_intake

            return observe_recovery_intake(authority, binding, source)
        for _ in range(3):
            result = _reconcile(_load(authority), source)
            if (
                result.command.local != LocalOutcome.CONFLICT
                or result.command.recovery is not None
            ):
                return result
        return result


def resolve_effective_deliverable_review_in_view(view, review_id):
    return spike_review.resolve_effective_deliverable_review_in_view(view, review_id)


def resolve_effective_deliverable_review(authority, review_id):
    return spike_review.resolve_effective_deliverable_review(authority, review_id)
