---
schema: "aitm.story/v0"
id: 1200
title: "[Metrics 01] Define versioned delivery, effort and cost measures"
kind: "story"
state: "done"
linked-pr: "https://github.com/kburson/aitm/pull/1212"
issue: "https://github.com/kburson/aitm/issues/1200"
parent: 1199
children: []
blocking: [1201, 1202]
blocked-by: []
created: "2026-12-16T03:03:39Z"
updated: "2026-12-16T16:06:26.103Z"
last-branch: "planning"
estimate: {"agent-hours": 3.5, "size": "S", "scope": "preliminary implementation effort"}
priority: "P2"
origin: ".aitm/stories/011/1199/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Metrics 01] Define versioned delivery, effort and cost measures

[GitHub issue #1200](https://github.com/kburson/aitm/issues/1200) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1212](https://github.com/kburson/aitm/pull/1212) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Give Core, Usage, GitHub and the viewer a common definition for every displayed duration and cost. Publish the contract, migration mapping and executable numerical examples before changing producers.

Parent #1199 · Done · P2 · S · Preliminary estimate of 3.5 implementation agent-hours.

**Blocked by** None

## Acceptance criteria

- [x] Define actor, attempt, assignment, phase, user-only pause, parking, reopen, shared activity and terminal acknowledgment boundaries. Store integer UTC durations with explicit units, provenance and version.
- [x] Specify calendar, net delivery, assignment, engagement, unattended waits and cost independently. Union intersecting exclusions. Deduct no user pause while other work continues. Preserve legacy Delivery v1 and effort without relabeling them.
- [x] Show the same six one-hour tasks sequentially and concurrently. Expect 6 h versus 1 h delivery and 6 agent-hours in either case. Define rounding, coverage, unknown, evidenced zero and safe ratios.

## Verification and handoff

Publish versioned examples and a consumer compatibility matrix against #866 and #1141.

At pickup, review the scope, estimate, execution strategy and file ownership. Start with isolated unit tests and controlled clocks or provider fakes. Use integration tests only at external API boundaries. Retain sanitized evidence and document any missing coverage.
