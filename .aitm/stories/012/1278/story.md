---
schema: "aitm.story/v0"
id: 1278
title: "M05.4 · Issue a local epic and child through Core"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1278"
parent: 1274
children: []
blocking: [1279]
created: "2026-12-19T06:43:25Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1277]
last-branch: "planning"
---

# M05.4 · Issue a local epic and child through Core

Parent #1274 · P2 · Rank 40 · M · 4 agent-hours

Requires #1277. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Complete a local story into its parent then default with no network. Show the board through Core reads. Deny a hosted requirement without evidence.

**Implementation area** — providers/local.py and decompose.py

## Acceptance

- [ ] Persist local IDs and edges, resolve custom branch from another worktree and reject a stale issuer.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
