---
schema: "aitm.story/v0"
id: 1230
title: "[#264 D3–D4] Deliver and qualify the private static dependency bundle"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1230"
parent: 264
children: [1231, 1232]
blocking: []
created: "2026-12-17T15:19:53Z"
updated: "2026-12-17T15:21:57.373Z"
estimate: {"agent-hours": 6.25, "size": "L", "scope": "inclusive shared batch"}
priority: "P3"
origin: ".aitm/stories/002/264/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1229]
last-branch: "planning"
---

# [#264 D3–D4] Deliver and qualify the private static dependency bundle

Parent #264 · Shared batch · P3 · 6.25 estimated implementation agent-hours inclusive of both children. Depends on #1229.

## Acceptance

Deliver the renderer and its static qualification in one workstream. Preserve D3 then D4 order. Record effort once at this scope and leave unsupported child allocations unknown. No hosted or attachment publication.

Use the [accepted #264 design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/design/dependency-maps.md) and [implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/dependency-maps-implementation-plan.md) section D3–D4. Record pickup review, tests, exact candidate CI, independent review and trunk delivery. Use the private receipt inbox under #1210. Preserve gaps in timing and cost. No hosting, release or production migration.
