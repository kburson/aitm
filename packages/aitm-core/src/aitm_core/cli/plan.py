"""Installed plan acceptance and provisional attempt reconciliation."""

import argparse
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from aitm_core.cli.review_import import accept
from aitm_core.events import UnavailableReducer
from aitm_core.jit import Baseline, Coverage
from aitm_core.models.attempts import BindingPurpose, ImplementationAdoption
from aitm_core.models.binding import StoryRef
from aitm_core.models.common import CommandResult, LocalOutcome
from aitm_core.models.events import EventActor
from aitm_core.models.lifecycle import Estimate
from aitm_core.models.operations import (
    AuthorityOrigin,
    Operation,
    OperationOwner,
    WriteAuthorization,
)
from aitm_core.planning_evidence import (
    PlanningContext,
    PlanningRefusal,
    _result,
    _state,
    reconcile_attempt,
    record_jit,
    run_estimate,
)
from aitm_core.reducers.evidence import (
    provisional_implementation_rows,
    qualify_deliverable_holder,
)
from aitm_core.rules.provisional_implementation import (
    ProvisionalImplementationIntake,
    adoption_identity,
    read_adoption,
    read_reservation,
    require_pending,
)
from aitm_core.services import (
    ServicePorts,
    UnavailablePort,
    backend,
    mutate,
    preflight_policy,
)
from aitm_core.setup.init import _active_installation
from aitm_core.store.backend import OperationResult, Snapshot
from aitm_core.store.deliverable_binding import observe_deliverable_source
from aitm_core.store.objects import GitCommandError, Repository
from aitm_core.store.workspace import AuthorityUnavailable, BindingConflict, Workspace


def _parse_arguments(route: str, arguments: tuple[str, ...]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog=route, exit_on_error=False)
    parser.add_argument("--story", type=int, required=True)
    if route in ("attempt", "jit"):
        parser.add_argument("--attempt", required=True)
        parser.add_argument("--attempt-generation", type=int, required=True)
    if route == "jit":
        parser.add_argument("--baseline", required=True)
        parser.add_argument("--coverage", required=True, action="append")
        parser.add_argument("--partial", action="store_true")
    if route == "estimate":
        parser.add_argument("--phase", choices=("refine", "plan", "jit"), required=True)
        parser.add_argument("--hours", type=float, required=True)
        parser.add_argument(
            "--basis", choices=("clock", "effort", "delivery"), default="clock"
        )
        parser.add_argument("--size", required=True)
        parser.add_argument("--priority", required=True)
        parser.add_argument("--source", required=True)
        parser.add_argument("--rationale", required=True)
    parser.add_argument("--binding", required=True)
    parser.add_argument("--generation", type=int, required=True)
    parser.add_argument("--session", required=True)
    return parser.parse_args(arguments)


def _run(route: str, arguments: tuple[str, ...], identity: str) -> CommandResult:
    args = _parse_arguments(route, arguments)
    scope = StoryRef(story=args.story)
    installation, _ = _active_installation(
        Repository(Path.cwd(), "refs/heads/aitm-plan-probe")
    )
    workspace = Workspace(installation)
    with workspace.lock():
        binding = workspace.require(scope, args.binding, args.generation, args.session)
        if route == "attempt" and (
            binding.purpose != BindingPurpose.IMPLEMENTATION
            or binding.source is None
            or binding.attempt != args.attempt
        ):
            raise BindingConflict(
                "Reconciliation requires the current implementation binding."
            )
        prepared = preflight_policy(installation)
        if prepared.outcome != LocalOutcome.COMPLETED:
            return CommandResult(
                operation_id=identity,
                local=prepared.outcome,
                publication=prepared.publication,
                evidence=prepared.evidence,
            )
        revision = prepared.views.planning.observed_commit
        if revision is None or prepared.policy is None:
            raise UnavailablePort("policy_refresh")
        store = backend(workspace.repo, installation.store)
        owner = OperationOwner(
            actor=EventActor(kind="tool", harness="aitm-cli", session=args.session),
            binding=args.binding,
            generation=args.generation,
        )
        reservation = None

        def publish(operation: Operation, expected: Snapshot) -> OperationResult:
            intake = (
                ProvisionalImplementationIntake(
                    workspace,
                    prepared,
                    expected,
                    binding,
                    operation,
                    reservation=reservation,
                )
                if reservation is not None
                else None
            )

            def authorize(candidate, change):
                allowed = candidate == owner and operation.change == change
                if allowed and intake is not None:
                    try:
                        allowed = intake.authorized()
                    except (GitCommandError, OSError, ValueError):
                        allowed = False
                if (
                    allowed
                    and route == "jit"
                    and binding.purpose == BindingPurpose.DELIVERABLE
                ):
                    try:
                        observe_deliverable_source(
                            installation, binding.source, checked=prepared
                        )
                    except AuthorityUnavailable as error:
                        return WriteAuthorization(
                            allowed=False,
                            origin=AuthorityOrigin.REGISTERED,
                            reason=str(error),
                        )
                return WriteAuthorization(
                    allowed=allowed, origin=AuthorityOrigin.REGISTERED
                )

            ports = ServicePorts(write_authorization=authorize)
            if intake is not None:
                ports = replace(ports, provisional_implementation=intake)
            return mutate(
                installation,
                operation,
                expected,
                ports=ports,
            )

        source = binding.source
        if route == "jit":
            if binding.purpose not in (
                BindingPurpose.PLANNING,
                BindingPurpose.IMPLEMENTATION,
                BindingPurpose.DELIVERABLE,
            ):
                raise BindingConflict(
                    "JIT requires a planning, implementation or deliverable binding."
                )
            if len(args.baseline) not in (40, 64) or any(
                character not in "0123456789abcdef" for character in args.baseline
            ):
                raise PlanningRefusal("JIT requires a full commit object ID.")
            if source is None:
                return _result(
                    identity,
                    LocalOutcome.UNAVAILABLE,
                    "JIT requires source coordinates from the current binding.",
                )
            if source.commit != args.baseline:
                raise BindingConflict("JIT baseline differs from the bound source.")
        if route == "design" and binding.purpose != BindingPurpose.PLANNING:
            raise BindingConflict("Design exemption requires a planning binding.")
        if route == "estimate" and binding.purpose != BindingPurpose.PLANNING:
            raise BindingConflict("Estimate observations require a planning binding.")

        context = PlanningContext(
            backend=store,
            snapshot=store.read_tree(revision),
            owner=owner,
            policy_digest=prepared.policy.source.digest,
            operation_id=identity,
            at=datetime.now(UTC).isoformat(),
            publish=publish,
            scope=scope,
            source=source,
        )
        if route == "design":
            from aitm_core.planning_evidence import exempt_design

            return _command(exempt_design(context))
        if route == "estimate":
            return _command(
                run_estimate(
                    context,
                    Estimate(
                        phase=args.phase,
                        agent_hours=args.hours,
                        basis=args.basis,
                        size=args.size,
                        priority=args.priority,
                    ),
                    source=args.source,
                    rationale=args.rationale,
                )
            )
        if route == "jit":
            _, state, lifecycle = _state(context)
            plan = lifecycle.accepted_documents.get("plan")
            if plan is None or source is None:
                raise PlanningRefusal("No current accepted plan or baseline.")
            if (
                lifecycle.kind == "spike"
                and binding.purpose != BindingPurpose.DELIVERABLE
            ):
                raise BindingConflict(
                    "Spike JIT requires a retained deliverable reservation."
                )
            if binding.purpose == BindingPurpose.DELIVERABLE:
                if (args.attempt, args.attempt_generation) != (
                    binding.attempt,
                    binding.generation,
                ) or not qualify_deliverable_holder(
                    state,
                    binding,
                    authority_store=installation.store.store_uuid,
                    authority_ref=workspace.repo.ref,
                ):
                    raise BindingConflict(
                        "JIT requires the exact retained deliverable reservation."
                    )
                observe_deliverable_source(installation, source, checked=prepared)
            return _command(
                record_jit(
                    context,
                    Coverage(
                        baseline=Baseline(
                            kind="deliverable"
                            if binding.purpose == BindingPurpose.DELIVERABLE
                            else "source",
                            snapshot=source,
                        ),
                        plan_digest=plan.canonical_digest,
                        plan_generation=plan.plan_generation,
                        attempt=args.attempt,
                        attempt_generation=args.attempt_generation,
                        paths=tuple(args.coverage),
                        complete=not args.partial,
                    ),
                    deliverable_binding=(
                        binding
                        if binding.purpose == BindingPurpose.DELIVERABLE
                        else None
                    ),
                )
            )
        _, state, _ = _state(context)
        if provisional_implementation_rows(state, binding.attempt):
            reservation = read_reservation(workspace, context.snapshot, binding)
        if reservation is not None:
            pin = reservation.pin
            if args.attempt_generation != pin.attempt_generation:
                raise BindingConflict(
                    "The original provisional attempt generation is stale."
                )
            retained = read_adoption(workspace, context.snapshot, binding, reservation)
            if retained is not None:
                return _command(retained)
            require_pending(workspace, prepared, context.snapshot, binding, reservation)
            context = replace(context, operation_id=adoption_identity(reservation))
            return _command(
                reconcile_attempt(
                    context,
                    attempt=args.attempt,
                    generation=args.attempt_generation,
                    adoption=ImplementationAdoption(
                        reservation_event=reservation.envelope.id,
                        reservation_operation=reservation.envelope.operation_id,
                        generation=binding.generation,
                        observed_at=datetime.fromisoformat(context.at),
                    ),
                    reservation_read=reservation.record_read,
                )
            )
        return _command(
            reconcile_attempt(
                context, attempt=args.attempt, generation=args.attempt_generation
            )
        )


def _command(result: OperationResult) -> CommandResult:
    if result.reason is not None and not result.command.evidence:
        return result.command.model_copy(update={"evidence": (result.reason,)})
    return result.command


def handle(route: tuple[str, ...], arguments: tuple[str, ...]) -> CommandResult:
    if route == ("plan", "accept"):
        return accept("plan", arguments)
    identity = uuid4().hex
    if route in (
        ("design", "exempt"),
        ("attempt", "reconcile"),
        ("estimate",),
        ("jit",),
    ):
        try:
            return _run(route[0], arguments, identity)
        except (
            AuthorityUnavailable,
            UnavailablePort,
            UnavailableReducer,
            GitCommandError,
            OSError,
        ) as error:
            return _result(identity, LocalOutcome.UNAVAILABLE, str(error))
        except (argparse.ArgumentError, BindingConflict, PlanningRefusal) as error:
            return _result(identity, LocalOutcome.REFUSED, str(error))
        except ValueError as error:
            return _result(identity, LocalOutcome.INTEGRITY_ERROR, str(error))
    return _result(
        identity,
        LocalOutcome.UNAVAILABLE,
        f"Core route is unavailable: {' '.join(route)}",
    )
