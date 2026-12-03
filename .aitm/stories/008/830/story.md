---
schema: "aitm.story/v0"
id: 830
title: "[External adapters F04 warning sink ownership follow-up] Verify CI incident directory sink filesystem ownership"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/830"
parent: 642
children: []
blocking: [695]
blocked-by: [819]
created: "2026-12-03T12:38:53Z"
updated: "2026-12-03T13:30:11Z"
estimate: {"agent-hours": 1.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Verify CI incident directory sink filesystem ownership

Part of #642 and required for #695. Depends on #819. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 1 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Register exact calls owned by selected DirectorySink for private warning publication and acknowledgment. Preserve the native on-disk retry and public-directory refusal checks. Leave CLI replay reading and SQLite transaction migration in their separate adapter work.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:33:31Z` and the exact landed tree.
