---
schema: "aitm.story/v0"
id: 1287
title: "M06.5 · Certify all readers before releasing the fence"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1287"
parent: 1282
children: []
blocking: []
created: "2026-12-19T06:44:07Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P2"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1286]
last-branch: "planning"
---

# M06.5 · Certify all readers before releasing the fence

Parent #1282 · P2 · Rank 50 · M · 4 agent-hours

Requires #1286. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Read the same old evidence before and after conversion. Interrupt between refs and show write refusal until verified recovery.

**Implementation area** — cli/doctor.py and tools/qualification

## Acceptance

- [ ] Replay old and new records through Core, hooks, viewer export and board tools. Prove mismatch holds and authorized forward repair.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
