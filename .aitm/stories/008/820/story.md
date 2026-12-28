---
{
  "blocked-by": [
    657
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
  "id": 820,
  "issue": "https://github.com/kburson/aitm/issues/820",
  "kind": "story",
  "origin": ".aitm/stories/008/820/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters G11 budget follow-up] Qualify the native Core leased file transport below ten Git starts",
  "trips": []
}
---

# [External adapters G11 budget follow-up] Qualify the native Core leased file transport below ten Git starts

[Issue](https://github.com/kburson/aitm/issues/820)

Part of #642 and required for #694. Depends on #657. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Share one bare file-transport fixture for real exact-lease publication and stale rejection on the same ref. Use the production literal transport to get the authoritative winning ref after rejection. Preserve receive-side connectivity and descendant accounting, stable node IDs, send/receive isolation and normal named/network behavior. Enforce fewer than ten launches for all phases in the calibrated observer and maintain the separate aggregate and platform requirements.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T12:44:10Z` and the exact landed tree.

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

