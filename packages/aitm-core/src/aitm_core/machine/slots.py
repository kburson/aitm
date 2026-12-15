from aitm_core.ext.api import CapabilitySlot
from aitm_core.machine.actions import PROJECTION
from aitm_core.machine.guards import BUILTIN_GUARDS
from aitm_core.machine.preparation import BINDING_PREPARATION

INTEGRATION_RESOURCE = CapabilitySlot(
    id="core.dev.prepare-integration-resource",
    version=1,
    kind="action",
    placements=("action",),
    execution="requested",
)

WORKFLOW_BUILTINS = (
    *BUILTIN_GUARDS,
    BINDING_PREPARATION,
    INTEGRATION_RESOURCE,
    PROJECTION,
)
