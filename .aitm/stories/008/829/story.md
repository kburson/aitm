---
schema: "aitm.story/v0"
id: 829
title: "[External adapters F06 Linux watcher ownership follow-up] Verify selected Linux watcher filesystem ownership"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/829"
parent: 642
children: []
blocking: [695]
blocked-by: [663]
created: "2026-12-03T12:38:51Z"
updated: "2026-12-03T13:24:41Z"
estimate: {"agent-hours": 1.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Verify selected Linux watcher filesystem ownership

Part of #642 and required for #695. Depends on #663. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 1 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Register the exact two Linux native enrollment and event-drain filesystem operations behind WatchSet. Reuse existing moved-directory and native overflow witnesses. Preserve watcher behavior and cross-platform evidence scope.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:28:20Z` and the exact landed tree.
