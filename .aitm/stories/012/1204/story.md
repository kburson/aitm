---
schema: "aitm.story/v0"
id: 1204
title: "[Metrics 05] Declare execution strategy and verify story attribution"
kind: "story"
state: "done"
linked-pr: "https://github.com/kburson/aitm/pull/1220"
issue: "https://github.com/kburson/aitm/issues/1204"
parent: 1199
children: []
blocking: [1207]
blocked-by: [1203]
created: "2026-12-16T03:03:44Z"
updated: "2026-12-16T19:44:10.041Z"
last-branch: "planning"
estimate: {"agent-hours": 3, "size": "S", "scope": "preliminary implementation effort"}
priority: "P2"
origin: ".aitm/stories/011/1199/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Metrics 05] Declare execution strategy and verify story attribution

[GitHub issue #1204](https://github.com/kburson/aitm/issues/1204) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1220](https://github.com/kburson/aitm/pull/1220) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Make each epic plan declare its execution order and isolation boundaries. Compare the planned assignments with the observed delivery record at close.

Parent #1199 · Done · P2 · S · Preliminary estimate of 3 implementation agent-hours.

**Blocked by** #1203

## Acceptance criteria

- [x] Record dependency order, parallel groups, owners, integration points, shared tests and review allocation before pickup. Allow a documented change in strategy with an effective time.
- [x] Classify sequential work, isolated parallel workers, staged handoffs and shared batch implementation using actual assignments. Matching board transitions, branches and PR membership alone prove no independent effort.
- [x] Replay six dependent children in one worktree and six isolated workers with identical board timestamps. Only the second qualifies for independent allocation when supported by engagement evidence.

## Verification and handoff

Include a plan template and discrepancy report showing which child allocations must remain unknown.

At pickup, review the scope, estimate, execution strategy and file ownership. Start with isolated unit tests and controlled clocks or provider fakes. Use integration tests only at external API boundaries. Retain sanitized evidence and document any missing coverage.
