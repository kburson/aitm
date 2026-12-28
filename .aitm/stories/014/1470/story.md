---
schema: "aitm.story/v0"
id: 1470
title: "[Defect] Repair #1458 story format and recover missing delivery data"
kind: "defect"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1470"
parent: null
rank: null
priority: "P0"
children: []
blocking: []
created: "2026-12-27T21:43:28Z"
estimate: {"agent-hours": null, "size": null}
files: {"draft": null, "events": "events.jsonl", "design": ["design/design.md", "design/association-design.md"], "plan": ["plan/plan.md", "plan/results.md", "plan/direct-review.md", "plan/association-plan.md", "plan/association-results.md", "plan/association/direct-review.md"], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
updated: "2026-12-27T21:43:28Z"
---

# [Defect] Repair #1458 story format and recover missing delivery data

## Problem

The legacy record for #1458 (Activate the installation) needs reconciliation with the installed AITM version. In a disconnected migration, the accepted plan lacked a current source binding. Rebinding and reviewing the unchanged plan on the copy let both Plan checks pass. The migrated story still had no delivery target. Promotion stopped with `qualified-transition-preparation-unavailable` and the story remained in Plan.

## Expected result

The installed workflow can read the corrected #1458 record, validate its real planning evidence and distinguish missing story data from an unavailable preparation service.

## Acceptance criteria

- [ ] Compare #1458 before and after migration with the current schema and authoritative planning, source and merged PR evidence. Identify each structural or data discrepancy and its source.
- [ ] Correct only demonstrated defects in #1458. Restore required values from verified evidence, including the source binding and any applicable delivery target. Report unavailable values explicitly. Never copy fixture identifiers into production.
- [ ] Preserve identity, parent #1455, dependencies, history, valid reviews, links to #1464, #1466 and #1467, and current state. Renew affected reviews.
- [ ] On a disconnected copy, repeat validation and the configured Plan checks. Show the before/after diff, prove a second pass requires no further repair and record the actual preparation result. Distinguish any remaining runtime failure from a data defect.

## Boundaries

No general Story Doctor implementation, dispatcher, workflow bypass or production activation. A passing format check does not close #1458.

## Local evidence

[Design](design/design.md) · [Plan](plan/plan.md) · [Offline repair and remaining limits](plan/results.md) · [Independent reviews](plan/direct-review.md)

The description correction is verified offline. The follow-up below addresses the earlier parent and target limits on a separate copy.

## Parent plan and delivery target · 28 December 2026

[Design](design/association-design.md) · [Plan](plan/association-plan.md) · [Verified results](plan/association-results.md) · [Reviews and effort](plan/association/direct-review.md) · [Reapplication](plan/association/procedure.md)

On a fresh disconnected installation, Core accepted the parent plan explicitly assigning #1458 to section 30 of #1455 and verified the unmanaged code target at refs/heads/trunk. The repeat produced no duplicate. Original manual issuance remains intact. No JIT credit or live delivery is claimed. The imported plan still requires current source qualification. #1458 remains paused until #1470 is delivered.
