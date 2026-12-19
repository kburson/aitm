---
schema: "aitm.story/v0"
id: 1288
title: "[Epic] M07 · Keep permanent story IDs across providers"
kind: "epic"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1288"
parent: 1
rank: 390
children: [1289, 1290, 1291, 1292]
blocking: [1299]
created: "2026-12-19T06:44:12Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 16, "size": "Epic", "scope": "sum of children"}
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1274]
last-branch: "planning"
---

# [Epic] M07 · Keep permanent story IDs across providers

Parent #1 · P2 · Rank 390 · Epic · 16 agent-hours

Requires #1274. All new delivery waits for #1243 closeout and the next-wave decision.

## Release acceptance

- [ ] Preserve historical #443, skip reserved numbers, remap to a different provider ID and retain history across replay.
- [ ] Deliver all 4 child stories and verify the installed release outside the checkout.
- [ ] Prove recovery and retain the private evidence package required by the plan.

## Ordered scope

- M07.1 · Reserve historical numbers and gaps (4h)
- M07.2 · Allocate permanent IDs at the authoritative tip (4h)
- M07.3 · Maintain scoped external identity history (4h)
- M07.4 · Resolve relationships and metrics by internal ID (4h)

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.

## Child issues

- [#1289](https://github.com/kburson/aitm/issues/1289) · M07.1 · Reserve historical numbers and gaps
- [#1290](https://github.com/kburson/aitm/issues/1290) · M07.2 · Allocate permanent IDs at the authoritative tip
- [#1291](https://github.com/kburson/aitm/issues/1291) · M07.3 · Maintain scoped external identity history
- [#1292](https://github.com/kburson/aitm/issues/1292) · M07.4 · Resolve relationships and metrics by internal ID
