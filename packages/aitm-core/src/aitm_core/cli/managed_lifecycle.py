"""Public managed command dispatch and thin adapters over owning Core services."""

import argparse
from collections.abc import Mapping
from importlib import import_module
from json import loads
from pathlib import Path
from uuid import uuid4

from aitm_core.cli.managed_catalog import (
    MANAGED_COMMANDS,
    MANAGED_OPERATIONS,
    BackfillArguments,
    BackfillDetail,
    CatalogArguments,
    CatalogDetail,
    ManagedArguments,
    ManagedLifecycleResult,
    ManagedRouteSpec,
    PickupArguments,
    PickupDetail,
    PrArguments,
    ProvisionDetail,
    RetirementDetail,
    ScopedArguments,
    group_help,
)
from aitm_core.managed.claims import ManagedConflict
from aitm_core.managed.incarnations import ManagedPublicationPending
from aitm_core.managed.lifecycle_runtime import (
    BackfillInvocation,
    InstalledManagedRuntime,
    ManagedLifecycleAccess,
    ManagedLifecycleInvocation,
    ManagedLifecycleRuntime,
    PickupInvocation,
    ProvisionInvocation,
    RetirementInvocation,
)
from aitm_core.models.common import CommandResult, LocalOutcome, PublicationOutcome


class _Unavailable(ValueError):
    pass


class _Refused(ValueError):
    pass


def _command(
    identity: str, local: LocalOutcome, reason: str | None = None
) -> CommandResult:
    return CommandResult(
        operation_id=identity, local=local, evidence=() if reason is None else (reason,)
    )


def _result(
    spec: ManagedRouteSpec | None, identity: str, local: LocalOutcome, reason: str
):
    envelope = ManagedLifecycleResult if spec is None else spec.result
    return envelope(
        operation="core.managed.unknown" if spec is None else spec.operation,
        result=_command(identity, local, reason),
    )


def dispatch_managed(
    operation_id: str,
    arguments: Mapping[str, object],
    *,
    runtime: ManagedLifecycleRuntime | None = None,
) -> ManagedLifecycleResult:
    """Validate the versioned invocation and use only its registered Core route."""
    identity = uuid4().hex
    spec = MANAGED_OPERATIONS.get(operation_id)
    if spec is None:
        return _result(
            None, identity, LocalOutcome.UNAVAILABLE, "Unknown managed operation."
        )
    try:
        request = spec.arguments.model_validate(arguments)
    except ValueError:
        return _result(
            spec, identity, LocalOutcome.INTEGRITY_ERROR, "Invalid managed arguments."
        )
    return _dispatch(spec, request, runtime, identity)


def _dispatch(
    spec: ManagedRouteSpec,
    request: ManagedArguments,
    runtime: ManagedLifecycleRuntime | None,
    identity: str,
) -> ManagedLifecycleResult:
    try:
        try:
            handler = getattr(import_module(spec.module), spec.handler, None)
        except ModuleNotFoundError as error:
            if error.name != spec.module:
                raise
            handler = None
        if not callable(handler):
            raise _Unavailable("The registered managed command handler is unavailable.")
        invocation = _resolve(spec, request, runtime)
        command, detail = handler(request, invocation, identity)
        return spec.result(operation=spec.operation, result=command, detail=detail)
    except ManagedPublicationPending as error:
        return spec.result(
            operation=spec.operation,
            result=CommandResult(
                operation_id=error.operation_id,
                local=LocalOutcome.UNAVAILABLE,
                publication=PublicationOutcome.PENDING,
                evidence=("Managed publication has not yet verified.",),
                recovery=error.recovery_ref,
            ),
        )
    except _Unavailable as error:
        return _result(spec, identity, LocalOutcome.UNAVAILABLE, str(error))
    except _Refused as error:
        return _result(spec, identity, LocalOutcome.REFUSED, str(error))
    except ManagedConflict:
        return _result(
            spec, identity, LocalOutcome.CONFLICT, "Managed authority changed."
        )
    except OSError:
        return _result(
            spec,
            identity,
            LocalOutcome.UNAVAILABLE,
            "Managed authority is unavailable.",
        )
    except ValueError:
        return _result(
            spec,
            identity,
            LocalOutcome.INTEGRITY_ERROR,
            "Invalid managed result or authority.",
        )


def _resolve(
    spec: ManagedRouteSpec,
    request: ManagedArguments,
    runtime: ManagedLifecycleRuntime | None,
) -> ManagedLifecycleInvocation | None:
    if spec.capability is None:
        return None
    if not isinstance(runtime, ManagedLifecycleRuntime) or not isinstance(
        request, ScopedArguments
    ):
        raise _Unavailable("No qualified managed lifecycle runtime is installed.")
    invocation = runtime.resolve(spec.operation, request)
    if invocation is None:
        raise _Unavailable(
            "The managed lifecycle capability is unavailable for this scope."
        )
    access = getattr(invocation, "access", None)
    if not isinstance(access, ManagedLifecycleAccess) or (
        access.story,
        access.session,
        access.capability,
        access.version,
    ) != (request.story, request.session, spec.capability, request.version):
        raise _Refused(
            "The managed operation differs from its authenticated scope or capability."
        )
    operation = getattr(request, "operation_id", None)
    if operation is not None and access.operation_id != operation:
        raise _Refused(
            "The requested operation differs from the retained managed identity."
        )
    if isinstance(request, PickupArguments) and (access.binding, access.generation) != (
        request.binding,
        request.generation,
    ):
        raise _Refused("The managed pickup differs from the authenticated binding.")
    if isinstance(request, PrArguments) and (access.binding, access.generation) != (
        request.binding,
        request.generation,
    ):
        raise _Refused("The managed PR differs from the authenticated binding.")
    return invocation


def _installed_runtime() -> ManagedLifecycleRuntime | None:
    """Select only the optional runtime declared by the active, committed provider."""

    from aitm_core.ext.discovery import discover_installed
    from aitm_core.ext.registry import RegistrationError
    from aitm_core.services import preflight_policy
    from aitm_core.setup.init import _active_installation
    from aitm_core.store.fetch import Freshness
    from aitm_core.store.objects import GitCommandError, Repository

    try:
        installation, _ = _active_installation(
            Repository(Path.cwd(), "refs/heads/aitm-managed-lifecycle-probe")
        )
        preflight = preflight_policy(installation)
        policy = preflight.policy
        if (
            preflight.outcome != LocalOutcome.COMPLETED
            or policy is None
            or policy.writes_fenced
            or preflight.views.code_freshness
            not in (Freshness.FRESH, Freshness.LOCAL_ONLY)
        ):
            return None
        provider = policy.config.providers.githost
        if provider == "none" or provider not in policy.config.extensions.enabled:
            return None
        extension = discover_installed(policy).extension_status(provider).registration
        if extension is None or extension.managed_lifecycle is None:
            return None
        runtime = extension.managed_lifecycle.factory(installation, policy)
    except (OSError, GitCommandError, RegistrationError, ValueError):
        return None
    if not isinstance(runtime, ManagedLifecycleRuntime):
        return None
    return InstalledManagedRuntime(installation, runtime)


def _parser(spec: ManagedRouteSpec) -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="aitm " + " ".join(spec.command),
        description=spec.help,
        allow_abbrev=False,
        exit_on_error=False,
    )
    schema = spec.arguments.model_json_schema()
    for field, property_schema in schema["properties"].items():
        form = next(
            (
                form
                for form in property_schema.get("anyOf", ())
                if form.get("type") != "null"
            ),
            property_schema,
        )
        kind = {"integer": int, "string": str, "boolean": loads}.get(
            form.get("type"), loads
        )
        args = {
            "help": property_schema.get("description"),
            "default": argparse.SUPPRESS,
            "type": kind,
        }
        if field == "story":
            parser.add_argument(field, **args)
        else:
            parser.add_argument(
                "--" + field.replace("_", "-"),
                required=field in schema.get("required", ()),
                **args,
            )
    return parser


def handle(
    route: tuple[str, ...],
    arguments: tuple[str, ...],
    *,
    runtime: ManagedLifecycleRuntime | None = None,
) -> ManagedLifecycleResult:
    identity = uuid4().hex
    if route == ("managed",) and (not arguments or arguments in (("--help",), ("-h",))):
        return group_help(identity)
    spec = MANAGED_COMMANDS.get(route)
    if spec is None:
        return _result(
            None, identity, LocalOutcome.UNAVAILABLE, "Unknown managed command."
        )
    parser = _parser(spec)
    if "--help" in arguments or "-h" in arguments:
        return _result(
            spec, identity, LocalOutcome.COMPLETED, parser.format_help().rstrip()
        )
    try:
        request = spec.arguments.model_validate(vars(parser.parse_args(arguments)))
    except (argparse.ArgumentError, ValueError) as error:
        return _result(spec, identity, LocalOutcome.INTEGRITY_ERROR, str(error))
    if spec.capability is not None and runtime is None:
        runtime = _installed_runtime()
    return _dispatch(spec, request, runtime, identity)


def describe_catalog(request: CatalogArguments, _invocation, identity: str):
    chosen = request.operation_id
    if chosen is not None and chosen not in MANAGED_OPERATIONS:
        raise _Unavailable("Unknown managed operation.")
    entries = (
        MANAGED_OPERATIONS.values() if chosen is None else (MANAGED_OPERATIONS[chosen],)
    )
    return _command(identity, LocalOutcome.COMPLETED), CatalogDetail(
        operations=tuple(entry.describe() for entry in entries)
    )


def create(request: ScopedArguments, invocation: ProvisionInvocation, identity: str):
    return _provision(request, invocation, identity)


def reconcile(request: ScopedArguments, invocation: ProvisionInvocation, identity: str):
    return _provision(request, invocation, identity, recovering=True)


def _provision(
    request: ScopedArguments,
    invocation: ProvisionInvocation,
    identity: str,
    *,
    recovering: bool = False,
):
    from aitm_core.managed.integration_resource import (
        IntegrationResourceRequest,
        prepare_integration_resource,
    )

    if not isinstance(invocation, ProvisionInvocation):
        raise _Unavailable("A qualified provisioning service is required.")
    service, operation, access = (
        invocation.service,
        invocation.request,
        invocation.access,
    )
    plan_resource = isinstance(operation, IntegrationResourceRequest)
    provision = operation.provision if plan_resource else operation
    resource = provision.incarnation
    if (
        service.managed.installation != access.installation
        or resource.key.story != request.story
        or resource.key.repository != access.installation.code_repository
        or plan_resource
        and operation.provisioning is not service
    ):
        raise _Refused(
            "The provisioning request differs from its authenticated resource."
        )
    if recovering:
        retained = service.managed.read(resource.key)
        if retained is None or retained.incarnation != resource:
            raise _Refused("No exact existing managed resource matches this recovery.")
    outcome = (
        prepare_integration_resource(operation)
        if plan_resource
        else service.provision(operation)
    )
    local = {
        "verified": LocalOutcome.COMPLETED,
        "pending": LocalOutcome.UNAVAILABLE,
        "refused": LocalOutcome.REFUSED,
        "unsupported": LocalOutcome.UNAVAILABLE,
    }[outcome.status]
    public_status = PublicationOutcome.NOT_APPLICABLE
    if outcome.status == "verified":
        public_status = PublicationOutcome.VERIFIED
    elif outcome.status == "pending":
        public_status = PublicationOutcome.PENDING
    return CommandResult(
        operation_id=outcome.operation_id or resource.operation,
        local=local,
        publication=public_status,
        evidence=outcome.evidence
        if outcome.status == "verified"
        else (f"Managed resource setup is {outcome.status}.",),
        recovery=outcome.recovery_ref,
    ), ProvisionDetail(
        status=outcome.status,
        story=resource.key.story,
        source=resource.source.ref,
        target=resource.target.ref,
        incarnation=resource.identity,
        pull_request=outcome.pull_request if outcome.status == "verified" else None,
        proof_refs=outcome.evidence,
    )


def pickup(request: PickupArguments, invocation: PickupInvocation, identity: str):
    from aitm_core.cli import lifecycle
    from aitm_core.machine.obligations import HOSTED_DELIVERY

    if not isinstance(invocation, PickupInvocation) or (
        invocation.ports.transition_preparation is None
        or not callable(invocation.ports.implementation_binding)
    ):
        raise _Unavailable(
            "Qualified preparation and implementation binding are required."
        )
    target = HOSTED_DELIVERY.implementation
    if request.target not in (None, target):
        raise _Refused("Managed pickup requires the configured Develop destination.")
    command = lifecycle.handle(
        ("promote",),
        (
            str(request.story),
            f"--binding={request.binding}",
            f"--generation={request.generation}",
            f"--session={request.session}",
            f"--target={target}",
        ),
        ports=invocation.ports,
        installed=invocation.access.installation,
        managed_pickup=True,
    )
    return command, PickupDetail(
        story=request.story,
        binding=request.binding,
        generation=request.generation,
        target=target,
    )


def backfill(request: BackfillArguments, invocation: BackfillInvocation, identity: str):
    from aitm_core.managed.targets import backfill_target

    if not isinstance(invocation, BackfillInvocation):
        raise _Unavailable("A qualified target declaration and observer are required.")
    operation, access = invocation.request, invocation.access
    if (
        operation.story,
        operation.source.repository,
        operation.target.repository,
        operation.source.ref,
        operation.target.ref,
        operation.target_incarnation,
    ) != (
        request.story,
        access.installation.code_repository,
        access.installation.code_repository,
        request.source,
        request.target,
        request.target_incarnation,
    ) or request.operation_id not in (None, operation.operation_id):
        raise _Refused(
            "The target declaration differs from its authenticated literal scope."
        )
    command = backfill_target(
        access.installation,
        operation,
        authorize=invocation.authorize,
        observe=invocation.observe,
        ports=invocation.ports,
    )
    return command, BackfillDetail(
        story=request.story,
        source=request.source,
        target=request.target,
        target_incarnation=request.target_incarnation,
    )


def retire(request: ScopedArguments, invocation: RetirementInvocation, identity: str):
    if not isinstance(invocation, RetirementInvocation):
        raise _Unavailable(
            "A qualified retirement service and terminal intent are required."
        )
    service, intent, access = invocation.service, invocation.intent, invocation.access
    if (
        service.authority.managed.installation != access.installation
        or intent.incarnation.key.story != request.story
        or intent.incarnation.key.repository != access.installation.code_repository
    ):
        raise _Refused("The retirement intent differs from its authenticated resource.")
    outcome = service.run(intent)
    local = {
        "verified": LocalOutcome.COMPLETED,
        "pending": LocalOutcome.UNAVAILABLE,
        "held": LocalOutcome.CONFLICT,
        "unsupported": LocalOutcome.UNAVAILABLE,
    }[outcome.status]
    return CommandResult(
        operation_id=access.operation_id or identity,
        local=local,
        publication=PublicationOutcome.VERIFIED
        if outcome.status == "verified"
        else PublicationOutcome.NOT_APPLICABLE,
        evidence=outcome.evidence
        if outcome.status == "verified"
        else (f"Managed retirement is {outcome.status}.",),
    ), RetirementDetail(
        status=outcome.status,
        story=request.story,
        source=intent.parent.source.ref,
        incarnation=intent.parent.incarnation,
        pull_request=intent.pull_request,
        invalidate_host_evidence=outcome.invalidate_host_evidence,
    )
