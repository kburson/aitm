---
schema: "aitm.story/v0"
id: 1343
title: "M15.5 · Report and resume partial group upgrades"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1343"
parent: 1338
children: []
blocking: []
created: "2026-12-19T06:48:32Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P3"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1342]
last-branch: "planning"
---

# M15.5 · Report and resume partial group upgrades

Parent #1338 · P3 · Rank 50 · M · 4 agent-hours

Requires #1342. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Upgrade one of two projects sharing binaries. Interrupt a group upgrade, then resume only authorized outstanding projects.

**Implementation area** — releases/upgrade.py and tools/qualification

## Acceptance

- [ ] Record verified outcomes per project. Simulate failure after one publication. Recheck before resumption, preserve working versions and avoid duplicate changes.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
