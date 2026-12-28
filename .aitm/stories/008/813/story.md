---
{
  "blocked-by": [
    779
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
  "id": 813,
  "issue": "https://github.com/kburson/aitm/issues/813",
  "kind": "story",
  "origin": ".aitm/stories/008/813/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters F09 restore queue follow-up] Route restore queue enumeration through the selected filesystem",
  "trips": []
}
---

# [External adapters F09 restore queue follow-up] Route restore queue enumeration through the selected filesystem

[Issue](https://github.com/kburson/aitm/issues/813)

[Collection plan](../../006/642/plan/implementation-plan.md) · [Native issue](https://github.com/kburson/aitm/issues/813)

Part of #642. Blocks #695. Estimated active effort **1 hours**. Dependencies #779. Deliver independently to `trunk`.

Read restore queue membership using the selected private filesystem that owns its pinned directory. Keep validation, manifest checks and missing or unexpected queue outcomes in fake workflow tests. Reuse the native descriptor listing and backup bundle witness. Leave backup namespace creation, publication and durable sync for their own slice.

Confirmed by the [exact source guard audit](https://github.com/kburson/aitm/blob/ae76528e33931165f743105c36c4ff387ca8893c/tools/ci/external_call_policy.json). Use the [accepted adapter design](https://github.com/kburson/aitm/pull/644). Require independently reviewed exact-candidate CI and signed trunk verification.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T11:04:11Z` and the exact landed tree.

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

