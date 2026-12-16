---
schema: "aitm.story/v0"
id: 1201
title: "[Metrics 02] Calculate epic elapsed time and cumulative effort independently"
kind: "story"
state: "done"
linked-pr: "https://github.com/kburson/aitm/pull/1217"
issue: "https://github.com/kburson/aitm/issues/1201"
parent: 1199
children: []
blocking: [1205]
blocked-by: [1200]
created: "2026-12-16T03:03:41Z"
updated: "2026-12-16T17:41:57.518Z"
last-branch: "planning"
estimate: {"agent-hours": 4, "size": "M", "scope": "preliminary implementation effort"}
priority: "P2"
origin: ".aitm/stories/011/1199/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Metrics 02] Calculate epic elapsed time and cumulative effort independently

[GitHub issue #1201](https://github.com/kburson/aitm/issues/1201) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1217](https://github.com/kburson/aitm/pull/1217) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Implement the contract in the timing reducers and shared reporting projection. Prevent overlapping child delivery windows from inflating parent elapsed time.

Parent #1199 · Done · P2 · M · Preliminary estimate of 4 implementation agent-hours.

**Blocked by** #1200

## Acceptance criteria

- [x] Compute one parent delivery window per cycle. Keep queue, approval and reopened gaps independently auditable. A parent starting before its children and reporting after them retains both boundaries.
- [x] Merge overlaps per actor across nested membership and sum distinct actors. De-duplicate receipt IDs. Reject contradictory attribution and repeated or cyclic membership. Keep missing child allocation separate from verified parent activity.
- [x] Prove three waves of two one-hour workers yield 3 h elapsed and 6 agent-hours. Six simultaneous workers plus a concurrent half-hour coordinator yield 1 h and 6.5 agent-hours. Cover empty, partial and zero-duration cases.

## Verification and handoff

Retain before/after reducer fixtures, including shared #522-style status windows and replay of the legacy result.

At pickup, review the scope, estimate, execution strategy and file ownership. Start with isolated unit tests and controlled clocks or provider fakes. Use integration tests only at external API boundaries. Retain sanitized evidence and document any missing coverage.
