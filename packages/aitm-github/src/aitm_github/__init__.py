"""Register only the installed declaration. No implicit host access."""

from contextvars import ContextVar
from importlib.metadata import version

from aitm_core.ext.api import Extension

_session = ContextVar("verified_host", default=None)


def commands():
    import typer

    app = typer.Typer()

    @app.callback()
    def github():
        """GitHub capabilities."""

    @app.command()
    def doctor():
        from .host import current

        try:
            current()
            host = "bound"
        except RuntimeError:
            host = "unbound"
        typer.echo(
            f"GitHub {version('aitm-github')} installed and enabled. legacy-source/v1 available. Host {host}. live qualification unknown. Verify retained receipts. governed writes disabled (#1176)."
        )

    return app


def extension():
    from aitm_core.ext.api import ManagedLifecycleRegistration

    from .host import current as disposable

    def current():
        session = _session.get()
        if session is None:
            return disposable()
        from .adoption import AuditHost
        from .adoption import current as verified

        return AuditHost(verified())

    def runtime(installation, policy):
        if _session.get() is None:
            return None
        from .adoption import runtime as select

        return select(installation, policy)

    return Extension(
        name="github",
        namespace="github",
        requires_core=">=0.1,<0.2",
        version=version("aitm-github"),
        cli_factory=commands,
        managed_lifecycle=ManagedLifecycleRegistration(factory=runtime),
        backlog_factory=current,
        githost_factory=current,
    )
