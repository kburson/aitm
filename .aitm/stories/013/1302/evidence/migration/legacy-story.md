---
schema: "aitm.story/v0"
id: 1302
title: "M09.3 · Compare history scopes and identity risks"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1302"
parent: 1299
children: []
blocking: [1303]
created: "2026-12-19T06:45:17Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 3, "size": "S", "scope": "preliminary implementation"}
priority: "P3"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1301]
last-branch: "planning"
---

# M09.3 · Compare history scopes and identity risks

Parent #1299 · P3 · Rank 30 · S · 3 agent-hours

Requires #1301. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Compare four adoption scopes on a populated repository. Show a reversible hybrid mapping and invalidate approval after drift.

**Implementation area** — migration/scope.py

## Acceptance

- [ ] Preview fresh, active, selected and complete counts with dependencies and exclusions. Detect dangling parents and reserved collisions.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
