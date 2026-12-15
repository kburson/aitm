"""Declare the optional receiver contract without opening a session or store."""

from importlib.metadata import version

from aitm_core.ext.api import EventRegistration, Extension
from aitm_core.usage import UsageObservation

NAME = "agent-cost"
EVENT = "agent-cost.usage.recorded"


def extension() -> Extension:
    return Extension(
        name=NAME,
        namespace=NAME,
        version=version("aitm-agent-cost"),
        requires_core=">=0.1,<0.2",
        event_types=(EventRegistration(id=EVENT, version=1, model=UsageObservation),),
    )
