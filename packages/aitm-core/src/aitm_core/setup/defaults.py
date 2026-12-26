"""Explicit initial workflow for a fresh installation only."""

WORKFLOW = """schema = "aitm.workflow/v1"
id = "delivery"
contract = "core.hosted-delivery/v1"

[lifecycle]
terminal = "done"
non_delivery = "done"
reopen_design = "backlog"
reopen_plan = "plan"

[recovery]
design_rework = "backlog"
implementation_rework = "dev"
trip = "plan"
scope_pivot = "plan"

[[states]]
id = "backlog"
label = "Backlog"
onEnter = ["core.story.identity-recorded"]
action = []
onExit = ["core.story.description-complete"]

[[states]]
id = "refine"
label = "Refine"
onEnter = ["core.design.accepted-current"]
action = []
onExit = ["core.refine.complete"]

[[states]]
id = "ready-for-plan"
label = "Ready for Plan"
onEnter = ["core.refine.complete"]
action = []
onExit = ["core.plan.admission-ready"]

[[states]]
id = "plan"
label = "Plan"
onEnter = ["core.plan.admission-ready"]
action = []
childReadyState = "ready-for-plan"
onExit = ["core.epic.children-ready", "core.plan.pickup-basis-current"]

[[states]]
id = "dev"
label = "Dev"
onEnter = ["core.dev.binding-ready"]
action = []
onExit = ["core.dev.deliverable-registered"]

[[states]]
id = "test"
label = "Test"
onEnter = []
action = []
onExit = []

[[states]]
id = "review"
label = "Review"
onEnter = ["core.dev.review-candidate-current"]
action = []
onExit = ["core.closeout.complete"]

[[states]]
id = "done"
label = "Done"
onEnter = ["core.closeout.terminal-disposition-valid", "core.closeout.verify-merged-revision", "core.closeout.update-linked-pr", "core.closeout.verify-size", "core.closeout.verify-estimate", "core.closeout.update-actual", "core.closeout.update-actual-coverage", "core.closeout.update-disposition", "core.closeout.verify-agent-cost", "core.closeout.update-cost", "core.closeout.update-blocked", "core.closeout.verify-retrospective", "core.closeout.verify-signoff", "core.closeout.verify-child-housekeeping", "core.closeout.verify-readback"]
action = ["core.backlog.project"]
onExit = []

[[edges]]
from = "plan"
to = "dev"
prepare = ["core.dev.prepare-binding"]
operation = "core.attempt.begin-or-resume"

[[edges]]
from = "review"
to = "dev"
kind = "rework"
guards = ["core.review.rework-authorized"]
operation = "core.attempt.resume-for-rework"

[[edges]]
from = "review"
to = "done"
operation = "core.story.finalize-delivery"
"""
