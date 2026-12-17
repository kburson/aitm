---
schema: "aitm.story/v0"
id: 1232
title: "[#264 D4] Replay historical dependency maps and document use"
kind: "story"
state: "develop"
issue: "https://github.com/kburson/aitm/issues/1232"
parent: 1230
children: []
blocking: []
created: "2026-12-17T15:19:55Z"
updated: "2026-12-17T17:19:29.688Z"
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
