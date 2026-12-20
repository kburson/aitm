---
schema: "aitm.story/v0"
id: 1362
title: "Local 6 · Rehearse the installed workflow on #1239 and hand off"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1362"
parent: 1356
rank: 60
children: []
blocking: []
created: "2026-12-20T00:33:36Z"
updated: "2026-12-20T00:34:50Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/013/1356/plan/implementation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1361]
last-branch: "planning"
---

# Local 6 · Rehearse the installed workflow on #1239 and hand off

Prove a fresh operator can use the private installation against #1239 while preserving the backlog and history.

**Draft for owner review.** Backlog only. No implementation authorization. Parent #1356 · P2 · 4 preliminary agent-hours. Requires #1361.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

## Acceptance

- [ ] Qualify the reviewed private artifact and run read-only checks from a fresh session. Prove one attachment, safe replay and recovery on copies.
- [ ] Compare before and after GitHub, Project 24 and planning evidence for #1, #1239 and #1240. Prove no duplicate lifecycle, lost history or changed refs.
- [ ] Record limitations, teardown and the handoff to the existing export contract, independent review and integration process. Leave #1239 open.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.
