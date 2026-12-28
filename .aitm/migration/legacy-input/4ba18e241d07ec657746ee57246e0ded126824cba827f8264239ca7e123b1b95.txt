---
schema: "aitm.story/v0"
id: 1206
title: "[Metrics 07] Reconcile agent usage, pricing and billed cost by assignment"
kind: "story"
state: "done"
linked-pr: "https://github.com/kburson/aitm/pull/1222"
issue: "https://github.com/kburson/aitm/issues/1206"
parent: 1199
children: []
blocking: [1207]
blocked-by: [1203]
created: "2026-12-16T03:03:46Z"
updated: "2026-12-16T20:10:10.248Z"
last-branch: "planning"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation effort"}
priority: "P2"
origin: ".aitm/stories/011/1199/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Metrics 07] Reconcile agent usage, pricing and billed cost by assignment

[GitHub issue #1206](https://github.com/kburson/aitm/issues/1206) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1222](https://github.com/kburson/aitm/pull/1222) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Connect session receipts and independent provider evidence to the roster using the existing #493 extension. Keep estimates and verified charges separately auditable.

Parent #1199 · Done · P2 · M · Preliminary estimate of 4 implementation agent-hours.

**Blocked by** #1203

## Acceptance criteria

- [x] Capture provider, model, actor, assignment, attempt, invocation identity, duration, cached input, new input and output. Retain provider semantics for cache creation and reasoning. No known quantity implies a verified bill.
- [x] Version currency, rate basis, cutoff and price source. Handle unsupported models, partial quantities, subscription pricing and late corrections. Keep observed subtotals and missing coverage visible.
- [x] Reconcile independent Codex, Claude and Grok examples, concurrent requests and shared reviews. Retries with new usage count once each. Duplicate exports are idempotent. Timing remains readable when pricing is unavailable.

## Verification and handoff

Deliver sanitized receipts, independently calculated token and cost totals, and evidence that private provider data stays local.

At pickup, review the scope, estimate, execution strategy and file ownership. Start with isolated unit tests and controlled clocks or provider fakes. Use integration tests only at external API boundaries. Retain sanitized evidence and document any missing coverage.
