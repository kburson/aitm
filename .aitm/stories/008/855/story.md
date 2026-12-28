---
{
  "blocked-by": [
    671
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
  "id": 855,
  "issue": "https://github.com/kburson/aitm/issues/855",
  "kind": "story",
  "origin": ".aitm/stories/008/855/story.md",
  "parent": 695,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters C05 catalog integrity follow-up] Reconcile scheduled advisory catalog with typed adapter witnesses",
  "trips": []
}
---

# [External adapters C05 catalog integrity follow-up] Reconcile scheduled advisory catalog with typed adapter witnesses

[Issue](https://github.com/kburson/aitm/issues/855)

Sub-issue of #695 within #642. Depends on #671. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 1 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Remove obsolete catalog-only test IDs superseded by typed scheduled advisory fixtures. Bind each old assertion to its existing stable successor. Compare full CI, board and dashboard collection with Linux and Darwin catalog eligibility, fixing any exact omissions in this same scheduled-advisory slice. Preserve all behavioral assertions and existing Native categories. Rerun the calibrated zero-Git tooling workflow selection. No live credentials or network test calls.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T14:34:35Z` and the exact landed tree.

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

