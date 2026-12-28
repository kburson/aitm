---
schema: "aitm.story/v0"
id: 1262
title: "M03.2 · Verify private release bundles before extraction"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1262"
parent: 1260
children: []
blocking: [1263]
created: "2026-12-19T06:42:12Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1261]
last-branch: "planning"
---

# M03.2 · Verify private release bundles before extraction

Parent #1260 · P2 · Rank 20 · M · 4 agent-hours

Requires #1261. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Run two worktrees and a second project on two builds. Reject an untrusted artifact and leave both pins intact.

**Implementation area** — releases/verify.py

## Acceptance

- [ ] Check pinned publisher via an established verifier and independently enrolled trust, component compatibility, hashes and platform. Reject bad signatures, path escapes or missing viewer assets.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
