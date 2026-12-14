"""Private viewer extension. Registration never reads a repository."""


def cli_factory():
    from .cli import app

    return app


def extension():
    from aitm_core.ext.api import Extension

    return Extension(
        name="viewer",
        namespace="viewer",
        version="0.1.0",
        requires_core="==0.1.0",
        cli_factory=cli_factory,
    )
