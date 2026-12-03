---
schema: "aitm.story/v0"
id: 841
title: "[External adapters F04 scheduled binding follow-up] Select the filesystem for the scheduled advisory binding"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/841"
parent: 695
children: []
blocking: [695]
blocked-by: [819]
created: "2026-12-03T13:15:07Z"
updated: "2026-12-03T14:05:30Z"
estimate: {"agent-hours": 1.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Select the filesystem for the scheduled advisory binding

Sub-issue of #695 within #642. Depends on #819. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 1 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Read the existing checked-in issue-binding bytes through the selected regular-file adapter. Preserve schema, activation-floor and existing fail-closed handling. Reuse native regular-file custody and cover validation decisions with synthetic data. No live advisory probes.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T14:08:47Z` and the exact landed tree.
