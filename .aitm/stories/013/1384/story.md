---
schema: "aitm.story/v0"
id: 1384
kind: "story"
issue: "https://github.com/kburson/aitm/issues/1384"
created: "2026-12-21T07:20:54Z"
last-branch: "planning"
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
title: "Bind measurement fields and publication authority"
state: "backlog"
parent: 1380
rank: 10
children: []
blocked-by: [1199, 1313]
updated: "2026-12-21T07:22:12Z"
estimate: {"agent-hours": 3.5, "size": "M", "scope": "preliminary implementation"}
blocking: [1385, 1387]
---

# Bind measurement fields and publication authority

Parent #1380 · Rank 10 within parent · 3.5 estimated agent-hours · P2

Direct prerequisites — #1199, #1313. Parent admission also applies.

## Acceptance criteria

- [ ] Recheck #1208 against the installed provider. Require unique field IDs, types, scope, currency, authority, latest sealed report, unchanged Estimate and Estimate basis, Metrics state, Report revision and value, basis and coverage for Actual, Agent Effort and Cost.
- [ ] Project 24 currently exposes four of thirteen fields. Produce a no-write comparison and refusal for missing mapping, conflicting ownership or ambiguous migration. Only enroll explicitly authorized fresh records. Preserve historical gaps.
- [ ] Confirm the owner-approved live target can meet the controlled publication contract before admitting #1385. If Project 24 cannot, hold for a reviewed target or contract decision. Never substitute a fixture or silently switch board.

No activation or release grant. Recheck scope, authorization, estimate, validation and dependencies in an independently accepted item-specific plan before implementation.

[Reviewed product order and acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md)
