---
{
  "blocked-by": [
    688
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
  "id": 849,
  "issue": "https://github.com/kburson/aitm/issues/849",
  "kind": "story",
  "origin": ".aitm/stories/008/849/story.md",
  "parent": 695,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters R10 signature runtime follow-up] Select the native SSH signature verifier for CI shadow admission",
  "trips": []
}
---

# [External adapters R10 signature runtime follow-up] Select the native SSH signature verifier for CI shadow admission

[Issue](https://github.com/kburson/aitm/issues/849)

Sub-issue of #695 within #642. Depends on #688. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 2 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Route the exact detached SSH signature verification and its private staging through the selected adapter. Preserve the trusted principal, signer and namespace, exact payload and signature bytes, and fail-closed AITM decision. Reuse the existing native signature test for the adapter and fake the admission policy at its verification boundary.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T14:26:43Z` and the exact landed tree.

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

