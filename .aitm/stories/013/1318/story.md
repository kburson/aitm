---
schema: "aitm.story/v0"
id: 1318
title: "M11.5 · Detach and rebind without losing mappings"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1318"
parent: 1313
children: []
blocking: []
created: "2026-12-19T06:46:34Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P3"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1317]
last-branch: "planning"
---

# M11.5 · Detach and rebind without losing mappings

Parent #1313 · P3 · Rank 50 · M · 4 agent-hours

Requires #1317. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Disconnect and reconnect a project without changing AITM IDs. Detect an external edit and demonstrate both approved resolutions.

**Implementation area** — GH/adoption.py and tools/qualification

## Acceptance

- [ ] Quiesce pending writes, retain old references, operate locally then bind a new target. Refuse replay against the former account.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
