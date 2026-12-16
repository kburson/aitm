---
schema: "aitm.story/v0"
id: 1209
title: "[Metrics 10] Show elapsed time, agent activity and cost in the local viewer"
kind: "story"
state: "done"
linked-pr: "https://github.com/kburson/aitm/pull/1225"
issue: "https://github.com/kburson/aitm/issues/1209"
parent: 1199
children: []
blocking: [1210]
blocked-by: [1207]
created: "2026-12-16T03:03:50Z"
updated: "2026-12-16T22:24:03.259Z"
last-branch: "planning"
estimate: {"agent-hours": 3.5, "size": "S", "scope": "preliminary implementation effort"}
priority: "P2"
origin: ".aitm/stories/011/1199/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Metrics 10] Show elapsed time, agent activity and cost in the local viewer

[GitHub issue #1209](https://github.com/kburson/aitm/issues/1209) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1225](https://github.com/kburson/aitm/pull/1225) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Present the metrics side by side with an inspectable timeline that explains where wall time went. Keep implementation local and private.

Parent #1199 · Done · P2 · S · Preliminary estimate of 3.5 implementation agent-hours.

**Blocked by** #1207

## Acceptance criteria

- [x] Display gross and net delivery, agent-hours, actor lanes, waits, reviews, CI and shared work on one time axis. Distinguish direct and inclusive scope, measurement quality, estimate basis, and cost type.
- [x] Expose formulas, contributing intervals, cutoff and gap reasons. Calculate average concurrency only for matching complete scopes and positive duration. Make no speedup or extra-cost claim without a comparable baseline.
- [x] Exercise sequential and parallel examples, one shared batch, unassigned intervals, late prices and unknown effort. Check keyboard access and that sanitized output contains no raw session data.

## Verification and handoff

Provide deterministic local previews and parity fixtures for #257 and #259 without requiring hosting.

At pickup, review the scope, estimate, execution strategy and file ownership. Start with isolated unit tests and controlled clocks or provider fakes. Use integration tests only at external API boundaries. Retain sanitized evidence and document any missing coverage.
