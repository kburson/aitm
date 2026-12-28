---
{
  "blocked-by": [
    650
  ],
  "blocking": [
    694,
    863
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 833,
  "issue": "https://github.com/kburson/aitm/issues/833",
  "kind": "story",
  "origin": ".aitm/stories/008/833/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters G02 linked fixture follow-up] Reduce native Git linked-checkout fixture launches",
  "trips": []
}
---

# [External adapters G02 linked fixture follow-up] Reduce native Git linked-checkout fixture launches

[Issue](https://github.com/kburson/aitm/issues/833)

Part of #642 and required for #694. Depends on #650. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 2 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Use canonical existing linked-worktree admindir metadata to seed the same real Git witness. Select the actual linked checkout, perform a real reset to materialize index and tracked bytes, and retain native worktree listing, atomic success and stale refusal, and exact index and dirty worktree invariants. Compare direct launch counts on the selected runtime and record the calibrated lane when available.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:45:07Z` and the exact landed tree.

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

