---
schema: "aitm.story/v0"
id: 1298
title: "M08.5 · Share filtered snapshot context with the agent"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1298"
parent: 1293
children: []
blocking: []
created: "2026-12-19T06:44:58Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1297]
last-branch: "planning"
---

# M08.5 · Share filtered snapshot context with the agent

Parent #1293 · P2 · Rank 50 · M · 4 agent-hours

Requires #1297. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Serve two simultaneous release-specific local viewers. Ask about a filtered result and verify the agent sees the identical snapshot without any credentials.

**Implementation area** — Viewer/web/src/app.ts and viewer server

## Acceptance

- [ ] Expose authorized filter, selection and revision through Core. Show stale or partial coverage and reject mismatched sessions.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
