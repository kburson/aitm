---
schema: "aitm.story/v0"
id: 1205
title: "[Metrics 06] Attribute shared review, integration and validation once"
kind: "story"
state: "done"
linked-pr: "https://github.com/kburson/aitm/pull/1221"
issue: "https://github.com/kburson/aitm/issues/1205"
parent: 1199
children: []
blocking: [1207]
blocked-by: [1201, 1203]
created: "2026-12-16T03:03:45Z"
updated: "2026-12-16T18:41:08.493Z"
last-branch: "planning"
estimate: {"agent-hours": 3.5, "size": "S", "scope": "preliminary implementation effort"}
priority: "P2"
origin: ".aitm/stories/011/1199/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Metrics 06] Attribute shared review, integration and validation once

[GitHub issue #1205](https://github.com/kburson/aitm/issues/1205) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1221](https://github.com/kburson/aitm/pull/1221) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Represent work spanning multiple children without multiplying its time or cost. Give each shared activity a durable identity, scope and accountable owner.

Parent #1199 · Done · P2 · S · Preliminary estimate of 3.5 implementation agent-hours.

**Blocked by** #1201, #1203

## Acceptance criteria

- [x] Keep shared orchestration and cross-story changes at the narrowest supported common scope. Retain child references without charging them again. Require evidence for any explicit split and conserve the original total.
- [x] Separate hosted CI elapsed time, reviewer engagement and coordinator activity. Distinguish a genuine rerun from a duplicate receipt. Never derive child shares from estimates or equal division.
- [x] Prove an aggregate PR with six children, one reviewer and a CI retry counts review once, counts distinct new work and excludes unattended CI from effort. Exercise nested epics and late evidence.

## Verification and handoff

Provide direct, descendant and inclusive reconciliation with a duplicate rejection trace.

At pickup, review the scope, estimate, execution strategy and file ownership. Start with isolated unit tests and controlled clocks or provider fakes. Use integration tests only at external API boundaries. Retain sanitized evidence and document any missing coverage.
