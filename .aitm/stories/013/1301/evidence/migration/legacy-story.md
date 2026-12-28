---
schema: "aitm.story/v0"
id: 1301
title: "M09.2 · Inventory authorized GitHub history without mutation"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1301"
parent: 1299
children: []
blocking: [1302]
created: "2026-12-19T06:45:12Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P3"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1300]
last-branch: "planning"
---

# M09.2 · Inventory authorized GitHub history without mutation

Parent #1299 · P3 · Rank 20 · M · 4 agent-hours

Requires #1300. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Compare four adoption scopes on a populated repository. Show a reversible hybrid mapping and invalidate approval after drift.

**Implementation area** — GH/backlog.py and GH/project.py

## Acceptance

- [ ] Page issues, PRs, fields, links and closure reasons. Handle denied pages and partial snapshots without false completeness.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
