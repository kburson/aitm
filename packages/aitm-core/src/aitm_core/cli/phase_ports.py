"""Select the evidence ports of one installed hosted phase."""

from aitm_core.events import core_reducers, fold
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.managed.lifecycle_runtime import (
    HostedPhaseRequest,
    select_installed_managed_runtime,
)
from aitm_core.models.attempts import BindingPurpose
from aitm_core.models.binding import StoryRef
from aitm_core.models.common import LocalOutcome
from aitm_core.models.lifecycle import LifecycleState
from aitm_core.models.operations import story_event_path
from aitm_core.services import PolicyPreflight, ServicePorts, preflight_policy
from aitm_core.store.installation import Installation
from aitm_core.store.workspace import AuthorityUnavailable, BindingConflict, Workspace

_TRANSITIONS = {
    "promote": HOSTED_DELIVERY.implementation,
    "demote": HOSTED_DELIVERY.review,
}
_REVIEW_INPUTS = frozenset({"review.pass", "review.changes", "evidence.reconcile"})
_PHASES = {*_TRANSITIONS, *_REVIEW_INPUTS, "signoff", "dispose", "test"}


def _require_binding(installation, request):
    workspace = Workspace(installation)
    with workspace.lock():
        return workspace.require(
            StoryRef(story=request.story),
            request.binding,
            request.generation,
            request.session,
        )


def _pinned_life(installation, checked, story):
    revision = checked.views.planning.observed_commit
    if revision is None:
        raise AuthorityUnavailable("Hosted phase planning authority is unavailable.")
    repo = installation.repository
    path = story_event_path(story)
    raw = repo.read_blobs(repo.read_tree(revision).tree, (path,))[path]
    if raw is not None:
        state = fold(raw.splitlines(keepends=True), core_reducers())
        life = state.domains.get("lifecycle")
        if state.story_id == story and isinstance(life, LifecycleState):
            return life
    raise AuthorityUnavailable("Hosted phase story history is unavailable.")


def installed_hosted_phase_ports(
    installation: Installation,
    request: HostedPhaseRequest,
    *,
    existing: ServicePorts | None = None,
    checked: PolicyPreflight | None = None,
) -> ServicePorts:
    """Project known evidence inputs without transferring Core mutation authority."""
    if existing is not None:
        return existing
    operation = request.operation
    if operation not in _PHASES:
        raise AuthorityUnavailable("Hosted phase operation is unavailable.")
    default = ServicePorts()
    checked = preflight_policy(installation) if checked is None else checked
    policy = checked.policy
    if checked.outcome != LocalOutcome.COMPLETED or policy is None:
        raise AuthorityUnavailable("Hosted phase committed policy is unavailable.")
    if policy.config.providers.githost == "none":
        return default
    lease = _require_binding(installation, request)
    closing = operation in {"dispose", "signoff", "evidence.reconcile"}
    if lease.purpose != BindingPurpose.IMPLEMENTATION and not (
        closing
        and lease.purpose
        in {
            BindingPurpose.PLANNING,
            BindingPurpose.EVIDENCE,
            BindingPurpose.DELIVERABLE,
        }
    ):
        return default
    life = _pinned_life(installation, checked, request.story)
    if (
        life.kind not in {"story", "defect"}
        and not (closing and life.kind in {"epic", "spike"})
    ) or (
        operation in _TRANSITIONS
        and life.workflow_state.state_id != _TRANSITIONS[operation]
    ):
        return default

    runtime = select_installed_managed_runtime(installation, checked)
    invocation = runtime.resolve_hosted_phase(request) if runtime is not None else None
    if invocation is None or not isinstance(invocation.ports, ServicePorts):
        raise AuthorityUnavailable("Hosted phase capability is unavailable.")
    access = invocation.access
    if (
        access.story,
        access.session,
        access.binding,
        access.generation,
        access.capability,
        access.version,
    ) != (
        request.story,
        request.session,
        request.binding,
        request.generation,
        operation,
        1,
    ):
        raise BindingConflict(
            "The authenticated hosted phase differs from the requested scope."
        )

    ports = invocation.ports
    if operation in {"signoff", "dispose"}:
        return ServicePorts(
            housekeeping=ports.housekeeping, housekeeping_basis=ports.housekeeping_basis
        )
    if operation in _TRANSITIONS:
        return ServicePorts(
            housekeeping=ports.housekeeping,
            housekeeping_basis=ports.housekeeping_basis,
            candidate_verification=ports.candidate_verification,
            composed_source_observation=ports.composed_source_observation,
            implementation_binding=ports.implementation_binding,
        )
    if operation in _REVIEW_INPUTS:
        return ServicePorts(
            housekeeping=ports.housekeeping if closing else None,
            housekeeping_basis=ports.housekeeping_basis if closing else None,
            candidate_verification=ports.candidate_verification,
            composed_source_observation=ports.composed_source_observation,
        )
    return default
