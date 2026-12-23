"""Read exact installed C16 and JIT authority for ordinary local pickup."""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
from typing import Literal

from aitm_core.config import PolicySnapshot
from aitm_core.decomposition import DecompositionUnavailable, pin_accepted_document
from aitm_core.events import core_reducers, fold
from aitm_core.jit import Baseline, Coverage, assess_jit
from aitm_core.machine.guards import GuardCall, GuardDecision, ImplementationBinding
from aitm_core.machine.preparation import BINDING_PREPARATION
from aitm_core.models.attempts import AttemptState, BindingPurpose
from aitm_core.models.binding import Binding, StoryRef
from aitm_core.models.common import LocalOutcome
from aitm_core.models.events import validate_envelope
from aitm_core.models.operations import ReadExpectation, story_event_path
from aitm_core.reducers.evidence import EvidenceState
from aitm_core.services import preflight_policy_observation
from aitm_core.store.fetch import Freshness, RefreshedViews
from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.installation import Installation
from aitm_core.store.objects import GitCommandError
from aitm_core.store.refs import GitRefAdapter, RefIdentity
from aitm_core.store.remote import read_enumerated_direct_ref
from aitm_core.store.workspace import BindingConflict, Workspace


@dataclass(frozen=True, slots=True)
class LocalPickupProof:
    binding: ImplementationBinding
    holder: str
    jit: str
    default_commit: str
    target_commit: str
    reads: tuple[ReadExpectation, ...]

    def guard(self, call: GuardCall) -> GuardDecision:
        preparing = call.identifier == BINDING_PREPARATION.id
        return GuardDecision(
            "pass",
            "qualified-local-binding-preparation"
            if preparing
            else "qualified-implementation-binding",
            f"Retained implementation holder {self.holder} and JIT {self.jit}.",
            reads=self.reads,
            binding=None if preparing else self.binding,
        )


@dataclass(frozen=True, slots=True)
class LocalPickupHold:
    status: Literal["blocked", "unavailable"]
    code: str
    reason: str

    def guard(self, call: GuardCall) -> GuardDecision:
        return GuardDecision(self.status, self.code, self.reason)

    def __str__(self) -> str:
        return f"{self.code}. {self.reason}"


def local_pickup_installation(installation: Installation) -> bool:
    return (
        installation.code_remote is None and installation.store.planning_remote is None
    )


def _unavailable(reason: str) -> LocalPickupHold:
    return LocalPickupHold("unavailable", "local-pickup-evidence-unavailable", reason)


def _conflict(reason: str) -> LocalPickupHold:
    return LocalPickupHold("blocked", "local-pickup-custody-conflict", reason)


def _invalid_ref(reason: str) -> LocalPickupHold:
    return LocalPickupHold("blocked", "local-pickup-ref-invalid", reason)


def _stale_plan(reason: str) -> LocalPickupHold:
    return LocalPickupHold("blocked", "local-pickup-plan-stale", reason)


def observe_implementation_holder(
    installation: Installation, lease: Binding, call: GuardCall, raw: bytes
):
    """Check retained implementation custody for either local or hosted pickup."""
    state = fold(raw.splitlines(keepends=True), core_reducers())
    attempts = state.domains.get("attempts")
    if isinstance(attempts, AttemptState) and lease.attempt in attempts.attempts:
        return _conflict("The implementation attempt identity is already consumed.")
    evidence = state.domains.get("evidence")
    if not isinstance(evidence, EvidenceState):
        return _unavailable("The retained implementation reservation is missing.")
    starts = evidence.facts.get("core.session.started", ())
    rows = tuple(
        row
        for row in starts
        if row.payload.attempt == lease.attempt or row.payload.binding == lease.identity
    )
    if not rows:
        return _unavailable("The retained implementation reservation is missing.")
    if len(rows) != 1:
        return _conflict("The implementation reservation is ambiguous or superseded.")
    (row,) = rows
    fact = row.payload
    detail = fact.implementation
    if detail is None:
        if fact.purpose != BindingPurpose.IMPLEMENTATION:
            return _conflict("The retained holder has the wrong purpose.")
        return _unavailable("The retained implementation reservation is untyped.")
    if (
        state.domains["lifecycle"] != call.story
        or (fact.purpose, fact.binding, fact.generation, fact.session, fact.attempt)
        != (
            lease.purpose,
            lease.identity,
            lease.generation,
            lease.session,
            lease.attempt,
        )
        or (fact.worktree, fact.branch, fact.head, fact.allowed_paths)
        != (
            lease.worktree,
            lease.branch,
            lease.source.commit,
            tuple(path.path for path in lease.paths),
        )
        or (detail.authority_store, detail.source)
        != (installation.store.store_uuid, lease.source)
    ):
        return _conflict(
            "The current receipt differs from the retained implementation holder."
        )
    if any(
        end.payload.attempt == lease.attempt or end.payload.binding == lease.identity
        for end in evidence.facts.get("core.session.ended", ())
    ):
        return _conflict("The retained implementation holder has ended.")
    return row.envelope.id


def _observe_jit(call: GuardCall, lease: Binding, raw: bytes):
    plan = call.story.accepted_documents.get("plan")
    if plan is None:
        return _unavailable("The accepted Plan is missing.")
    if plan.policy_digest != call.policy_digest:
        return _stale_plan("The accepted Plan belongs to an earlier policy.")
    try:
        header, read = pin_accepted_document(
            call.story.story_id, plan, call.blobs.get(plan.path)
        )
    except DecompositionUnavailable as error:
        return _unavailable(str(error))
    except ValueError as error:
        return _stale_plan(str(error))
    source = lease.source
    if header.get("source") != f"source:{source.commit}:{source.tree}":
        return _stale_plan(
            "The accepted Plan source differs from the implementation baseline."
        )
    latest = next(
        (
            event
            for line in reversed(raw.splitlines())
            if (event := validate_envelope(line)).type == "core.jit.recorded"
        ),
        None,
    )
    jit = call.story.jit
    if latest is None or jit is None:
        return _unavailable("The retained JIT fact is missing.")
    if (
        latest.policy_digest != call.policy_digest
        or jit.outcome != "accepted"
        or jit.baseline_snapshot is None
        or jit.attempt_generation is None
        or jit.code_baseline != jit.baseline_snapshot.commit
    ):
        return _stale_plan(
            "The latest JIT lacks exact accepted current-policy coordinates."
        )
    try:
        coverage = Coverage(
            baseline=Baseline(kind=jit.baseline_kind, snapshot=jit.baseline_snapshot),
            plan_digest=jit.plan_digest,
            plan_generation=jit.plan_generation,
            attempt=jit.attempt,
            attempt_generation=jit.attempt_generation,
            paths=jit.coverage_paths,
            complete=jit.coverage_status == "complete",
        )
    except ValueError as error:
        return _stale_plan(str(error))
    result = assess_jit(
        coverage,
        Baseline(kind="source", snapshot=source),
        plan_digest=plan.canonical_digest,
        plan_generation=plan.plan_generation,
        attempt=lease.attempt,
        attempt_generation=lease.generation,
    )
    if not result:
        return _stale_plan(
            f"The latest JIT is inapplicable to the accepted Plan: {result.reason}."
        )
    return latest.id, read


def observe_local_pickup(
    workspace: Workspace,
    lease: Binding | None,
    call: GuardCall,
    *,
    views: RefreshedViews,
    policy: PolicySnapshot,
) -> LocalPickupProof | LocalPickupHold:
    """Observe an already pinned view while the caller holds workspace custody."""
    if lease is None:
        return LocalPickupHold(
            "unavailable",
            "local-pickup-lease-unavailable",
            "The current implementation lease is missing.",
        )
    installation = workspace.installation
    repo, anchor = workspace.repo, installation.store
    default = installation.policy_ref(views.local)
    scope = StoryRef(story=call.story.story_id)
    if (
        not local_pickup_installation(installation)
        or views.code_freshness != Freshness.LOCAL_ONLY
        or default is None
        or views.local.observed_commit is None
        or policy.writes_fenced
        or views.planning.observed_commit is None
    ):
        return _unavailable(
            "The installed planning and code policy observation is unavailable."
        )
    if (
        call.snapshot.store != repo.identity
        or (views.planning.ref, views.planning.remote) != (anchor.planning_ref, None)
        or call.snapshot.revision != views.planning.observed_commit
        or views.local.observed_commit != policy.revision
        or call.policy_digest != policy.source.digest
        or lease.anchor != anchor
        or lease.scope != scope
    ):
        return _conflict("The planning, policy or store coordinates disagree.")
    branch, source = lease.branch, lease.source
    target = call.story.delivery_target
    if (
        lease.purpose != BindingPurpose.IMPLEMENTATION
        or not lease.attempt
        or source is None
    ):
        return _conflict("Exact implementation custody is required.")
    if (
        branch is None
        or not branch.startswith("refs/heads/")
        or target is None
        or target.repository != installation.code_repository
        or not target.ref.startswith("refs/heads/")
        or target.ref == anchor.planning_ref
        or branch in (anchor.planning_ref, default, target.ref)
    ):
        return _invalid_ref(
            "The implementation or delivery ref is outside the installed code route."
        )
    try:
        branch_identity, _ = RefIdentity(branch), RefIdentity(target.ref)
    except ValueError as error:
        return _invalid_ref(str(error))
    try:
        if (
            workspace.require(scope, lease.identity, lease.generation, lease.session)
            != lease
        ):
            return _conflict("The current implementation receipt changed.")
        planning_pin = read_enumerated_direct_ref(repo, anchor.planning_ref)
        default_pin = read_enumerated_direct_ref(repo, default)
        branch_pin = read_enumerated_direct_ref(repo, branch)
        target_pin = (
            default_pin
            if target.ref == default
            else read_enumerated_direct_ref(repo, target.ref)
        )
        if None in (planning_pin, default_pin, branch_pin, target_pin):
            return _unavailable(
                "A literal planning, default, implementation or target ref is missing."
            )
        if not all(repo.is_commit(commit) for commit in (branch_pin, target_pin)):
            return _invalid_ref(
                "The implementation and delivery refs must identify direct commits."
            )
        if (
            planning_pin != call.snapshot.revision
            or default_pin != policy.revision
            or branch_pin != source.commit
            or repo.commit_tree_oid(planning_pin) != call.snapshot.tree
            or repo.commit_tree_oid(branch_pin) != source.tree
        ):
            return _conflict(
                "The pinned planning, policy or implementation ref changed."
            )
        checked = preflight_policy_observation(installation, views)
        if checked.outcome != LocalOutcome.COMPLETED:
            return _unavailable(
                checked.reason or "The committed policy is unavailable."
            )
        if checked.policy != policy:
            return _conflict(
                "The current committed policy differs from the pinned policy."
            )
        if any(
            path.resolve() != Path(lease.worktree)
            for path in GitRefAdapter(repo).checked_out_paths(branch_identity)
        ):
            return _conflict("The implementation branch belongs to another worktree.")
        for commit in (branch_pin, target_pin):
            in_planning = repo.is_ancestor(anchor.root_commit, commit)
            if in_planning is None:
                return _unavailable(
                    "The code and planning histories cannot be compared."
                )
            if in_planning or not repo.has_common_ancestor(default_pin, commit):
                return _invalid_ref(
                    "The implementation or delivery ref is outside admitted code history."
                )
    except BindingConflict as error:
        return _conflict(str(error))
    except ValidationRejected as error:
        return _invalid_ref(str(error))
    except (GitCommandError, OSError) as error:
        return _unavailable(str(error))

    events = story_event_path(call.story.story_id)
    raw = call.blobs.get(events)
    if not raw:
        return _unavailable("The retained story journal is missing.")
    holder = observe_implementation_holder(workspace.installation, lease, call, raw)
    if isinstance(holder, LocalPickupHold):
        return holder
    jit = _observe_jit(call, lease, raw)
    if isinstance(jit, LocalPickupHold):
        return jit
    jit_event, plan_read = jit
    return LocalPickupProof(
        ImplementationBinding(
            call.snapshot,
            scope.story,
            lease.identity,
            lease.generation,
            branch,
            source,
            target,
            lease.attempt,
        ),
        holder,
        jit_event,
        default_pin,
        target_pin,
        (ReadExpectation(path=events, digest=sha256(raw).hexdigest()), plan_read),
    )
