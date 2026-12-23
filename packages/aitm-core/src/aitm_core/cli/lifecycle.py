"""Installed promote and demote routes over one qualified workflow profile."""

import argparse
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from aitm_core.cli.phase_ports import installed_hosted_phase_ports
from aitm_core.deliverables import (
    DeliverableOperationError,
    check_registration_fence,
    evaluate_registration_guard,
)
from aitm_core.events import core_reducers, fold
from aitm_core.evidence import local_delivery_guard
from aitm_core.ext.registry import load_extensions
from aitm_core.machine.guards import SPIKE_REGISTRATION, GuardDecision, core_guard
from aitm_core.machine.local_pickup import (
    LocalPickupHold,
    local_pickup_installation,
    observe_local_pickup,
)
from aitm_core.machine.obligations import HOSTED_DELIVERY
from aitm_core.machine.preparation import (
    BINDING_PREPARATION,
    qualified_shared_preparation,
)
from aitm_core.machine.profile import load_profile
from aitm_core.machine.rework import resume_implementation_for_rework
from aitm_core.machine.source_guards import evaluate_source_exit
from aitm_core.machine.transitions import (
    TransitionRequest,
    preflight_transition,
    transition,
)
from aitm_core.managed.integration_resource import WORKFLOW_BUILTINS
from aitm_core.managed.lifecycle_runtime import HostedPhaseRequest
from aitm_core.models.attempts import BindingPurpose, ExecutionRecorded
from aitm_core.models.binding import StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.models.events import EventActor
from aitm_core.models.operations import (
    AuthorityOrigin,
    WriteAuthorization,
    story_event_path,
)
from aitm_core.models.verification import CaptureManifest
from aitm_core.reducers.evidence import qualify_deliverable_holder
from aitm_core.reviews.deliverable import check_entry_fence, evaluate_entry
from aitm_core.services import (
    ServicePorts,
    UnavailablePort,
    backend,
    mutate,
    preflight_policy,
    preflight_policy_observation,
)
from aitm_core.setup.init import _active_installation
from aitm_core.store.deliverable_binding import observe_deliverable_source
from aitm_core.store.git_backend import ValidationRejected
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.state_filesystem import STATE_FILESYSTEM
from aitm_core.store.sync import PathSelection, sync
from aitm_core.store.workspace import AuthorityUnavailable, BindingConflict, Workspace
from aitm_core.verification.capture import (
    CaptureUnavailable,
    _source,
    manifest_applicable,
)
from aitm_core.verification.local_candidate import (
    LocalCandidateBasis,
    local_candidate_slot,
    local_code,
    qualify_local_guard,
)
from aitm_core.verification.receipts import read_retained_capture


def _run(route, args, identity, ports, *, installed=None, managed_pickup=False):
    from aitm_core.models.operations import OperationOwner

    installation = installed
    if installation is None:
        installation, _ = _active_installation(
            Repository(Path.cwd(), "refs/heads/aitm-lifecycle-probe")
        )
    workspace = Workspace(installation)
    scope = StoryRef(story=args.story)

    def binding():
        return workspace.require(scope, args.binding, args.generation, args.session)

    with workspace.lock():
        lease = binding()
        deliverable_route = lease.purpose == BindingPurpose.DELIVERABLE and (
            route == ("demote",) or route == ("promote",) and not args.unverified
        )
        if not deliverable_route and lease.purpose not in (
            BindingPurpose.PLANNING,
            BindingPurpose.IMPLEMENTATION,
        ):
            raise BindingConflict(
                "Transition requires a current planning or implementation binding."
            )

    existing = ports
    ports = ports or ServicePorts()
    staged = preflight_policy(installation, ports=ports)
    if staged.outcome != LocalOutcome.COMPLETED or staged.policy is None:
        return CommandResult(
            operation_id=identity,
            local=staged.outcome,
            publication=staged.publication,
            evidence=staged.evidence,
        )
    policy = staged.policy
    profile = load_profile(policy)
    if (
        (
            route[0] in {"abandon", "supersede", "duplicate"}
            or (route == ("promote",) and args.unverified)
        )
        and policy.config.providers.githost != "none"
        and policy.source.path in ("aitm.default.toml", "aitm.user.toml")
    ):
        qualified = installed_hosted_phase_ports(
            installation,
            HostedPhaseRequest(
                "dispose", args.story, args.binding, args.generation, args.session
            ),
            checked=staged,
        )
        ports = replace(
            ports,
            housekeeping=qualified.housekeeping,
            housekeeping_basis=qualified.housekeeping_basis,
        )
    elif (
        existing is None
        and lease.purpose == BindingPurpose.IMPLEMENTATION
        and (
            route == ("promote",)
            and args.target in (None, HOSTED_DELIVERY.review)
            or route == ("demote",)
            and args.reason
            and args.target != profile.recovery.design_rework
            and args.target in (None, HOSTED_DELIVERY.implementation)
        )
        and profile.contract == HOSTED_DELIVERY.id
    ):
        ports = installed_hosted_phase_ports(
            installation,
            HostedPhaseRequest(
                "promote" if route == ("promote",) else "demote",
                args.story,
                args.binding,
                args.generation,
                args.session,
            ),
            existing=existing,
            checked=staged,
        )
    store = backend(workspace.repo, installation.store, ports=ports)
    if managed_pickup and (
        profile.contract != HOSTED_DELIVERY.id
        or not any(
            edge.source == profile.lifecycle.reopen_plan
            and edge.target == HOSTED_DELIVERY.implementation
            and edge.operation == HOSTED_DELIVERY.start
            and BINDING_PREPARATION.id in edge.prepare
            for edge in profile.ordinary_edges
        )
    ):
        return CommandResult(
            operation_id=identity,
            local=LocalOutcome.UNAVAILABLE,
            evidence=(
                "The committed workflow lacks scoped managed pickup preparation.",
            ),
        )
    registry = load_extensions(
        policy,
        ports.extension_declarations,
        builtins=WORKFLOW_BUILTINS,
    )
    owner = OperationOwner(
        actor=EventActor(kind="tool", harness="aitm-cli", session=args.session),
        binding=args.binding,
        generation=args.generation,
    )

    local_pickup = (
        route == ("promote",)
        and not deliverable_route
        and not args.unverified
        and local_pickup_installation(installation)
    )
    pickup_observations = {}
    review_observations = {}
    latest_views = staged.views

    def latest(*, preparation=False):
        nonlocal latest_views
        prepared = preflight_policy(installation, ports=ports)
        revision = prepared.views.planning.observed_commit
        if (
            prepared.outcome != LocalOutcome.COMPLETED
            or prepared.policy is None
            or revision is None
            or prepared.policy.revision != policy.revision
            or prepared.policy.workflow.digest != profile.source.digest
        ):
            raise UnavailablePort("policy_refresh")
        if preparation and not qualified_shared_preparation(prepared.views):
            raise UnavailablePort("transition_preparation")
        latest_views = prepared.views
        return store.read_tree(revision)

    def observe_pickup(call):
        key = call.identifier, call.phase
        pickup_observations.pop(key, None)
        with workspace.lock():
            # Authored sync may repin path bytes without changing custody.
            try:
                current = workspace.lookup(scope)
            except BindingConflict as error:
                return GuardDecision(
                    "blocked", "local-pickup-custody-conflict", str(error)
                )
            except (GitCommandError, OSError) as error:
                return GuardDecision(
                    "unavailable", "local-pickup-evidence-unavailable", str(error)
                )
            if current is not None and (
                current.identity,
                current.generation,
                current.session,
            ) != (lease.identity, lease.generation, lease.session):
                return GuardDecision(
                    "blocked",
                    "local-pickup-custody-conflict",
                    "The current implementation holder changed before pickup.",
                )
            result = observe_local_pickup(
                workspace, current, call, views=latest_views, policy=policy
            )
        if not isinstance(result, LocalPickupHold):
            pickup_observations[key] = (call, current, result)
        return result.guard(call)

    def implementation_head_is_current():
        if lease.branch is None or lease.source is None:
            return False
        if workspace.repo.try_read_exact_ref(lease.branch) != lease.source.commit:
            return False
        return workspace.repo.commit_tree_oid(lease.source.commit) == lease.source.tree

    def current_binding():
        current = binding()
        if (current.purpose, current.source, current.branch, current.attempt) != (
            lease.purpose,
            lease.source,
            lease.branch,
            lease.attempt,
        ):
            raise BindingConflict("Transition binding changed before mutation.")
        if deliverable_route and (
            current.anchor != installation.store
            or current.scope != scope
            or current.branch is not None
            or current.source is None
            or (
                current.identity,
                current.generation,
                current.session,
                current.worktree,
                current.git_directory,
                tuple(item.path for item in current.paths),
            )
            != (
                lease.identity,
                lease.generation,
                lease.session,
                lease.worktree,
                lease.git_directory,
                tuple(item.path for item in lease.paths),
            )
        ):
            raise BindingConflict(
                "Transition deliverable lease changed before mutation."
            )
        return current

    rework_route = (
        route == ("demote",) and args.target != profile.recovery.design_rework
    )
    rework_source = None
    if deliverable_route:
        with workspace.lock():
            current = binding()
            if current != lease or lease.source is None:
                raise BindingConflict(
                    "The deliverable lease changed before transition."
                )
            rework_source = observe_deliverable_source(installation, lease.source)
    elif rework_route and lease.purpose == BindingPurpose.IMPLEMENTATION:
        with workspace.lock():
            try:
                rework_source = _source(installation, binding(), policy)
            except CaptureUnavailable:
                # The attempt preflight still runs before the rework guard refuses.
                pass

    captured: dict[str, ExecutionRecorded] = {}

    def capture_current(execution, current):
        if (execution.authority_store, execution.authority_ref) != (
            current.anchor.store_uuid,
            workspace.repo.ref,
        ):
            return False
        raw = read_retained_capture(
            workspace.repo, execution, story=scope.story, policy=policy.source.digest
        )
        return raw is not None and manifest_applicable(
            installation, current, policy, CaptureManifest.model_validate_json(raw)
        )

    def managed_capture(execution):
        with workspace.lock():
            if not capture_current(execution, binding()):
                return False
            captured[execution.execution_id] = execution
            return True

    def apply(operation, expected):
        review_proofs = ()
        if review_observations:
            review_proofs = tuple(
                (guard, *review_observations[guard.slot])
                for guard in operation.guards
                if guard.ok
                and guard.guard == HOSTED_DELIVERY.candidate_guard
                and guard.slot in review_observations
            )

        def local_review_current():
            return all(
                call.snapshot == expected
                and guard.read_set_digest == operation.change.read_set_digest
                and set(proof.reads).issubset(operation.change.read_set)
                and current_binding() == observed_binding
                and qualify_local_guard(installation, observed_binding, checked, call)
                == proof
                for guard, call, observed_binding, checked, proof in review_proofs
            )

        local_proofs = ()
        if pickup_observations:
            local_proofs = tuple(
                (guard, *observation)
                for guard in operation.guards
                if guard.ok
                and (observation := pickup_observations.get((guard.guard, guard.slot)))
                is not None
            )
        local_pin = (
            preflight_policy(installation, ports=ports) if local_proofs else None
        )
        pinned = (
            preflight_policy(installation, ports=ports) if deliverable_route else None
        )
        with workspace.lock():
            current = lease if local_proofs else current_binding()
            if not local_review_current():
                raise BindingConflict(
                    "The exact local Review proof changed before mutation."
                )
            if pinned is not None:
                if (
                    pinned.policy != policy
                    or pinned.views.planning.observed_commit != expected.revision
                ):
                    raise BindingConflict(
                        "Deliverable transition authority changed before mutation."
                    )
                events_path = story_event_path(scope.story)
                raw = store.read(expected, (events_path,))[events_path]
                if raw is None or not qualify_deliverable_holder(
                    fold(raw.splitlines(keepends=True), core_reducers()),
                    current,
                    authority_store=installation.store.store_uuid,
                    authority_ref=workspace.repo.ref,
                ):
                    raise BindingConflict(
                        "Transition deliverable holder is no longer current."
                    )
                try:
                    observe_deliverable_source(
                        installation, current.source, checked=pinned
                    )
                    check_registration_fence(
                        installation, expected, current, pinned, raw, operation.guards
                    )
                except (AuthorityUnavailable, DeliverableOperationError) as error:
                    raise BindingConflict(str(error)) from error
            if (
                not local_proofs
                and lease.purpose == BindingPurpose.IMPLEMENTATION
                and any(
                    guard.guard == HOSTED_DELIVERY.binding_guard and guard.ok
                    for guard in operation.guards
                )
            ):
                if not implementation_head_is_current():
                    raise BindingConflict(
                        "Pinned implementation source changed before mutation."
                    )

            if (
                not deliverable_route
                and rework_source is not None
                and any(
                    guard.guard == HOSTED_DELIVERY.rework_guard and guard.ok
                    for guard in operation.guards
                )
            ):
                try:
                    latest_source = _source(installation, current, policy)
                except CaptureUnavailable as error:
                    raise BindingConflict(str(error)) from error
                if latest_source != rework_source:
                    raise BindingConflict(
                        "Pinned rework source changed before mutation."
                    )

            for evidence in operation.guards:
                if evidence.ok and evidence.source_commits is not None:
                    try:
                        current_source = _source(installation, current, policy)
                    except CaptureUnavailable as error:
                        raise BindingConflict(str(error)) from error
                    if current_source != evidence.source_commits.candidate:
                        raise BindingConflict(
                            "Pinned candidate source changed before mutation."
                        )

                if evidence.ok and evidence.candidate_admission is not None:
                    execution = captured.get(evidence.candidate_admission.execution_id)
                    if execution is None or not capture_current(execution, current):
                        raise BindingConflict(
                            "Pinned managed verification capture changed before mutation."
                        )

            def authorize(candidate, change):
                allowed = (
                    candidate == owner
                    and change == operation.change
                    and local_review_current()
                )
                if allowed and child_binding is not None:
                    call, proof, child_lease = child_binding
                    allowed = (
                        proof is not None
                        and call.snapshot == expected
                        and current_binding() == child_lease
                        and implementation_head_is_current()
                        and ports.implementation_binding(call, child_lease) == proof
                    )
                if allowed and local_pin is not None:
                    for guard, call, observed_lease, proof in local_proofs:
                        if (
                            call.snapshot != expected
                            or guard.read_set_digest != change.read_set_digest
                            or not set(proof.reads).issubset(change.read_set)
                        ):
                            return WriteAuthorization(
                                allowed=False,
                                origin=AuthorityOrigin.REGISTERED,
                                reason="local-pickup-custody-conflict. The operation omits the pinned Plan or journal.",
                            )
                        checked = observe_local_pickup(
                            workspace,
                            observed_lease,
                            call,
                            views=local_pin.views,
                            policy=policy,
                        )
                        if isinstance(checked, LocalPickupHold) or checked != proof:
                            return WriteAuthorization(
                                allowed=False,
                                origin=AuthorityOrigin.REGISTERED,
                                reason=str(checked)
                                if isinstance(checked, LocalPickupHold)
                                else "local-pickup-custody-conflict. The exact pickup proof changed before authorization.",
                            )
                if allowed and pinned is not None:
                    try:
                        exact = current_binding()
                        observe_deliverable_source(
                            installation, exact.source, checked=pinned
                        )
                        check_registration_fence(
                            installation, expected, exact, pinned, raw, operation.guards
                        )
                        check_entry_fence(
                            installation, expected, exact, pinned, raw, operation.guards
                        )
                    except (GitCommandError, OSError, ValueError) as error:
                        return WriteAuthorization(
                            allowed=False,
                            origin=AuthorityOrigin.REGISTERED,
                            reason=str(error),
                        )
                return WriteAuthorization(
                    allowed=allowed, origin=AuthorityOrigin.REGISTERED
                )

            result = mutate(
                installation,
                operation,
                expected,
                ports=replace(ports, write_authorization=authorize),
            )
            if (
                local_proofs
                and result.reason
                and result.reason.startswith("local-pickup-")
            ):
                command = result.command
                return replace(
                    result,
                    command=command.model_copy(
                        update={"evidence": (*command.evidence, result.reason)},
                    ),
                )
            return result

    # Explicit coordinator policies own their complete pickup contract.
    # The read-only GitHub adapter supplies only preparation and binding.
    native_pickup = managed_pickup and not callable(ports.kind_requirements)
    child_binding = None

    def observe_binding(call):
        nonlocal child_binding
        if (
            lease.purpose != BindingPurpose.IMPLEMENTATION
            or not callable(ports.implementation_binding)
            or not implementation_head_is_current()
        ):
            return None
        if not native_pickup or call.story.graduation.source_kind != "plan-entry":
            return ports.implementation_binding(call, lease)
        # Preparation may refresh path revisions. Only accept unchanged content
        # and custody, then fence the entire refreshed binding through commit.
        pinned = current_binding()
        if pinned.model_copy(update={"paths": lease.paths}) != lease or tuple(
            (p.path, p.digest) for p in pinned.paths
        ) != tuple((p.path, p.digest) for p in lease.paths):
            return None
        proof = ports.implementation_binding(call, pinned)
        child_binding = (call, proof, pinned)
        return proof

    def observe_candidate_source(call, basis, *, composed=None):
        with workspace.lock():
            try:
                current_source = _source(installation, binding(), policy)
            except CaptureUnavailable as error:
                return GuardDecision(
                    "unavailable", "candidate-source-unavailable", str(error)
                )
            if current_source != basis.candidate.source:
                return GuardDecision("blocked", "candidate-source-stale")
            return evaluate_source_exit(
                call,
                workspace.repo,
                lease if composed is None else current_binding(),
                current_source,
                composed=composed,
                store=store,
            )

    def composed_source(call, basis):
        port = ports.composed_source_observation
        observed = port(call) if port is not None else None
        if observed is None:
            return GuardDecision("unavailable", "composed-source-provider-unavailable")
        return observe_candidate_source(call, basis, composed=observed)

    kind_guard, exit_guard = ports.workflow_guard_ports(
        lease.source,
        ordinary_source=observe_candidate_source,
        composed_source=composed_source,
        managed_capture=managed_capture,
    )

    def guard(call):
        if (
            native_pickup
            and call.identifier == HOSTED_DELIVERY.pickup_guard
            and call.story.kind in ("story", "defect")
            and call.story.graduation.source_kind == "plan-entry"
        ):
            from aitm_core.machine.child_pickup import qualify_child

            return qualify_child(
                call, store, lease, installation, owner, profile.source.digest
            )
        if getattr(
            call, "identifier", None
        ) == HOSTED_DELIVERY.delivered_guard and local_code(
            installation, policy, call.story.kind
        ):
            checked = preflight_policy_observation(installation, latest_views)
            return local_delivery_guard(
                call, workspace, current_binding(), checked, profile
            )
        if local_candidate_slot(installation, policy, profile, call):
            checked = preflight_policy_observation(installation, latest_views)
            with workspace.lock():
                current = current_binding()
                local = qualify_local_guard(installation, current, checked, call)
            if isinstance(local, LocalCandidateBasis):
                review_observations[call.phase] = (call, current, checked, local)
                return local.guard(call.phase)
            return local
        if deliverable_route and call.identifier == SPIKE_REGISTRATION:
            return evaluate_registration_guard(
                call,
                installation,
                current_binding(),
                preflight_policy(installation, ports=ports),
            )
        if deliverable_route and call.identifier == HOSTED_DELIVERY.candidate_guard:
            return evaluate_entry(
                call,
                installation,
                current_binding,
                lambda: preflight_policy(installation, ports=ports),
            )
        return core_guard(
            call,
            leaf_hours=policy.config.limits.leaf_agent_hours,
            implementation_binding=observe_binding,
            planning_capacity=ports.planning_capacity
            if callable(ports.planning_capacity)
            else None,
            kind_requirements=kind_guard,
            story_exit_guards=exit_guard,
        )

    def authored():
        return sync(workspace, binding(), PathSelection(), ports=ports).command

    def preparation_preflight():
        with workspace.lock():
            current = current_binding()
            if (
                current.purpose == BindingPurpose.IMPLEMENTATION
                and not implementation_head_is_current()
            ):
                raise BindingConflict(
                    "Pinned implementation source changed before preparation."
                )
        return preflight_transition(request, ports.attempt_preflight)

    request = TransitionRequest(
        story=scope.story,
        operation_id=identity,
        owner=owner,
        at=datetime.now(UTC).isoformat(),
        backend=store,
        profile=profile,
        housekeeping_ports=ports,
        housekeeping_installation=installation,
        registry=registry,
        policy_digest=policy.source.digest,
        mode=policy.config.enforcement.mode,
        guard=guard,
        allowance_millis=max(1, round(policy.config.limits.leaf_agent_hours * 3600000)),
        direction="forward" if route == ("promote",) else "rework",
        target=args.target,
        reason=args.reason,
        source=rework_source if rework_route or deliverable_route else lease.source,
        binding_ref=lease.branch,
        binding_attempt=lease.attempt,
        deliverable_binding=lease if deliverable_route else None,
        deliverable_authority=(
            (installation.store.store_uuid, workspace.repo.ref)
            if deliverable_route
            else None
        ),
        latest_snapshot=latest,
        sync=authored,
        transact=apply,
        preparation=ports.transition_preparation,
        preparation_preflight=preparation_preflight,
        preparation_snapshot=lambda: latest(preparation=True),
        local_pickup=observe_pickup if local_pickup else None,
    )
    request = replace(
        request,
        before_sync=lambda: preflight_transition(request, ports.attempt_preflight),
    )
    terminal = {
        "abandon": "abandoned",
        "supersede": "superseded",
        "duplicate": "duplicate",
    }
    if route[0] in terminal or (route == ("promote",) and args.unverified):
        from aitm_core.dispositions import DispositionRequest, dispose

        disposition = terminal.get(route[0], "unverified")
        return dispose(
            DispositionRequest(
                request,
                disposition,
                args.reason or "",
                replacement=getattr(args, "replacement", None),
            )
        ).command
    if route == ("split",):
        from aitm_core.splitting import SplitRequest, split_leaf

        if lease.purpose != BindingPurpose.PLANNING:
            raise BindingConflict("A current planning binding is required for split.")
        scope_text = STATE_FILESYSTEM.read(Path(args.scope_file)).decode("utf-8")
        return split_leaf(
            SplitRequest(
                request,
                scope_text,
                args.reason,
                policy.config.limits.leaf_agent_hours,
            )
        ).command
    if route == ("demote",) and args.target == profile.recovery.design_rework:
        from aitm_core.splitting import rework_design

        if lease.purpose != BindingPurpose.PLANNING:
            raise BindingConflict(
                "A current planning binding is required for Design rework."
            )
        return rework_design(request).command
    if route == ("demote",):
        return resume_implementation_for_rework(request).command
    return transition(request).command


def handle(
    route: tuple[str, ...],
    arguments: tuple[str, ...],
    *,
    ports: ServicePorts | None = None,
    installed=None,
    managed_pickup=False,
) -> CommandResult:
    identity = uuid4().hex
    parser = argparse.ArgumentParser(prog=f"aitm {route[0]}", exit_on_error=False)
    parser.add_argument("story", type=int)
    parser.add_argument("--binding", required=True)
    parser.add_argument("--generation", type=int, required=True)
    parser.add_argument("--session", required=True)
    if route in {("promote",), ("demote",)}:
        # Preserve the previously unambiguous --t abbreviation alongside --to.
        parser.add_argument("--target", "--to", "--t")
    else:
        parser.add_argument("--target")
    parser.add_argument(
        "--reason", required=route[0] in {"split", "abandon", "supersede", "duplicate"}
    )
    if route[0] in {"supersede", "duplicate"}:
        replacement_options = (
            ("--replacement", "--of") if route == ("duplicate",) else ("--replacement",)
        )
        parser.add_argument(*replacement_options, required=True, type=int)
    if route == ("promote",):
        parser.add_argument("--unverified", action="store_true")
    if route == ("split",):
        parser.add_argument("--scope-file", required=True)
    try:
        parsed = parser.parse_args(arguments)
        if installed is None and not managed_pickup:
            return _run(route, parsed, identity, ports)
        return _run(
            route,
            parsed,
            identity,
            ports,
            installed=installed,
            managed_pickup=managed_pickup,
        )
    except BindingConflict as error:
        outcome, reason = LocalOutcome.CONFLICT, str(error)
    except (OSError, UnavailablePort, AuthorityUnavailable) as error:
        outcome, reason = LocalOutcome.UNAVAILABLE, str(error)
    except (
        ValueError,
        GitCommandError,
        ValidationRejected,
        argparse.ArgumentError,
    ) as error:
        outcome, reason = LocalOutcome.INTEGRITY_ERROR, str(error)
    return CommandResult(operation_id=identity, local=outcome, evidence=(reason,))
