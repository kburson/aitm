---
schema: "aitm.story/v0"
id: 839
title: "[External adapters D01 incident SQLite follow-up] Select an SQLite transaction adapter for CI incidents"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/839"
parent: 642
children: []
blocking: [695]
blocked-by: [691]
created: "2026-12-03T13:04:08Z"
updated: "2026-12-03T14:00:24Z"
estimate: {"agent-hours": 2.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select an SQLite transaction adapter for CI incidents

Part of #642 and required for #695. Depends on #691. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 2.5 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Move the CI incident database open, BEGIN IMMEDIATE, FULL synchronous commit, rollback and close through an explicitly selected SQLite transaction adapter. Preserve timeout, persistence and native busy/rollback semantics without altering decision handling. Add or reuse one minimal native transaction witness and deterministic policy coverage. Leave the remaining incident policy test migration and raw replay file in their own slices.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T14:04:29Z` and the exact landed tree.
