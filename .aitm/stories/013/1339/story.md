---
schema: "aitm.story/v0"
id: 1339
title: "M15.1 · Inventory an explicit upgrade set"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1339"
parent: 1338
children: []
blocking: [1340]
created: "2026-12-19T06:48:12Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 3, "size": "S", "scope": "preliminary implementation"}
priority: "P3"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: []
last-branch: "planning"
---

# M15.1 · Inventory an explicit upgrade set

Parent #1338 · P3 · Rank 10 · S · 3 agent-hours

Requires Parent admission. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Upgrade one of two projects sharing binaries. Interrupt a group upgrade, then resume only authorized outstanding projects.

**Implementation area** — releases/manifest.py and cli/doctor.py

## Acceptance

- [ ] Deduplicate worktrees by M03 registration ID. No machine-global floating release. Exclude unspecified repositories, detect unavailable versions and preserve independent pins.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
