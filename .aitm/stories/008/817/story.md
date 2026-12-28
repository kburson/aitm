---
{
  "blocked-by": [
    763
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
  "id": 817,
  "issue": "https://github.com/kburson/aitm/issues/817",
  "kind": "story",
  "origin": ".aitm/stories/008/817/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters F01 binding read follow-up] Route Core binding lookup and entity enumeration through selected filesystem",
  "trips": []
}
---

# [External adapters F01 binding read follow-up] Route Core binding lookup and entity enumeration through selected filesystem

[Issue](https://github.com/kburson/aitm/issues/817)

Part of #642 and required for #695. Depends on #763. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 2 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Route Workspace lookup and entity enumeration through the existing selected filesystem. Preserve missing, mismatch, active entity and exact proof handling. Keep native confined file coverage and add a fake-backed regression for selection.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T12:54:28Z` and the exact landed tree.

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

