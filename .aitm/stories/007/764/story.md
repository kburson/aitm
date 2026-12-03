---
schema: "aitm.story/v0"
id: 764
title: "[External adapters F01 follow-up] Route Core sync recovery receipts through the filesystem adapter"
kind: "story"
state: "review"
issue: "https://github.com/kburson/aitm/issues/764"
parent: 642
children: []
blocking: [695]
blocked-by: [658, 659]
created: "2026-12-03T06:41:46Z"
updated: "2026-12-03T10:04:47Z"
estimate: {"agent-hours": 3.0, "size": "S"}
priority: "P2"
files: {"events": "events.jsonl"}
---

# Route Core sync recovery receipts through the filesystem adapter

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/764)

Part of #642. The live C05 audit found direct receipt reads, directory creation and cleanup in `packages/aitm-core/src/aitm_core/store/sync.py`.

**Interface** · Core sync receipt filesystem
**Estimate** · 3 active hours
**Delivery target** · One PR directly to `trunk`
**Prerequisite** · #658 workspace filesystem and #659 durable state
**Blocks** · #695 topology reconciliation

- [ ] Route recovery receipt operations in `_recovery`, `_retry_pending`, and `_reconcile_sync` through the selected filesystem adapter. Preserve exact on-disk bytes, durability, recovery after interrupted state changes, and pre-existing receipt compatibility.
- [ ] Keep sync and retry policy fake-backed. Reuse applicable physical filesystem witnesses and document coverage for each materially new operation.
- [ ] Retire exact owned guard rows, run focused and signed CI, and verify the landed source.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T10:09:35Z` and the exact landed tree.
