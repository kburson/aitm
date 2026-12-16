---
schema: "aitm.story/v0"
id: 1203
title: "[Metrics 04] Track worker assignments, handoffs and releases"
kind: "story"
state: "done"
linked-pr: "https://github.com/kburson/aitm/pull/1219"
issue: "https://github.com/kburson/aitm/issues/1203"
parent: 1199
children: []
blocking: [1204, 1205, 1206]
blocked-by: [1202]
created: "2026-12-16T03:03:43Z"
updated: "2026-12-16T17:59:26.780Z"
last-branch: "planning"
estimate: {"agent-hours": 3.5, "size": "S", "scope": "preliminary implementation effort"}
priority: "P2"
origin: ".aitm/stories/011/1199/story.md"
files: {"draft": null, "events": "events.jsonl", "design": [], "plan": [], "attachments": []}
expansions: []
trips: []
---

# [Metrics 04] Track worker assignments, handoffs and releases

[GitHub issue #1203](https://github.com/kburson/aitm/issues/1203) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1219](https://github.com/kburson/aitm/pull/1219) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Give the coordinator a durable roster of who owned each piece of work and when. Bind isolated worktrees where present and represent shared or worktree-free activity explicitly.

Parent #1199 · Done · P2 · S · Preliminary estimate of 3.5 implementation agent-hours.

**Blocked by** #1202

## Acceptance criteria

- [x] Persist stable pseudonymous actor, role, parent, story, assignment, attempt, workspace reference and handoff lineage. Track start, suspend, resume, release, retry and abandonment.
- [x] Distinguish assignment occupancy from engagement. Preserve waits, unclassified gaps and concurrent workers. Prevent a single actor being charged twice across reassignment.
- [x] Test reassignment after failure, an isolated branch merging into a successor, review with no worktree and a late release after restart. Verify original timestamps survive replay.

## Verification and handoff

Produce a synthetic roster and a trace from each reported interval to its assignment.

At pickup, review the scope, estimate, execution strategy and file ownership. Start with isolated unit tests and controlled clocks or provider fakes. Use integration tests only at external API boundaries. Retain sanitized evidence and document any missing coverage.
