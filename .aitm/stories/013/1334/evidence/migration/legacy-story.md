---
schema: "aitm.story/v0"
id: 1334
title: "M14.3 · Record actual participation and model usage"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1334"
parent: 1331
children: []
blocking: [1335]
created: "2026-12-19T06:47:48Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P3"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1333]
last-branch: "planning"
---

# M14.3 · Record actual participation and model usage

Parent #1331 · P3 · Rank 30 · M · 4 agent-hours

Requires #1333. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Use one provider alone, introduce another through conversation, request a review and replay an unattended tie without weakening XPR.

**Implementation area** — models/evidence.py and usage.py

## Acceptance

- [ ] Separate harness, model provider, model and role per engagement. Record costs and preserve unknowns and receipts. Deduplicate resumed observations.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
