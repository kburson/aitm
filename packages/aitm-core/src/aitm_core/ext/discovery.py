"""Discover installed declarations and invoke only policy-enabled contributions."""

from collections.abc import Iterable
from functools import cache
from importlib import metadata
from typing import Protocol

import typer

from aitm_core.config import PolicySnapshot
from aitm_core.ext.api import Extension
from aitm_core.ext.ownership import ExtensionWriteAuthorizer
from aitm_core.ext.registry import (
    RegistrationError,
    Registry,
    RegistryStatus,
    Resolution,
    load_extensions,
)
from aitm_core.store.installation import Installation


class EntryPoint(Protocol):
    @property
    def name(self) -> str: ...

    def load(self) -> object: ...


class EntryPointMetadata(Protocol):
    def entry_points(self, *, group: str) -> Iterable[EntryPoint]: ...

    def version(self, distribution_name: str) -> str: ...


class ExtensionRuntime(Protocol):
    def declarations(self) -> tuple[Extension, ...]: ...

    def core_version(self) -> str: ...


class PythonEntryPoints:
    """Load extension declarations and compatibility facts from Python metadata."""

    def __init__(self, source: EntryPointMetadata = metadata):
        self._source = source

    def declarations(self) -> tuple[Extension, ...]:
        entries = sorted(
            self._source.entry_points(group="aitm.extensions"),
            key=lambda entry: entry.name,
        )
        declarations = {}
        for entry in entries:
            if entry.name in declarations:
                raise RegistrationError(f"duplicate installed entry point {entry.name}")
            try:
                provider = entry.load()
                manifest = provider() if callable(provider) else provider
            except Exception as error:
                raise RegistrationError(
                    f"cannot load extension declaration {entry.name}: {error}"
                ) from error
            if not isinstance(manifest, Extension) or manifest.name != entry.name:
                raise RegistrationError(
                    f"{entry.name} must declare a matching Extension"
                )
            declarations[entry.name] = manifest
        return tuple(declarations.values())

    def core_version(self) -> str:
        return self._source.version("aitm-core")


PYTHON_ENTRY_POINTS = PythonEntryPoints()


@cache
def installed_declarations() -> tuple[Extension, ...]:
    """Read installed metadata once per process, without invoking effect factories."""
    return PYTHON_ENTRY_POINTS.declarations()


def validate_mounted_registry(registry: Registry) -> None:
    from aitm_core.cli.catalog import ROUTES

    ExtensionWriteAuthorizer(registry)
    reserved = {path[0] for path in ROUTES}
    for manifest in registry.ordered:
        if manifest.cli_factory is not None and manifest.name in reserved:
            raise RegistrationError(f"Core CLI route is reserved: {manifest.name}")


def discover_installed(
    policy: PolicySnapshot, *, runtime: ExtensionRuntime | None = None
) -> Registry:
    registry = load_extensions(policy, runtime=runtime)
    validate_mounted_registry(registry)
    return registry


def mount_extension_command(registry: Registry, route: str) -> Resolution[typer.Typer]:
    selected = registry.extension_status(route)
    manifest = selected.registration
    if manifest is None:
        return Resolution(selected.status, reason=selected.reason)
    if manifest.cli_factory is None:
        return Resolution(
            RegistryStatus.MISSING, reason=f"{route} has no registered CLI"
        )
    try:
        app = manifest.cli_factory()
    except Exception as error:
        raise RegistrationError(f"{route} CLI factory failed: {error}") from error
    if not isinstance(app, typer.Typer):
        raise RegistrationError(f"{route} CLI factory must return a Typer application")
    return Resolution(RegistryStatus.ENABLED, app)


def run_provider_init(
    registry: Registry, context: Installation
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Run the admitted init steps in the existing registry order."""
    evidence = []
    pending = []
    for manifest in registry.ordered:
        for step in manifest.init_steps:
            try:
                contribution = step.factory()
                initialize = getattr(contribution, "initialize", None)
                if not callable(initialize):
                    raise RegistrationError("init factory must supply initialize()")
                result = initialize(context)
                if not isinstance(result, tuple) or not all(
                    isinstance(item, str) for item in result
                ):
                    raise RegistrationError(
                        "init result must be a tuple of evidence strings"
                    )
            except Exception as error:
                pending.append(step.id)
                evidence.append(f"Extension init step {step.id} is pending: {error}")
            else:
                evidence.extend(result)
    return tuple(evidence), tuple(pending)
