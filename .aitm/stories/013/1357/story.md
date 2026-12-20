---
schema: "aitm.story/v0"
id: 1357
title: "Local 1 · Identify the private build and read current project inputs"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1357"
parent: 1356
rank: 10
children: []
blocking: [1358]
created: "2026-12-20T00:33:33Z"
updated: "2026-12-20T00:34:50Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/013/1356/plan/implementation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# Local 1 · Identify the private build and read current project inputs

Let a fresh session identify the intended installed build and collect current facts through a read-only session.

**Draft for owner review.** Backlog only. No implementation authorization. Parent #1356 · P2 · 4 preliminary agent-hours.

[Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/013/1356/plan/implementation.md) · [Target #1239](https://github.com/kburson/aitm/issues/1239)

## Acceptance

- [ ] Check artifact provenance and executable identity, repository, policy and explicit source and planning refs. Refuse stale PATH, mismatched origin or missing objects.
- [ ] Read issue, repository, parent, board and dependency facts through a bounded authorized session. Fail closed on incomplete data.
- [ ] Prove that no activation, initialization, provider mutation or credential persistence occurs.

No migration, duplicate identity, hosted activation, multi-customer rollout or changes to #1239's acceptance criteria.
