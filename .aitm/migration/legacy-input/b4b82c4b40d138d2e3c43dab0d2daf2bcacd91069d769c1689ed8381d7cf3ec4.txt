---
schema: "aitm.story/v0"
id: 1229
title: "[#264 D2] Project dependencies against shared conformance fixtures"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/1229"
parent: 264
children: []
blocking: [1230, 1231]
created: "2026-12-17T15:19:52Z"
updated: "2026-12-17T17:07:28.689Z"
estimate: {"agent-hours": 3.75, "size": "M", "scope": "implementation"}
priority: "P3"
origin: ".aitm/stories/002/264/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1228]
last-branch: "planning"
---

# [#264 D2] Project dependencies against shared conformance fixtures

Parent #264 · Parallel isolated workers with an explicit fixture handoff · P3 · 3.75 estimated implementation agent-hours. Depends on #1228.

## Acceptance

Build the pinned Git fixture loader and shared JSON cases separately from the Python graph projection. Integrate only after the fixture handoff. Verify containment, restricted visibility, cycles, partial coverage, gate edges, shortest witnesses and reverse disagreements.

Use the [accepted #264 design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/design/dependency-maps.md) and [implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/dependency-maps-implementation-plan.md) section D2. Record pickup review, tests, exact candidate CI, independent review and trunk delivery. Use the private receipt inbox under #1210. Preserve gaps in timing and cost. No hosting, release or production migration.

## Delivery and signoff · 2026-12-17

[Linked PR #1235](https://github.com/kburson/aitm/pull/1235) delivered 21167fcd578692837d824955d9a6416aa4e437c9 to trunk f76fd880abd40c78d2d44adda5f54e334744d333. Both workers and coordinator verified the delivered tree. [Checklist and CI](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1229/plan/delivery-checklist.md). Manual delivery, independent Claude CLI PASS and nine successful post-merge workflows. A wheel job had a stale status with a final successful conclusion. Both observers verified all steps and the completed parent workflow.

The fixture and projection agents worked concurrently in isolated worktrees. The implementer checked fixture commit a193e2925 before joining it with 0c42a050e at 5b79b9d76. The agreed contract passed immediately. The coordinator confirmed 159 dashboard tests and 119 subtests including 16 shared cases, Ruff clean, both historical projection counts and the authorized private #1199 pilot. Keep the numeric witness ordering and test cases where one shortcut would hide another. D3 should document conservative directional coverage and cycle scope.

### Private receipt

The pilot was pending approval for 201,789 ms with continuous work in flight. No user-only deduction. Approval to delivery was 1,845,193 ms. Repeated private board and viewer readback matched all 27 comparisons. Cumulative effort = 288230 + 126858 + 164572 + 241586 = 821246 agent-ms (0.228124 agent-hours). Engaged wall = union of intervals = 624888 ms. Additive overlap = 196358 agent-ms. This does not establish time saved. Unclassified assignment time includes the workers awaiting signoff. Private qualification only, production metrics unchanged.

## Agent Cost

Observed generation intervals summed per actor. Cache writes are supplemental. Add cached input, new input and output once. No invoice or complete price record was available. Independent observation and post-receipt administration are outside the delivery roster.

### run1229a

Pickup 1797525147031 and acknowledgement 1797527211751 in Unix milliseconds. Actual = (acknowledgement − pickup − user-only delay 0) / 3,600,000 = 0.573533 h. CI 854000 ms and review 242468 ms are included. Report digest `3acb335ea6aa3418e1f092a032fa78fc822dda3bfdfe8a0ac1feb6599d296283`.

engaged_wall 624888 · overlap 196358 · idle 0 · unclassified 4770820

| Actor | Calls | Observed ms | Cached input | New input | Cache writes | Output | Billed USD |
|---|---:|---:|---:|---:|---:|---:|---|
| coordinator | 72 | 288230 | 5889480 | 32615 | 0 | 7585 | unknown |
| fixtures | 16 | 126858 | 541659 | 24918 | 0 | 4726 | unknown |
| implementer | 24 | 164572 | 879538 | 32911 | 0 | 5724 | unknown |
| reviewer | 1 | 241586 | 658 | 60701 | 60699 | 33421 | unknown |

Claude CLI reported USD 0.5770758 for review-21167fcd5786 . Billing remains unverified.

## Project 24 delivery review

**Actual 0.5735 h** · Private receipt · delivery review only.

Calculation `round((1797527211751 − 1797525147031) / 3600000, 4) = 0.5735 h`. Private receipt acknowledgement minus pickup in Unix milliseconds. No parked or owner-only deduction. See the [signed reconciliation](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1210/plan/live.md). Manual delivery-review entry only.
