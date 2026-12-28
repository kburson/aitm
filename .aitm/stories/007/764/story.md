---
{
  "blocked-by": [
    658,
    659
  ],
  "blocking": [
    695
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 764,
  "issue": "https://github.com/kburson/aitm/issues/764",
  "kind": "story",
  "origin": ".aitm/stories/007/764/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters F01 follow-up] Route Core sync recovery receipts through the filesystem adapter",
  "trips": []
}
---

# [External adapters F01 follow-up] Route Core sync recovery receipts through the filesystem adapter

[Issue](https://github.com/kburson/aitm/issues/764)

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

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Dev",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "dev",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Review",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "review",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
  {
    "capability": null,
    "label": "Done",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "done",
    "terminal": true,
    "workflow_id": "aitm-delivery"
  }
]
```
</details>

<details><summary>Estimates</summary>

```json
{}
```
</details>

<details><summary>Guard results</summary>

```json
[]
```
</details>

<details><summary>Expansions</summary>

```json
[]
```
</details>

<details><summary>Trips</summary>

```json
[]
```
</details>

<details><summary>Test receipts</summary>

```json
[]
```
</details>

