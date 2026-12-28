---
schema: "aitm.story/v0"
id: 1332
title: "M14.1 · Resolve private preferences without altering policy"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1332"
parent: 1331
children: []
blocking: [1333]
created: "2026-12-19T06:47:39Z"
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

# M14.1 · Resolve private preferences without altering policy

Parent #1331 · P3 · Rank 10 · S · 3 agent-hours

Requires Parent admission. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Use one provider alone, introduce another through conversation, request a review and replay an unattended tie without weakening XPR.

**Implementation area** — new collaboration/preferences.py

## Acceptance

- [ ] Merge machine defaults with sparse M03 repository-registration overrides outside Git. Reject role presets, credentials and governance overrides.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
