"""Install the CLI without importing unselected route modules."""

import sys
from collections.abc import Mapping
from importlib import import_module
from pathlib import Path
from typing import TYPE_CHECKING
from uuid import uuid4

import typer
from typer.core import TyperGroup
from typer.main import get_command

from .catalog import LOCAL_MODULE, MANAGED_MODULE, ROUTES, read_routes

if TYPE_CHECKING:
    from aitm_core.cli.stories import ScopedIssuer
    from aitm_core.providers.projection_recovery import ProjectionReader
    from aitm_core.services import ServicePorts


def _execute(
    ctx: typer.Context,
    prefix: str,
    routes: Mapping[tuple[str, ...], str],
    ports: "ServicePorts | None" = None,
    metrics=None,
    local_reader=None,
    draft_issuer: "ScopedIssuer | None" = None,
    projection_reader: "ProjectionReader | None" = None,
    plan_entry_issuer: "ScopedIssuer | None" = None,
) -> None:
    from aitm_core.models.common import CommandResult, LocalOutcome

    arguments = list(ctx.args)
    path = (prefix,)
    if arguments and (prefix, arguments[0]) in routes:
        path = (prefix, arguments.pop(0))

    json_output = ctx.find_root().obj
    if "--json" in arguments:
        arguments.remove("--json")
        json_output = True

    module = routes.get(path)
    if (
        module == MANAGED_MODULE
        and len(path) == 1
        and arguments in ([], ["--help"], ["-h"])
    ):
        from .managed_catalog import group_help

        _emit(group_help(uuid4().hex), json_output)
        return
    handle = None
    if module:
        try:
            handle = getattr(import_module(module), "handle", None)
        except ModuleNotFoundError as error:
            if error.name != module:
                raise

    if handle is None:
        result = CommandResult(
            operation_id=uuid4().hex,
            local=LocalOutcome.UNAVAILABLE,
            evidence=(f"Core route is unavailable: {' '.join(path)}",),
        )
    elif plan_entry_issuer is not None:
        if (
            draft_issuer is not None
            or (projection_reader is not None and path != ("graduate", "resume"))
            or path not in (("decompose",), ("graduate", "resume"))
        ):
            result = CommandResult(
                operation_id=uuid4().hex,
                local=LocalOutcome.UNAVAILABLE,
                evidence=(
                    "Plan-entry authority requires a dedicated issuance or resume invocation.",
                ),
            )
        elif projection_reader is not None:
            result = handle(
                path,
                tuple(arguments),
                plan_entry_issuer=plan_entry_issuer,
                projection_reader=projection_reader,
            )
        else:
            result = handle(path, tuple(arguments), plan_entry_issuer=plan_entry_issuer)
    elif draft_issuer is not None and path in (("graduate",), ("graduate", "resume")):
        result = handle(
            path,
            tuple(arguments),
            draft_issuer=draft_issuer,
            projection_reader=projection_reader,
        )
    elif module == "aitm_core.cli.setup":
        result = handle(path, tuple(arguments), json_output=json_output)
    elif module == "aitm_core.cli.metrics":
        result = handle(path, tuple(arguments), service=metrics)
    elif module == LOCAL_MODULE:
        result = handle(path, tuple(arguments), reader_factory=local_reader)
    elif module == MANAGED_MODULE:
        result = handle(
            path,
            tuple(arguments),
            runtime=None if ports is None else ports.managed_lifecycle,
        )
    else:
        result = handle(path, tuple(arguments))

    _emit(result, json_output)


def _emit(result, json_output):
    if json_output:
        typer.echo(result.model_dump_json(by_alias=True))
    elif result.evidence:
        for message in result.evidence:
            typer.echo(message, err=result.exit_code != 0)
    else:
        typer.echo(result.local, err=result.exit_code != 0)
    raise typer.Exit(result.exit_code)


def _unavailable_command(route, reason):
    from aitm_core.models.common import CommandResult, LocalOutcome

    app = typer.Typer()

    @app.command(
        context_settings={"allow_extra_args": True, "ignore_unknown_options": True}
    )
    def unavailable(ctx: typer.Context):
        _emit(
            CommandResult(
                operation_id=uuid4().hex,
                local=LocalOutcome.UNAVAILABLE,
                evidence=(f"Extension {route}: {reason}",),
            ),
            ctx.find_root().obj or "--json" in ctx.args,
        )

    return get_command(app)


class InstalledGroup(TyperGroup):
    """Keep the fixed Core routes and load only an explicitly selected extension app."""

    def get_command(self, ctx, cmd_name):
        command = super().get_command(ctx, cmd_name)
        if command is not None:
            return command

        from aitm_core.ext.discovery import discover_installed, mount_extension_command
        from aitm_core.ext.registry import RegistrationError, RegistryStatus
        from aitm_core.models.common import LocalOutcome
        from aitm_core.services import preflight_policy
        from aitm_core.setup.init import _active_installation
        from aitm_core.store.fetch import Freshness
        from aitm_core.store.objects import GitCommandError, Repository

        try:
            installation, _ = _active_installation(
                Repository(Path.cwd(), "refs/heads/aitm-extension-probe")
            )
        except (GitCommandError, ValueError, OSError):
            return None
        staged = preflight_policy(installation)
        if (
            staged.outcome != LocalOutcome.COMPLETED
            or staged.policy is None
            or staged.views.code_freshness
            not in {Freshness.LOCAL_ONLY, Freshness.FRESH}
        ):
            return _unavailable_command(
                cmd_name, "committed extension policy is unavailable"
            )
        try:
            registry = discover_installed(staged.policy)
            status = registry.extension_status(cmd_name)
            if (
                status.status is RegistryStatus.MISSING
                and cmd_name not in staged.policy.config.extensions.enabled
            ):
                return None
            route = mount_extension_command(registry, cmd_name)
            if route.registration is None:
                return _unavailable_command(cmd_name, route.reason)
            return get_command(route.registration)
        except RegistrationError as error:
            return _unavailable_command(cmd_name, str(error))


def build_cli(
    routes: Mapping[tuple[str, ...], str] = ROUTES,
    *,
    ports: "ServicePorts | None" = None,
    metrics=None,
    local_reader=None,
    draft_issuer: "ScopedIssuer | None" = None,
    projection_reader: "ProjectionReader | None" = None,
    plan_entry_issuer: "ScopedIssuer | None" = None,
) -> typer.Typer:
    app = typer.Typer(
        name="aitm",
        cls=InstalledGroup,
        help="AITM Core workflow commands.",
        no_args_is_help=True,
        pretty_exceptions_enable=False,
    )

    @app.callback()
    def configure(
        ctx: typer.Context, json_output: bool = typer.Option(False, "--json")
    ) -> None:
        ctx.obj = json_output

    def route_callback(prefix: str):
        def run(ctx: typer.Context) -> None:
            _execute(
                ctx,
                prefix,
                routes,
                ports,
                metrics,
                local_reader,
                draft_issuer,
                projection_reader,
                plan_entry_issuer,
            )

        return run

    for prefix in sorted({path[0] for path in routes}):
        children = sorted(
            path[1] for path in routes if len(path) == 2 and path[0] == prefix
        )
        help_text = f"Subcommands: {', '.join(children)}." if children else None
        settings = {"allow_extra_args": True, "ignore_unknown_options": True}
        if routes.get((prefix,)) == MANAGED_MODULE:
            settings["help_option_names"] = []
        app.command(prefix, help=help_text, context_settings=settings)(
            route_callback(prefix)
        )
    return app


def main(
    *,
    draft_issuer: "ScopedIssuer | None" = None,
    projection_reader: "ProjectionReader | None" = None,
    plan_entry_issuer: "ScopedIssuer | None" = None,
) -> int:
    """Supply one issuer. Entry recovery also accepts a read-only Project reader."""
    try:
        reads = read_routes(sys.argv[1:])
        if draft_issuer is not None or plan_entry_issuer is not None:
            cli = build_cli(
                reads or ROUTES,
                draft_issuer=draft_issuer,
                projection_reader=projection_reader,
                plan_entry_issuer=plan_entry_issuer,
            )
        else:
            cli = build_cli(reads) if reads else build_cli()
        cli()
    except SystemExit as error:
        if isinstance(error.code, int):
            return error.code
        raise
    return 0
