---
schema: "aitm.story/v0"
id: 1361
title: "Local 5 · Recheck evidence against current authorities at use"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1361"
parent: 1356
rank: 50
children: []
blocking: [1362]
created: "2026-12-20T00:33:35Z"
updated: "2026-12-20T00:34:50Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/013/1356/plan/implementation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1360]
last-branch: "planning"
---

# Local 5 · Recheck evidence against current authorities at use

Expose the local checks in Core and make the consumer refresh inputs before reporting evidence as current.

**Draft for owner review.** Backlog only. No implementation authorization. Parent #1356 · P2 · 4 preliminary agent-hours. Requires #1360.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

## Acceptance

- [ ] Read authorities directly twice. Hold drift, unavailable sources, inconsistent heads and rewritten ancestry. Permit stable unrelated descendants.
- [ ] Exercise stale data, replay, command substitution and changes around consumption. Preserve old evidence on hold.
- [ ] Expose advisory results and precise remediation. Never transition state, publish, merge or close.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.
