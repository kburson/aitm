---
schema: "aitm.story/v0"
id: 1303
title: "M09.4 · Walk the owner through workflow and field choices"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1303"
parent: 1299
children: []
blocking: [1304]
created: "2026-12-19T06:45:21Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P3"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1302]
last-branch: "planning"
---

# M09.4 · Walk the owner through workflow and field choices

Parent #1299 · P3 · Rank 40 · M · 4 agent-hours

Requires #1302. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Compare four adoption scopes on a populated repository. Show a reversible hybrid mapping and invalidate approval after drift.

**Implementation area** — migration/mapping.py and cli/migrate.py

## Acceptance

- [ ] Persist proposed configuration edits, backlog edits, equivalences and deferrals in a preview only. Block unmapped active states.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
