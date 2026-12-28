---
{
  "blocked-by": [
    656
  ],
  "blocking": [
    694
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 826,
  "issue": "https://github.com/kburson/aitm/issues/826",
  "kind": "story",
  "origin": ".aitm/stories/008/826/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters G09 budget follow-up] Seed exact trusted CI tree and index without setup launches",
  "trips": []
}
---

# [External adapters G09 budget follow-up] Seed exact trusted CI tree and index without setup launches

[Issue](https://github.com/kburson/aitm/issues/826)

Part of #642 and required for #694. Depends on #656. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 3.5 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Use independently validated canonical local Git objects and a checksummed index fixture in the existing trusted native witness. Preserve exact tree, binary path bytes, tracked inputs, spoof refusals and digest verification. Keep selected production Git reads untouched and account for all native starts.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:11:04Z` and the exact landed tree.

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

