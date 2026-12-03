---
schema: "aitm.story/v0"
id: 763
title: "[External adapters F01 follow-up] Route Core binding claim custody through the filesystem adapter"
kind: "story"
state: "done"
issue: "https://github.com/kburson/aitm/issues/763"
parent: 642
children: []
blocking: [695, 817]
blocked-by: [658]
created: "2026-12-03T06:41:46Z"
updated: "2026-12-03T10:18:34Z"
estimate: {"agent-hours": 4.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route Core binding claim custody through the filesystem adapter

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/763)

Part of #642. The live C05 audit found direct claim and duplicate-claim state I/O in `packages/aitm-core/src/aitm_core/store/workspace.py`.

**Interface** · Core workspace claim filesystem
**Estimate** · 4 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisite** · #658 workspace filesystem
**Blocks** · #695 topology reconciliation

- [ ] Route claim reads, replacement and completion/removal in `_implementation_claim`, `_retry_implementation`, and `bind_purpose` through the selected filesystem adapter. Preserve concurrency, loser preservation, and pending/recovery format.
- [ ] Reuse native filesystem custody proof where equivalent or add one focused contract for missing physical guarantees. Keep binding policy and handling of replay, duplicate claims and error decisions fake-backed.
- [ ] Retire exact owned guard rows, run focused and signed CI, and verify the landed source.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T10:18:06Z` and the exact landed tree.
