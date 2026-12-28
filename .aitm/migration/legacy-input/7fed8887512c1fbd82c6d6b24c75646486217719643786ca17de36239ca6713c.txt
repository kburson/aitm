---
schema: "aitm.story/v0"
id: 1340
title: "M15.2 · Compare release compatibility per repository"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1340"
parent: 1338
children: []
blocking: [1341]
created: "2026-12-19T06:48:16Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P3"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1339]
last-branch: "planning"
---

# M15.2 · Compare release compatibility per repository

Parent #1338 · P3 · Rank 20 · M · 4 agent-hours

Requires #1339. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Upgrade one of two projects sharing binaries. Interrupt a group upgrade, then resume only authorized outstanding projects.

**Implementation area** — releases/compatibility.py and config_impact.py

## Acceptance

- [ ] Report defaults, custom extensions, schemas, pending stories and recovery cost. Block incompatible downgrades and unknown dependency changes.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
