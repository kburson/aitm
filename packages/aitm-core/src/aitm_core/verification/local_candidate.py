"""Qualify ordinary local candidate authority and its immutable C35 proof."""

from dataclasses import dataclass
from hashlib import sha256
from re import fullmatch
from tomllib import loads

from aitm_core.config import (
    PolicySnapshot,
    _committed_file,
    require_config,
)
from aitm_core.events import StoryState, core_reducers, fold
from aitm_core.machine.guards import GuardCall, GuardDecision, GuardStatus
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.profile import WorkflowProfile
from aitm_core.machine.source_guards import capture_source_commits
from aitm_core.models.attempts import (
    AttemptRecord,
    AttemptState,
    BindingPurpose,
    ExecutionRecorded,
    SourceSnapshot,
)
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import LocalOutcome
from aitm_core.models.config import CommittedConfig
from aitm_core.models.events import EventEnvelope, validate_envelope
from aitm_core.models.evidence import (
    LocalCandidateAdmissionEvidence,
    SourceCommitEvidence,
)
from aitm_core.models.lifecycle import LifecycleState
from aitm_core.models.operations import (
    AuthorityOrigin,
    EventAppend,
    FinalizationIntent,
    Operation,
    OperationCategory,
    OperationOwner,
    ReadExpectation,
    RelatedWriteSet,
    story_event_path,
)
from aitm_core.models.source_review import CodeReviewSource
from aitm_core.models.verification import MANAGED_EXECUTOR, CaptureManifest
from aitm_core.reducers.evidence import EvidenceState, _holders
from aitm_core.relationships import StoryGraph
from aitm_core.rules.trips import admission_commit, current_attempt, expansion_child
from aitm_core.services import PolicyPreflight
from aitm_core.setup.journal import state_directory
from aitm_core.store.backend import Snapshot
from aitm_core.store.continuity import ContinuityStatus
from aitm_core.store.fetch import (
    Freshness,
    RefreshPolicy,
    _ContinuityStore,
    _direct_ref,
)
from aitm_core.store.gate import _state_record_bytes
from aitm_core.store.git_backend import _Record, _record_path
from aitm_core.store.installation import Installation
from aitm_core.store.objects import GitCommandError
from aitm_core.store.workspace import read_workspace
from aitm_core.verification.capture import _source, manifest_applicable
from aitm_core.verification.guards import latest_managed_pre_push
from aitm_core.verification.receipts import VerificationReceipt, qualified_capture_bytes

LOCAL_EFFECTIVE = "core.verification.local-effective"
_ACTION = "core.verify.local-pre-push"


class LocalCandidateHold(ValueError):
    def __init__(self, status: GuardStatus, code: str, reason: str):
        super().__init__(reason)
        self.guard_decision = GuardDecision(status, code, reason)


@dataclass(frozen=True, slots=True)
class LocalVerificationEffect:
    admission: LocalCandidateAdmissionEvidence
    execution: ExecutionRecorded
    raw_manifest: bytes
    marker: EventEnvelope
    record_read: ReadExpectation


@dataclass(frozen=True, slots=True)
class LocalCandidateBasis:
    effect: LocalVerificationEffect
    source_commits: SourceCommitEvidence
    journal_read: ReadExpectation

    @property
    def admission(self) -> LocalCandidateAdmissionEvidence:
        return self.effect.admission

    @property
    def reads(self) -> tuple[ReadExpectation, ...]:
        return self.journal_read, self.effect.record_read

    @property
    def source(self) -> CodeReviewSource:
        admitted = self.admission
        candidate = admitted.candidate
        assert candidate.capture_manifest is not None
        return CodeReviewSource(
            kind="code",
            repository=admitted.repository,
            scope=admitted.target,
            base=admitted.target_base.commit,
            head=candidate.source.commit,
            tree=candidate.source.tree,
            input_manifest=candidate.capture_manifest,
        )

    def guard(self, phase: str) -> GuardDecision:
        return GuardDecision(
            "pass",
            "exact-local-candidate-verification-current",
            reads=self.reads,
            source_commits=self.source_commits,
            local_candidate_admission=self.admission if phase == "onEnter" else None,
        )


def local_code(
    installation: Installation, policy: PolicySnapshot | None, kind: str
) -> bool:
    return (
        kind in {"story", "defect"}
        and installation.code_remote is None
        and installation.code_remote_ref is None
        and policy is not None
        and policy.config.providers.githost == "none"
    )


def local_candidate_slot(
    installation: Installation,
    policy: PolicySnapshot,
    profile: WorkflowProfile,
    call: GuardCall,
) -> bool:
    if (
        installation.code_remote is not None
        or call.identifier != HOSTED_DELIVERY.candidate_guard
        or call.version != 1
        or call.phase not in {"onExit", "onEnter"}
        or call.edge.kind != "normal"
        or call.edge.target != HOSTED_DELIVERY.review
        or call.edge.source != call.story.workflow_state.state_id
        or call.edge not in profile.ordinary_edges
        or not local_code(installation, policy, call.story.kind)
    ):
        return False
    return any(
        call.identifier in (state.on_exit if call.phase == "onExit" else state.on_enter)
        for state in profile.states
        if state.id
        == (call.edge.source if call.phase == "onExit" else call.edge.target)
    )


def _planning_current(
    installation: Installation, checked: PolicyPreflight, snapshot: Snapshot
) -> bool:
    repo, store = installation.repository, installation.store
    views = checked.views
    shared = views.shared
    pinned = (
        checked.outcome == LocalOutcome.COMPLETED
        and checked.policy is not None
        and not checked.policy.writes_fenced
        and views.code_freshness in (Freshness.FRESH, Freshness.LOCAL_ONLY)
        and (views.local.ref, views.local.remote, views.local.observed_commit)
        == (store.code_default_ref, None, checked.policy.revision)
        and (views.planning.ref, views.planning.remote, views.planning.observed_commit)
        == (store.planning_ref, None, snapshot.revision)
        and repo.ref == store.planning_ref
        and _direct_ref(repo, repo.ref) == snapshot.revision
        and repo.read_tree(snapshot.revision) == snapshot
    )
    if not pinned or store.planning_remote is None:
        return pinned
    if (
        shared is None
        or shared.status != ContinuityStatus.VERIFIED
        or shared.valid_tip != snapshot.revision
        or shared.local_diverged
        or shared.observation is None
        or (
            shared.observation.remote,
            shared.observation.ref,
            shared.observation.observed_commit,
        )
        != (store.planning_remote, store.planning_ref, snapshot.revision)
    ):
        return False
    journal = _ContinuityStore(RefreshPolicy(installation)).read()
    return (
        journal.pending is None
        and journal.accepted is not None
        and journal.accepted.frontier == shared
        and journal.accepted.writer_after == snapshot.revision
    )


def _active_holder(
    state: StoryState,
    attempt: AttemptRecord,
    admitted: LocalCandidateAdmissionEvidence,
    session: str | None = None,
):
    rows = [
        row
        for row in _holders(state, admitted.attempt, BindingPurpose.IMPLEMENTATION)
        if row.payload.generation == admitted.generation
    ]
    if (
        len(rows) != 1
        or (admitted.generation, admitted.binding) not in attempt.activity_generations
        or attempt.source != admitted.target_base
    ):
        return None
    holder = rows[0].payload
    detail = holder.implementation
    if detail is None or (
        holder.binding,
        holder.branch,
        detail.authority_store,
        detail.source,
    ) != (
        admitted.binding,
        admitted.branch,
        admitted.authority_store,
        admitted.target_base,
    ):
        return None
    return holder if session is None or holder.session == session else None


def _read_managed(
    installation: Installation,
    state: StoryState,
    attempt: AttemptRecord,
    admitted: LocalCandidateAdmissionEvidence,
    execution: ExecutionRecorded | None,
) -> bytes | None:
    if (
        execution is None
        or (
            execution.action_key,
            execution.executor,
            execution.phase,
            execution.outcome,
        )
        != (_ACTION, MANAGED_EXECUTOR, "finished", "passed")
        or (
            execution.execution_id,
            execution.attempt,
            execution.generation,
            execution.candidate,
            execution.authority_store,
            execution.authority_ref,
            execution.admission_commit,
            execution.proof,
        )
        != (
            admitted.execution_id,
            admitted.attempt,
            admitted.generation,
            admitted.candidate,
            admitted.authority_store,
            admitted.authority_ref,
            admitted.admission_commit,
            admitted.execution_proof,
        )
        or not fullmatch(r"[0-9a-f]{64}", execution.execution_id)
    ):
        return None
    root = state_directory(installation.repository) / "verification" / "runs"
    files = {
        name: read_workspace(root, f"{execution.execution_id}/{name}")
        for name in ("receipt.json", "manifest.json", "stdout.log", "stderr.log")
    }
    receipt_raw, content, stdout, stderr = files.values()
    if receipt_raw is None or content is None or stdout is None or stderr is None:
        return None
    receipt = VerificationReceipt.model_validate_json(receipt_raw)
    request = receipt.request
    if (
        receipt_raw
        != _state_record_bytes(receipt.model_dump(mode="json", by_alias=True))
        or request.binding != admitted.binding
        or request.deliverable_subject is not None
        or _active_holder(state, attempt, admitted, request.session) is None
        or (sha256(stdout).hexdigest(), sha256(stderr).hexdigest())
        != (receipt.stdout_sha256, receipt.stderr_sha256)
        or qualified_capture_bytes(
            receipt,
            content,
            execution,
            story=state.story_id,
            policy=admitted.policy_digest,
        )
        is None
    ):
        return None
    manifest = CaptureManifest.model_validate_json(content)
    if (
        manifest.branch != admitted.branch
        or manifest.deliverable is not None
        or manifest.policy != admitted.policy_snapshot
    ):
        return None
    return content


def _origin_read(repo, snapshot, marker, admitted) -> ReadExpectation | None:
    record_path = _record_path(marker.operation_id)
    journal_path = story_event_path(marker.story)
    raw_record = repo.read_blobs(snapshot.tree, (record_path,))[record_path]
    if raw_record is None:
        return None
    record = _Record.model_validate_json(raw_record)
    origin = repo.record_origin(snapshot, record_path)
    parent = repo.read_tree(record.base)
    raw_base = repo.read_blobs(parent.tree, (journal_path, record_path))
    before = raw_base[journal_path]
    after = repo.read_blobs(origin.tree, (journal_path,))[journal_path]
    if (
        before is None
        or raw_base[record_path] is not None
        or repo.parent(origin) != parent.revision
        or repo.is_ancestor(origin.revision, snapshot.revision) is not True
        or after
        != before.removesuffix(b"\n")
        + b"\n"
        + marker.raw_record.removesuffix(b"\n")
        + b"\n"
        or record.command.operation_id != marker.operation_id
        or record.command.local != LocalOutcome.COMPLETED
        or record.authorization is None
        or not record.authorization.allowed
        or record.authorization.origin != AuthorityOrigin.REGISTERED
        or marker.policy_digest != admitted.policy_digest
    ):
        return None
    read = ReadExpectation(path=journal_path, digest=sha256(before).hexdigest())
    expected = Operation(
        operation_id=marker.operation_id,
        owner=OperationOwner(
            actor=marker.actor, binding=admitted.binding, generation=admitted.generation
        ),
        policy_digest=admitted.policy_digest,
        category=OperationCategory.NORMAL,
        intent=FinalizationIntent(
            kind=LOCAL_EFFECTIVE,
            version=1,
            payload=admitted.model_dump_json().encode(),
            related_preconditions=(read,),
        ),
        change=RelatedWriteSet(
            read_set=(read,),
            events=(
                EventAppend(
                    story=marker.story, records=(marker.raw_record.removesuffix(b"\n"),)
                ),
            ),
        ),
    )
    if record.request_digest != expected.request_digest:
        return None
    return ReadExpectation(path=record_path, digest=sha256(raw_record).hexdigest())


def _original_policy(installation, admitted) -> bool:
    repo = installation.repository
    source = admitted.policy_snapshot
    if (
        repo.read_tree(source.commit).tree != source.tree
        or repo.read_tree(admitted.target_base.commit).tree != admitted.target_base.tree
        or repo.read_tree(admitted.candidate.source.commit).tree
        != admitted.candidate.source.tree
    ):
        return False
    config = require_config(repo, source.tree)
    parsed = CommittedConfig.model_validate(loads(config.content.decode("utf-8")))
    workflow = _committed_file(repo, source.tree, parsed.workflow.file)
    return (
        parsed.providers.githost == "none"
        and parsed.store.code_repository == admitted.repository
        and config.digest == admitted.policy_digest
        and workflow.digest == admitted.workflow_digest
    )


def read_local_effectiveness(
    installation: Installation,
    *,
    snapshot: Snapshot,
    state: StoryState,
    admitted: LocalCandidateAdmissionEvidence,
    before_sequence: int | None = None,
) -> LocalVerificationEffect | None:
    """Replay the last execution preceding admission without requiring a live target."""
    try:
        return _read_effectiveness(
            installation, snapshot, state, admitted, before_sequence
        )
    except (OSError, GitCommandError, ValueError):
        return None


def _read_effectiveness(installation, snapshot, state, admitted, before_sequence):
    durable = _durable_effectiveness(
        installation, snapshot, state, admitted, before_sequence
    )
    if durable is None:
        return None
    execution, marker, record_read, pinned, attempt = durable
    content = _read_managed(installation, pinned, attempt, admitted, execution)
    if content is None:
        return None
    return LocalVerificationEffect(admitted, execution, content, marker, record_read)


def read_durable_local_effectiveness(
    installation, *, snapshot, state, admitted, before_sequence
):
    """Authenticate the original planning effect without interpreting private absence."""
    durable = _durable_effectiveness(
        installation, snapshot, state, admitted, before_sequence
    )
    return durable[:3] if durable is not None else None


def _durable_effectiveness(installation, snapshot, state, admitted, before_sequence):
    repo, store = installation.repository, installation.store
    story = state.story_id
    if story is None:
        return None
    path = story_event_path(story)
    raw = repo.read_blobs(snapshot.tree, (path,))[path]
    if (
        not raw
        or repo.read_tree(snapshot.revision) != snapshot
        or (admitted.authority_store, admitted.authority_ref, admitted.repository)
        != (store.store_uuid, store.planning_ref, installation.code_repository)
        or repo.ref != admitted.authority_ref
    ):
        return None
    rows = tuple(validate_envelope(line) for line in raw.splitlines(keepends=True))
    prefix = b"".join(
        row.raw_record + (b"" if row.raw_record.endswith(b"\n") else b"\n")
        for row in rows
        if before_sequence is None or row.sequence < before_sequence
    )
    pinned = fold(prefix.splitlines(keepends=True), core_reducers())
    life = pinned.domains.get("lifecycle")
    if (
        pinned.story_id != story
        or not isinstance(life, LifecycleState)
        or life.kind not in {"story", "defect"}
        or life.delivery_target is None
        or (life.delivery_target.repository, life.delivery_target.ref)
        != (admitted.repository, admitted.target)
    ):
        return None
    attempts, evidence = pinned.domains.get("attempts"), pinned.domains.get("evidence")
    if not isinstance(attempts, AttemptState) or not isinstance(
        evidence, EvidenceState
    ):
        return None
    attempt = attempts.attempts.get(admitted.attempt)
    if attempt is None or attempt.generation != admitted.generation:
        return None
    execution = latest_managed_pre_push(attempt)
    matches = tuple(
        row
        for row in evidence.facts.get(LOCAL_EFFECTIVE, ())
        if row.payload.execution_id == admitted.execution_id
    )
    if (
        execution is None
        or len(matches) != 1
        or matches[0].payload.model_dump() != admitted.model_dump()
        or not _original_policy(installation, admitted)
    ):
        return None
    marker = matches[0].envelope
    execution_rows = tuple(
        row
        for row in rows
        if row.sequence < marker.sequence
        and row.type == "core.execution.recorded"
        and row.data.get("execution_id") == execution.execution_id
    )
    if (
        tuple(row.data.get("phase") for row in execution_rows)
        != ("prepared", "admitted", "started", "finished")
        or ExecutionRecorded.model_validate(execution_rows[-1].data) != execution
        or _active_holder(pinned, attempt, admitted, marker.actor.session) is None
        or any(row.actor.session != marker.actor.session for row in execution_rows)
        or admission_commit(
            repo, snapshot, StoryGraph({}, {}, {path: raw}), story, execution
        )
        != admitted.admission_commit
    ):
        return None
    # Authenticate the original post-image, including ordering at the original write.
    at_effect = fold(
        [
            row.raw_record.removesuffix(b"\n") + b"\n"
            for row in rows
            if row.sequence < marker.sequence
        ],
        core_reducers(),
    )
    current = current_attempt(at_effect)
    if (
        current is None
        or current.closed
        or current.clock_mode != "active"
        or current.started.attempt != admitted.attempt
        or current.generation != admitted.generation
        or latest_managed_pre_push(current) != execution
    ):
        return None
    record_read = _origin_read(repo, snapshot, marker, admitted)
    if record_read is None:
        return None
    return execution, marker, record_read, pinned, attempt


def observe_local_execution(
    installation: Installation,
    *,
    binding: Binding | None,
    checked: PolicyPreflight,
    snapshot: Snapshot,
    state: StoryState,
    execution: ExecutionRecorded | None,
) -> tuple[LocalCandidateAdmissionEvidence, SourceCommitEvidence, bytes]:
    """Prequalify local code, C76 source, holder, and the newest ordinary C35 run."""
    repo, store = installation.repository, installation.store
    life = state.domains.get("lifecycle")
    attempt = current_attempt(state)
    policy = checked.policy
    if not isinstance(life, LifecycleState) or not local_code(
        installation, policy, life.kind
    ):
        raise LocalCandidateHold(
            "unavailable",
            "candidate-source-unavailable",
            "Ordinary local code authority is unavailable.",
        )
    assert policy is not None
    target = life.delivery_target
    if (
        not _planning_current(installation, checked, snapshot)
        or binding is None
        or attempt is None
        or not binding.active
        or attempt.closed
        or attempt.clock_mode != "active"
        or (attempt.started.provisional and attempt.reconciliation is None)
        or binding.anchor != store
        or binding.purpose != BindingPurpose.IMPLEMENTATION
        or binding.scope != StoryRef(story=life.story_id)
        or (binding.attempt, binding.generation, binding.identity, binding.source)
        != (
            attempt.started.attempt,
            attempt.generation,
            attempt.binding,
            attempt.source,
        )
    ):
        raise LocalCandidateHold(
            "unavailable",
            "candidate-attempt-unavailable",
            "The planning authority or implementation holder changed.",
        )
    if expansion_child(state, attempt.started.attempt) is not None:
        raise LocalCandidateHold(
            "blocked",
            "candidate-expansion-unresolved",
            "The implementation expansion is unresolved.",
        )
    branch, baseline = binding.branch, binding.source
    if (
        target is None
        or target.repository != installation.code_repository
        or branch is None
        or baseline is None
        or target.ref == store.planning_ref
        or branch in (target.ref, store.planning_ref, store.code_default_ref)
        or _direct_ref(repo, target.ref) != baseline.commit
        or repo.read_tree(baseline.commit).tree != baseline.tree
    ):
        raise LocalCandidateHold(
            "blocked",
            "candidate-target-stale",
            "The direct local delivery target does not match the accepted baseline.",
        )
    source = _source(installation, binding, policy)
    tagged = capture_source_commits(
        repo, branch, story=life.story_id, baseline=baseline, candidate=source
    )
    if tagged.source_commits is None:
        raise LocalCandidateHold(
            tagged.status, tagged.code, tagged.reason or tagged.code
        )
    if (
        execution is None
        or execution.candidate is None
        or not execution.proof
        or execution.candidate.source != source
        or execution.admission_commit is None
        or execution != latest_managed_pre_push(attempt)
    ):
        raise LocalCandidateHold(
            "unavailable",
            "candidate-capture-unavailable",
            "The newest managed execution does not cover the current candidate.",
        )
    admitted = LocalCandidateAdmissionEvidence(
        attempt=attempt.started.attempt,
        generation=attempt.generation,
        binding=binding.identity,
        repository=target.repository,
        target=target.ref,
        target_base=baseline,
        branch=branch,
        authority_store=store.store_uuid,
        authority_ref=store.planning_ref,
        policy_digest=policy.source.digest,
        workflow_digest=policy.workflow.digest,
        policy_snapshot=SourceSnapshot(commit=policy.revision, tree=policy.tree),
        candidate=execution.candidate,
        execution_id=execution.execution_id,
        admission_commit=execution.admission_commit,
        execution_proof=execution.proof,
    )
    holder = _active_holder(state, attempt, admitted, binding.session)
    content = _read_managed(installation, state, attempt, admitted, execution)
    if (
        holder is None
        or holder.worktree != binding.worktree
        or content is None
        or not manifest_applicable(
            installation, binding, policy, CaptureManifest.model_validate_json(content)
        )
    ):
        raise LocalCandidateHold(
            "unavailable",
            "candidate-capture-unavailable",
            "Current managed proof, holder or inputs do not qualify.",
        )
    return admitted, tagged.source_commits, content


def qualify_local_candidate(
    installation: Installation,
    *,
    binding: Binding | None,
    checked: PolicyPreflight,
    snapshot: Snapshot,
    raw: bytes,
) -> LocalCandidateBasis:
    """Require live local applicability in addition to immutable authorized evidence."""
    try:
        state = fold(raw.splitlines(keepends=True), core_reducers())
        attempt = current_attempt(state)
        execution = latest_managed_pre_push(attempt) if attempt is not None else None
        admitted, commits, content = observe_local_execution(
            installation,
            binding=binding,
            checked=checked,
            snapshot=snapshot,
            state=state,
            execution=execution,
        )
        effect = read_local_effectiveness(
            installation, snapshot=snapshot, state=state, admitted=admitted
        )
        path = story_event_path(state.story_id)
        same_journal = (
            installation.repository.read_blobs(snapshot.tree, (path,))[path] == raw
        )
        if effect is None or effect.raw_manifest != content or not same_journal:
            raise LocalCandidateHold(
                "unavailable",
                "local-verification-pending",
                "Authorized local verification is unavailable.",
            )
        return LocalCandidateBasis(
            effect, commits, ReadExpectation(path=path, digest=sha256(raw).hexdigest())
        )
    except LocalCandidateHold:
        raise
    except (OSError, GitCommandError, ValueError) as error:
        raise LocalCandidateHold(
            "unavailable", "candidate-source-unavailable", str(error)
        ) from error


def qualify_local_guard(
    installation, binding, checked, call: GuardCall
) -> LocalCandidateBasis | GuardDecision:
    raw = call.blobs.get(story_event_path(call.story.story_id))
    if raw is None:
        return GuardDecision("unavailable", "candidate-attempt-unavailable")
    try:
        return qualify_local_candidate(
            installation,
            binding=binding,
            checked=checked,
            snapshot=call.snapshot,
            raw=raw,
        )
    except LocalCandidateHold as hold:
        return hold.guard_decision
