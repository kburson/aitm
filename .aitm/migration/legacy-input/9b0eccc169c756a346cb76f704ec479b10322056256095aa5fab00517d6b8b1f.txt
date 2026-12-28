---
schema: "aitm.story/v0"
id: 1317
title: "M11.4 · Adopt validated external changes into planning"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1317"
parent: 1313
children: []
blocking: [1318]
created: "2026-12-19T06:46:29Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P3"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1316]
last-branch: "planning"
---

# M11.4 · Adopt validated external changes into planning

Parent #1313 · P3 · Rank 40 · M · 4 agent-hours

Requires #1316. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Disconnect and reconnect a project without changing AITM IDs. Detect an external edit and demonstrate both approved resolutions.

**Implementation area** — cli/sync.py and store/publication.py

## Acceptance

- [ ] Publish only eligible authorized changes. Reject a manual Done or cost edit as delivery or accounting proof.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
