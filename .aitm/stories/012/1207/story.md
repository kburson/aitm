---
schema: "aitm.story/v0"
id: 1207
title: "[Metrics 08] Reconcile delivery metrics at close and after recovery"
kind: "story"
state: "done"
linked-pr: "https://github.com/kburson/aitm/pull/1223"
issue: "https://github.com/kburson/aitm/issues/1207"
parent: 1199
children: []
blocking: [1208, 1209, 1211]
blocked-by: [1204, 1205, 1206]
created: "2026-12-16T03:03:47Z"
updated: "2026-12-16T21:20:31.234Z"
last-branch: "planning"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation effort"}
priority: "P2"
origin: ".aitm/stories/011/1199/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Metrics 08] Reconcile delivery metrics at close and after recovery

[GitHub issue #1207](https://github.com/kburson/aitm/issues/1207) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1223](https://github.com/kburson/aitm/pull/1223) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Integrate the capture and reconciliation steps with closeout. Surface missing evidence while it can still be recovered and avoid circular timing around the final response.

Parent #1199 · Done · P2 · M · Preliminary estimate of 4 implementation agent-hours.

**Blocked by** #1204, #1205, #1206

## Acceptance criteria

- [x] Check expected assignments, releases, reviews, usage and validations before close. Record a pending terminal boundary until the final acknowledgment arrives. Seal the report once and replay safely after interruption.
- [x] Require an explicit reconciliation disposition for each metric. Distinguish delivery status from measurement completeness. Explain missing evidence, owner and recovery route without manufacturing hours or dollars.
- [x] Test post-merge reruns after issue closure, absent terminal acknowledgment, unresolved child effort, a missing price and a corrected receipt. Preserve historical versions and prevent duplicate board writes.

## Verification and handoff

Provide a closeout receipt and an operator recovery procedure that verifies source and readback independently.

At pickup, review the scope, estimate, execution strategy and file ownership. Start with isolated unit tests and controlled clocks or provider fakes. Use integration tests only at external API boundaries. Retain sanitized evidence and document any missing coverage.
