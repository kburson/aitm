"""Workflow bytes reused by lifecycle integration fixtures."""

PLAN = ".aitm/stories/000/16/plan/current.md"
PROFILE = b"""schema = "aitm.workflow/v1"
id = "project"
contract = "core.hosted-delivery/v1"

[lifecycle]
terminal = "closed"
non_delivery = "closed"
reopen_design = "design"
reopen_plan = "plan"

[recovery]
design_rework = "design"
implementation_rework = "dev"
trip = "plan"
scope_pivot = "plan"

[[states]]
id = "design"
label = "Design"

[[states]]
id = "plan"
label = "Prepare work"
onExit = ["core.plan.pickup-basis-current"]

[[states]]
id = "dev"
label = "Implement"
onEnter = ["core.dev.binding-ready"]

[[states]]
id = "review"
label = "Check"
onEnter = ["core.dev.review-candidate-current"]
onExit = ["core.closeout.complete"]

[[states]]
id = "closed"
label = "Close"
onEnter = ["core.closeout.terminal-disposition-valid"]

[[edges]]
from = "plan"
to = "dev"
operation = "core.attempt.begin-or-resume"

[[edges]]
from = "review"
to = "closed"
operation = "core.story.finalize-delivery"
"""
