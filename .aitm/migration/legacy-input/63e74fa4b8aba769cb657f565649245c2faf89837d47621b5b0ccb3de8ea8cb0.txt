---
schema: "aitm.story/v0"
id: 1324
title: "M12.5 · Present an impact report before adoption"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1324"
parent: 1319
children: []
blocking: []
created: "2026-12-19T06:47:01Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P3"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1323]
last-branch: "planning"
---

# M12.5 · Present an impact report before adoption

Parent #1319 · P3 · Rank 50 · M · 4 agent-hours

Requires #1323. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Compare a label change, a changed guard and a revert. Show exactly which stories need attention without rewriting their histories.

**Implementation area** — cli/setup.py and migration/inventory.py

## Acceptance

- [ ] List records, reasons, work estimates and recovery per change. Reject stale previews. Allow proven compatible adoption only and fence unresolved work.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
