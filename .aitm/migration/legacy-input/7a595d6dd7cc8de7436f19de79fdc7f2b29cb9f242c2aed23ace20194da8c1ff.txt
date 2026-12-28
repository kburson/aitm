---
schema: "aitm.story/v0"
id: 1296
title: "M08.3 · Isolate project browser sessions"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1296"
parent: 1293
children: []
blocking: [1297]
created: "2026-12-19T06:44:49Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1295]
last-branch: "planning"
---

# M08.3 · Isolate project browser sessions

Parent #1293 · P2 · Rank 30 · M · 4 agent-hours

Requires #1295. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Serve two simultaneous release-specific local viewers. Ask about a filtered result and verify the agent sees the identical snapshot without any credentials.

**Implementation area** — Viewer/src/aitm_viewer/server.py

## Acceptance

- [ ] Bind loopback and scoped sessions. Reject cross-origin, cross-project and write requests. Refuse arbitrary paths and credential material. Test that browser access is limited to the Core snapshot with no filesystem access or exposed credentials. Close stale sessions safely.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
