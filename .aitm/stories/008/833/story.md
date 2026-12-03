---
schema: "aitm.story/v0"
id: 833
title: "[External adapters G02 linked fixture follow-up] Reduce native Git linked-checkout fixture launches"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/833"
parent: 642
children: []
blocking: [694]
blocked-by: [650]
created: "2026-12-03T12:53:45Z"
updated: "2026-12-03T13:41:42Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Reduce native Git linked-checkout fixture launches

Part of #642 and required for #694. Depends on #650. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 2 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Use canonical existing linked-worktree admindir metadata to seed the same real Git witness. Select the actual linked checkout, perform a real reset to materialize index and tracked bytes, and retain native worktree listing, atomic success and stale refusal, and exact index and dirty worktree invariants. Compare direct launch counts on the selected runtime and record the calibrated lane when available.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:45:07Z` and the exact landed tree.
