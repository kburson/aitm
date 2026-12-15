"""Exercise installed declarations through the host's policy boundary."""

from importlib.metadata import version
from types import SimpleNamespace

from aitm_core.ext.discovery import discover_installed
from aitm_core.ext.registry import RegistryStatus
from aitm_core.models.config import ExtensionConfig
from aitm_core.usage import UsageObservation


def registry(*names):
    config = SimpleNamespace(extensions=ExtensionConfig(enabled=names))
    return discover_installed(SimpleNamespace(config=config))


def test_capture_is_opt_in():
    assert registry().extension_status("agent-cost").status == RegistryStatus.DISABLED
    selected = registry("agent-cost").extension_status("agent-cost")
    assert selected.status == RegistryStatus.ENABLED
    assert selected.registration.version == version("aitm-agent-cost")
    (event,) = selected.registration.event_types
    assert event.model is UsageObservation
    assert (event.id, event.version) == ("agent-cost.usage.recorded", 1)
    assert not selected.registration.owned_paths
