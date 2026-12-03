---
schema: "aitm.story/v0"
id: 832
title: "[External adapters F09 backup publication follow-up] Route Usage backup publication through the selected filesystem"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/832"
parent: 642
children: []
blocking: [695]
blocked-by: [779]
created: "2026-12-03T12:47:36Z"
updated: "2026-12-03T14:14:41Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route Usage backup publication through the selected filesystem

Part of #642 and required for #695. Depends on #779. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Route backup destination select/open, pinned parent identity, staging and exact publication synchronization through the selected private filesystem. Preserve the current verify helper, no-clobber promotion, retries, retention, private modes, sidecar cleanup and digest/readback. SQLite operations stay with the existing SQLite adapter. Reuse the native backup bundle witness and cover policy with fake filesystem failure cases.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T14:18:14Z` and the exact landed tree.
