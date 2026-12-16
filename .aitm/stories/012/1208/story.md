---
schema: "aitm.story/v0"
id: 1208
title: "[Metrics 09] Project delivery hours and agent effort to the backlog"
kind: "story"
state: "done"
linked-pr: "https://github.com/kburson/aitm/pull/1224"
issue: "https://github.com/kburson/aitm/issues/1208"
parent: 1199
children: []
blocking: [1210]
blocked-by: [1207]
created: "2026-12-16T03:03:49Z"
updated: "2026-12-16T22:06:03.052Z"
last-branch: "planning"
estimate: {"agent-hours": 3.5, "size": "S", "scope": "preliminary implementation effort"}
priority: "P2"
origin: ".aitm/stories/011/1199/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Metrics 09] Project delivery hours and agent effort to the backlog

[GitHub issue #1208](https://github.com/kburson/aitm/issues/1208) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1224](https://github.com/kburson/aitm/pull/1224) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Extend the board projection so delivery owners can compare Actual and Agent Effort alongside Cost with distinct coverage and estimate basis.

Parent #1199 · Done · P2 · S · Preliminary estimate of 3.5 implementation agent-hours.

**Blocked by** #1207

## Acceptance criteria

- [x] Define a field mapping for Actual in delivery hours, Agent Effort in agent-hours, Cost with its basis, and coverage per measure. Preserve estimate basis. Identify unsupported or missing fields before writing.
- [x] Stage changes from a pinned report. Preserve the December 15 historical reconstructions and legacy values with provenance. Prevent silent conversion, zero substitution or overwrite by stale reports.
- [x] Verify round-half-even at four decimals from integer durations, independent updates, interrupted writes, conflict handling, replay and rollback in controlled fixtures. Read back the resulting board values.

## Verification and handoff

Deliver a migration preview, field mapping and reconciliation log for #257 and #259. Live activation remains separately scoped.

At pickup, review the scope, estimate, execution strategy and file ownership. Start with isolated unit tests and controlled clocks or provider fakes. Use integration tests only at external API boundaries. Retain sanitized evidence and document any missing coverage.
