"""The installed extension and standalone entry point share one command."""

from pathlib import Path

import typer

from .demo import demo as sample
from .local import snapshot
from .server import serve

app = typer.Typer(pretty_exceptions_enable=False)


@app.command()
def viewer(
    repository: Path = typer.Option(Path("."), "--repository"),
    anchor: Path | None = typer.Option(None, "--anchor"),
    installation: Path | None = typer.Option(None, "--installation"),
    approve: list[str] = typer.Option(
        [], "--approve", help="Approved ID=NAME, repeat per story"
    ),
    metrics_pin: Path | None = typer.Option(
        None, "--metrics-pin", help="Trusted private metrics authority (.pin)"
    ),
    demo: bool = typer.Option(False, "--demo"),
    launch: bool = typer.Option(False, "--open"),
):
    """Serve one read-only local snapshot until interrupted."""
    if demo and (
        metrics_pin or approve or anchor or installation or repository != Path(".")
    ):
        raise typer.BadParameter("The demo cannot take local data options.")
    data = (
        sample()
        if demo
        else snapshot(repository, anchor, installation, approve, metrics_pin)
    )
    serve(data, launch)
