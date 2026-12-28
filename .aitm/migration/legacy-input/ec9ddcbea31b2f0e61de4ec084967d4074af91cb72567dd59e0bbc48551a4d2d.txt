---
schema: "aitm.story/v0"
id: 1292
title: "M07.4 · Resolve relationships and metrics by internal ID"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1292"
parent: 1288
children: []
blocking: []
created: "2026-12-19T06:44:30Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1291]
last-branch: "planning"
---

# M07.4 · Resolve relationships and metrics by internal ID

Parent #1288 · P2 · Rank 40 · M · 4 agent-hours

Requires #1291. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Preserve historical #443, skip reserved numbers, remap to a different provider ID and retain history across replay.

**Implementation area** — relationships.py, metrics and cli/stories.py

## Acceptance

- [ ] Keep links and aggregates stable through detachment. Display divergent references and reject ambiguous lookups.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
