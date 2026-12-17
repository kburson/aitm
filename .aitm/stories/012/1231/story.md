---
schema: "aitm.story/v0"
id: 1231
title: "[#264 D3] Render an atomic private dependency bundle"
kind: "story"
state: "develop"
issue: "https://github.com/kburson/aitm/issues/1231"
parent: 1230
children: []
blocking: [1232]
created: "2026-12-17T15:19:54Z"
updated: "2026-12-17T17:16:47.968Z"
estimate: {"agent-hours": 3.75, "size": "M", "scope": "implementation"}
priority: "P3"
origin: ".aitm/stories/002/264/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1229]
last-branch: "planning"
---

# [#264 D3] Render an atomic private dependency bundle

Parent #1230 · Shared batch component · P3 · 3.75 estimated implementation agent-hours. Depends on #1229.

## Acceptance

Implement the CLI, Mermaid, SVG and audit from the same sorted projection. Verify deterministic Markdown, restricted output, atomic staging and safe failure against an occupied destination.

Use the [accepted #264 design](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/design/dependency-maps.md) and [implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/002/264/plan/dependency-maps-implementation-plan.md) section D3. Record pickup review, tests, exact candidate CI, independent review and trunk delivery. Use the private receipt inbox under #1210. Preserve gaps in timing and cost. No hosting, release or production migration.
