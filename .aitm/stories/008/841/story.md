---
{
  "blocked-by": [
    819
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
  "id": 841,
  "issue": "https://github.com/kburson/aitm/issues/841",
  "kind": "story",
  "origin": ".aitm/stories/008/841/story.md",
  "parent": 695,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters F04 scheduled binding follow-up] Select the filesystem for the scheduled advisory binding",
  "trips": []
}
---

# [External adapters F04 scheduled binding follow-up] Select the filesystem for the scheduled advisory binding

[Issue](https://github.com/kburson/aitm/issues/841)

Sub-issue of #695 within #642. Depends on #819. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 1 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Read the existing checked-in issue-binding bytes through the selected regular-file adapter. Preserve schema, activation-floor and existing fail-closed handling. Reuse native regular-file custody and cover validation decisions with synthetic data. No live advisory probes.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T14:08:47Z` and the exact landed tree.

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

