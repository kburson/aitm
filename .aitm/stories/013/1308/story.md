---
schema: "aitm.story/v0"
id: 1308
title: "M10.3 · Import historical closure without reopening"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1308"
parent: 1305
children: []
blocking: [1309]
created: "2026-12-19T06:45:46Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P3"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1307]
last-branch: "planning"
---

# M10.3 · Import historical closure without reopening

Parent #1305 · P3 · Rank 30 · M · 4 agent-hours

Requires #1307. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Import a closed issue and active PR twice. Preserve dates and blanks. Accept a valid prior review and block a stale approval.

**Implementation area** — migration/kinds.py and migration/apply.py

## Acceptance

- [ ] Preserve original status, references, dates and dispositions without native claims. Report unknown dates and avoid retrospective enforcement.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
