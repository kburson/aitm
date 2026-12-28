---
schema: "aitm.story/v0"
id: 1232
title: "[#264 D4] Replay historical dependency maps and document use"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1232"
parent: 1230
children: []
blocking: []
created: "2026-12-17T15:19:55Z"
updated: "2026-12-17T18:01:04.043Z"
estimate: {"agent-hours": 2.5, "size": "M", "scope": "implementation"}
priority: "P3"
origin: ".aitm/stories/002/264/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1231]
last-branch: "planning"
---

# [#264 D4] Replay historical dependency maps and document use

Parent #1230 · Shared batch component · P3 · 2.5 estimated implementation agent-hours. Depends on #1231.

## Acceptance

Run the full dashboard suite and both #133 historical pins with Graphviz. Verify 41 children, 64 declarations, 55 displayed internal arrows, nine witnesses, the separate gate and the #142 transition. Document the private CLI and attachment controls.

Use the [accepted #264 design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/design/dependency-maps.md) and [implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/dependency-maps-implementation-plan.md) section D4. Record pickup review, tests, exact candidate CI, independent review and trunk delivery. Use the private receipt inbox under #1210. Preserve gaps in timing and cost. No hosting, release or production migration.

## Delivery and signoff · 2026-12-17

[Linked PR #1236](https://github.com/kburson/aitm/pull/1236) merged to trunk at 34bfe4994817853fdcf930a6446b506b505dee48. [Shared checklist, review and explicit replay](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1230/plan/delivery-checklist.md). D4 at 365fd5c5c consumed D3. Both #133 pins preserved 55 internal arrows and nine witnesses while #142 changed state. Keep opt-in replay separate from default-suite skips. The coordinator verified the reviewed tree, 29 successful checks and the final independent CLI PASS. The hosted runner executed all eight CLI tests and the private explicit replay passed 168 tests and 121 subtests.

## Agent Cost

| Scope | Cached input | New input | Output | Effort | Billed |
|---|---|---|---|---|---|
| Shared component | Unknown | Unknown | Unknown | Unknown | Unknown |

The shared batch has one pickup and acknowledgement. Both components use the same worktree, integration, CI and reviews. No independently attributable child receipt was enrolled. Verified child Actual, effort and price are unavailable. Use [#1230 delivery evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1230/retro/delivery.md) once. Enroll distinct assignments and endpoints before pickup if child-level measures are needed.

## Project 24 delivery review

**Actual 0.8075 h** · Partial · Status reconstruction · delivery review only.

Calculation `round(2907 seconds / 3600, 4) = 0.8075 h`. Project 24 Planning at 2026-12-17T17:12:33Z through GitHub closure at 2026-12-17T18:01:00Z. Includes CI, review, pauses and time awaiting closure. Individual owner-only waits could not be isolated. Use only for delivery review. Continuous enrollment and a separate acknowledged endpoint are required for verified delivery. Exclude from estimator training. This overlapping status window is a proxy only. Shared effort, verified child Actual and individual cost remain unallocated. Never add it to #1230 or the epic.
