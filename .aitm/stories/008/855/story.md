---
schema: "aitm.story/v0"
id: 855
title: "[External adapters C05 catalog integrity follow-up] Reconcile scheduled advisory catalog with typed adapter witnesses"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/855"
parent: 695
children: []
blocking: [695]
blocked-by: [671]
created: "2026-12-03T14:02:28Z"
updated: "2026-12-03T14:30:04Z"
estimate: {"agent-hours": 1.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Reconcile scheduled advisory catalog with typed adapter witnesses

Sub-issue of #695 within #642. Depends on #671. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 1 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Remove obsolete catalog-only test IDs superseded by typed scheduled advisory fixtures. Bind each old assertion to its existing stable successor. Compare full CI, board and dashboard collection with Linux and Darwin catalog eligibility, fixing any exact omissions in this same scheduled-advisory slice. Preserve all behavioral assertions and existing Native categories. Rerun the calibrated zero-Git tooling workflow selection. No live credentials or network test calls.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T14:34:35Z` and the exact landed tree.
