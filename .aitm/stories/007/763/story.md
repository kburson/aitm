---
{
  "blocked-by": [
    658
  ],
  "blocking": [
    695,
    817
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 763,
  "issue": "https://github.com/kburson/aitm/issues/763",
  "kind": "story",
  "origin": ".aitm/stories/007/763/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters F01 follow-up] Route Core binding claim custody through the filesystem adapter",
  "trips": []
}
---

# [External adapters F01 follow-up] Route Core binding claim custody through the filesystem adapter

[Issue](https://github.com/kburson/aitm/issues/763)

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

