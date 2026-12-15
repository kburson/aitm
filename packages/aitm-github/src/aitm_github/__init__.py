"""Register only the installed declaration. No implicit host access."""

from importlib.metadata import version

from aitm_core.ext.api import Extension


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
    from .host import current

    return Extension(
        name="github",
        namespace="github",
        requires_core=">=0.1,<0.2",
        version=version("aitm-github"),
        cli_factory=commands,
        backlog_factory=current,
        githost_factory=current,
    )
