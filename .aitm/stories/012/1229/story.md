---
schema: "aitm.story/v0"
id: 1229
title: "[#264 D2] Project dependencies against shared conformance fixtures"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1229"
parent: 264
children: []
blocking: [1230, 1231]
created: "2026-12-17T15:19:52Z"
updated: "2026-12-17T15:21:57.373Z"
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
