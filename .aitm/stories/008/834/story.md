---
schema: "aitm.story/v0"
id: 834
title: "[External adapters G05 cached prefix follow-up] Avoid redundant Git probes beneath verified non-directory entries"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/834"
parent: 642
children: []
blocking: [694]
blocked-by: [652]
created: "2026-12-03T12:53:47Z"
updated: "2026-12-03T13:46:07Z"
estimate: {"agent-hours": 2.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Avoid redundant Git probes beneath verified non-directory entries

Part of #642 and required for #694. Depends on #652. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 2.5 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Allow the selected Usage pinned tree reader to reject a descendant of a verified cached non-tree entry without a new Git process. Preserve native pinned SHA, exact path bytes and file modes, cold traversal, missing inputs, deadline/byte limits and no working-copy changes. Verify symlink and regular file native evidence and deterministic cache/failure regressions.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:49:32Z` and the exact landed tree.
