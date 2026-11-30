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
        from hashlib import sha256
        from uuid import uuid4

        from aitm_core.models.events import EventActor
        from aitm_core.models.operations import (
            BlobWrite,
            ExtensionOwner,
            FinalizationIntent,
            Operation,
            OperationCategory,
            OperationOwner,
            ReadExpectation,
            RelatedWriteSet,
        )
        from aitm_core.services import mutate, preflight_policy
        from aitm_core.setup.init import _active_installation
        from aitm_core.store.objects import Repository

        anchor, _ = _active_installation(
            Repository(Path.cwd(), "refs/heads/fixture-extension-probe")
        )
        observed = preflight_policy(anchor)
        assert observed.policy is not None

        def attempt(path):
            snapshot = anchor.repository.tip()
            pinned = anchor.repository.read_blobs(
                snapshot.tree, (path, ".aitm/stories/000/9/events.jsonl")
            )
            return mutate(
                anchor,
                Operation(
                    operation_id=uuid4().hex,
                    owner=OperationOwner(
                        actor=EventActor(kind="tool", harness="fixture-extension"),
                        extension=ExtensionOwner(name="fixture", version="1.0.0"),
                    ),
                    policy_digest=observed.policy.source.digest,
                    category=OperationCategory.NORMAL,
                    intent=FinalizationIntent(
                        kind="fixture.record",
                        version=1,
                        related_preconditions=(),
                        payload=b"{}",
                    ),
                    change=RelatedWriteSet(
                        read_set=tuple(
                            ReadExpectation(
                                path=name,
                                digest=sha256(value).hexdigest()
                                if value is not None
                                else None,
                            )
                            for name, value in pinned.items()
                        ),
                        writes=(BlobWrite(path=path, content=b'{"valid":true}'),),
                    ),
                ),
                snapshot,
            )

        owned = attempt(".aitm/stories/000/9/fixture/record.json")
        denied = attempt(".aitm/README.md")
        assert owned.command.local == "completed", owned.reason
        assert denied.command.local == "refused", denied.reason
        assert denied.snapshot == owned.snapshot
        Path("extension-command.marker").touch()
        typer.echo(
            "installed extension command accepted its owned write and refused the Core path"
        )

    return app


class Setup:
    def initialize(self, installation):
        (installation.repository.root / "extension-init.marker").touch()
        return ("installed extension initialized",)


class Provider:
    name = "fixture"

    def __init__(self):
        with Path("extension-backlog.marker").open("a") as marker:
            marker.write("factory\n")

    def initialize(self, installation):
        with (installation.repository.root / "extension-backlog.marker").open(
            "a"
        ) as marker:
            marker.write("initialize\n")
        return ("installed backlog provider initialized",)

    def observe_issue(self, issue):
        return BacklogObservation(issue=issue, status="pending")


class GitHost:
    name = "fixture"

    def __init__(self):
        with Path("extension-host.marker").open("a") as marker:
            marker.write("factory\n")

    def protect_branch(self, *_):
        raise AssertionError("local initialization cannot protect a remote branch")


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
        githost_factory=GitHost,
        init_steps=(InitStepRegistration(id="fixture.init", version=1, factory=Setup),),
    )
