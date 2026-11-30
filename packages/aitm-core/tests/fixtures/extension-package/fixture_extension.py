"""A wheel-declared extension with independent command and init effects."""

from pathlib import Path

import typer

from aitm_core.ext.api import CapabilitySlot, Extension, InitStepRegistration
from aitm_core.providers.backlog import BacklogObservation


def command():
    app = typer.Typer()

    @app.callback()
    def root():
        pass

    @app.command()
    def probe():
        Path("extension-command.marker").touch()
        typer.echo("installed extension command")

    return app


class Setup:
    def initialize(self, installation):
        (installation.repository.root / "extension-init.marker").touch()
        return ("installed extension initialized",)


class Provider:
    name = "fixture"

    def observe_issue(self, issue):
        return BacklogObservation(issue=issue, status="pending")


def manifest():
    return Extension(
        name="fixture",
        version="1.0.0",
        requires_core=">=0.1",
        namespace="fixture",
        owned_paths=("stories/*/*/fixture/*",),
        capabilities=(
            CapabilitySlot(
                id="fixture.ready",
                version=1,
                kind="guard",
                placements=("onExit",),
            ),
        ),
        cli_factory=command,
        backlog_factory=Provider,
        init_steps=(InitStepRegistration(id="fixture.init", version=1, factory=Setup),),
    )
