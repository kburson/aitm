---
schema: "aitm.story/v0"
id: 1307
title: "M10.2 · Capture the immutable adoption boundary"
kind: "story"
state: "backlog"
issue: "https://github.com/kburson/aitm/issues/1307"
parent: 1305
children: []
blocking: [1308]
created: "2026-12-19T06:45:41Z"
updated: "2026-12-19T06:48:46.117Z"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation"}
priority: "P3"
origin: ".aitm/stories/000/1/plan/2026-12-19-1-installation.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
blocked-by: [1306]
last-branch: "planning"
---

# M10.2 · Capture the immutable adoption boundary

Parent #1305 · P3 · Rank 20 · M · 4 agent-hours

Requires #1306. All new delivery waits for #1243 closeout and the next-wave decision.

**MVP outcome** — Import a closed issue and active PR twice. Preserve dates and blanks. Accept a valid prior review and block a stale approval.

**Implementation area** — models/evidence.py and reducers/lifecycle.py

## Acceptance

- [ ] Record original state, dates, release, policy and provenance classes. Reject fabricated transitions and later attempts to backdate gaps.
- [ ] Demonstrate success and refusal with focused regression tests. Verify replay or recovery for durable changes.
- [ ] Update operator guidance, pass required CI and independent review, and retain delivery and effort evidence.

Re-estimate at pickup. Split before exceeding four agent-hours.

[Specification](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/design/2026-12-19-1-installation-design.md) · [Implementation plan](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-installation.md) · [Delivery index](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-19-1-delivery-index.md)

Roadmap documents accepted by Claude Opus 5.5. Backlog only. No pickup or live change approved.
