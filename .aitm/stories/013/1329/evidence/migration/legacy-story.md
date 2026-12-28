---
schema: "aitm.story/v0"
id: 1329
title: "M13.4 · Resume incremental validation across competing changes"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1329"
parent: 1325
children: []
blocking: [1330]
created: "2026-12-19T06:47:24Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P3"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1328]
last-branch: "planning"
---

# M13.4 · Resume incremental validation across competing changes

Parent #1325 · P3 · Rank 40 · M · 4 agent-hours

Requires #1328. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Exercise a changed runner during Dev, a removed state and two successive policy changes. Carry forward unrelated proof and explain every hold.

**Implementation area** — store/gate.py and store/reconcile.py

## Acceptance

- [ ] Recheck before advancement, invalidate stale approvals and checkpoints on a second adoption or revert. Race an active writer and restart safely.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
