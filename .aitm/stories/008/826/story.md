---
schema: "aitm.story/v0"
id: 826
title: "[External adapters G09 budget follow-up] Seed exact trusted CI tree and index without setup launches"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/826"
parent: 642
children: []
blocking: [694]
blocked-by: [656]
created: "2026-12-03T12:38:13Z"
updated: "2026-12-03T13:07:46Z"
estimate: {"agent-hours": 3.5, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Seed exact trusted CI tree and index without setup launches

Part of #642 and required for #694. Depends on #656. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 3.5 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Use independently validated canonical local Git objects and a checksummed index fixture in the existing trusted native witness. Preserve exact tree, binary path bytes, tracked inputs, spoof refusals and digest verification. Keep selected production Git reads untouched and account for all native starts.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:11:04Z` and the exact landed tree.
