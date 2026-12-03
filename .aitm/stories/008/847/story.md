---
schema: "aitm.story/v0"
id: 847
title: "[External adapters R10 coverage runtime follow-up] Route product shard coverage through the selected Python coverage adapter"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/847"
parent: 695
children: []
blocking: [695]
blocked-by: [688]
created: "2026-12-03T13:36:16Z"
updated: "2026-12-03T14:19:19Z"
estimate: {"agent-hours": 2.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route product shard coverage through the selected Python coverage adapter

Sub-issue of #695 within #642. Depends on #688. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 2 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Delegate coverage combine and JSON reporting to a selected Python coverage CLI adapter. Preserve exact selected raw inputs, --keep, separate COVERAGE_FILE custody, failures and output counts. Keep the existing native test ID as the direct adapter witness with its real shard selection and source evidence. Keep shard partition and totals interpretation fake-backed.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T14:23:36Z` and the exact landed tree.
