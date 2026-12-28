---
schema: "aitm.story/v0"
id: 1289
title: "M07.1 · Reserve historical numbers and gaps"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1289"
parent: 1288
children: []
blocking: [1290]
created: "2026-12-19T06:44:16Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# M07.1 · Reserve historical numbers and gaps

Parent #1288 · P2 · Rank 10 · M · 4 agent-hours

Requires Parent admission. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Preserve historical #443, skip reserved numbers, remap to a different provider ID and retain history across replay.

**Implementation area** — models/identity.py and migration/inventory.py

## Acceptance

- [ ] Compute high water across excluded issues and PRs. Surface duplicate numbers and nonnumeric keys for explicit mapping.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
