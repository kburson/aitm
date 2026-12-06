"""Extension declarations and factories must provide the contract they advertise."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from aitm_core.ext.api import Extension, InitStepRegistration
from aitm_core.ext.discovery import (
    PythonEntryPoints,
    mount_extension_command,
    run_provider_init,
)
from aitm_core.ext.registry import RegistrationError, RegistryStatus


def test_duplicate_entry_point_refusal_does_not_load_second_factory():
    manifest = Extension(
        name="example", namespace="example", version="1.0", requires_core=">=0"
    )
    duplicate = Mock()
    source = SimpleNamespace(
        entry_points=lambda **_: [
            SimpleNamespace(name="example", load=lambda: manifest),
            SimpleNamespace(name="example", load=duplicate),
        ]
    )
    with pytest.raises(
        RegistrationError, match="duplicate installed entry point example"
    ):
        PythonEntryPoints(source).declarations()
    duplicate.assert_not_called()


def test_entry_point_load_errors_identify_registered_name():
    source = SimpleNamespace(
        entry_points=lambda **_: [
            SimpleNamespace(
                name="example",
                load=Mock(side_effect=OSError("metadata unreadable")),
            )
        ]
    )
    with pytest.raises(
        RegistrationError, match="cannot load extension declaration example"
    ) as error:
        PythonEntryPoints(source).declarations()
    assert isinstance(error.value.__cause__, OSError)


@pytest.mark.parametrize(
    "factory",
    [
        None,
        lambda: "not a Typer application",
        Mock(side_effect=OSError("dependency unavailable")),
    ],
)
def test_runtime_cli_requires_a_declared_factory_that_returns_an_app(factory):
    registry = SimpleNamespace(
        extension_status=lambda _: SimpleNamespace(
            registration=SimpleNamespace(cli_factory=factory),
            status=RegistryStatus.ENABLED,
        )
    )
    if factory is None:
        outcome = mount_extension_command(registry, "example")
        assert outcome.status == RegistryStatus.MISSING
        assert outcome.reason == "example has no registered CLI"
    else:
        with pytest.raises(RegistrationError, match="CLI factory"):
            mount_extension_command(registry, "example")


@pytest.mark.parametrize(
    ("factory", "reason"),
    [
        (lambda: object(), "supply initialize"),
        (
            lambda: SimpleNamespace(initialize=lambda _: ("ready", 1)),
            "tuple of evidence strings",
        ),
        (
            lambda: SimpleNamespace(initialize=lambda _: ["ready"]),
            "tuple of evidence strings",
        ),
    ],
)
def test_init_adapter_marks_only_invalid_step_pending_and_continues(factory, reason):
    context = object()

    def initialize(actual):
        assert actual is context
        return ("qualified following step",)

    broken = InitStepRegistration(id="example.bad", version=1, factory=factory)
    healthy = InitStepRegistration(
        id="example.good",
        version=1,
        factory=lambda: SimpleNamespace(initialize=initialize),
    )
    registry = SimpleNamespace(ordered=(SimpleNamespace(init_steps=(broken, healthy)),))
    evidence, pending = run_provider_init(registry, context)
    assert pending == ("example.bad",)
    assert reason in evidence[0]
    assert evidence[1:] == ("qualified following step",)
