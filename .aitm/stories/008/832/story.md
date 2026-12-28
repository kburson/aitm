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
  "id": 832,
  "issue": "https://github.com/kburson/aitm/issues/832",
  "kind": "story",
  "origin": ".aitm/stories/008/832/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters F09 backup publication follow-up] Route Usage backup publication through the selected filesystem",
  "trips": []
}
---

# [External adapters F09 backup publication follow-up] Route Usage backup publication through the selected filesystem

[Issue](https://github.com/kburson/aitm/issues/832)

Part of #642 and required for #695. Depends on #779. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 4 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Route backup destination select/open, pinned parent identity, staging and exact publication synchronization through the selected private filesystem. Preserve the current verify helper, no-clobber promotion, retries, retention, private modes, sidecar cleanup and digest/readback. SQLite operations stay with the existing SQLite adapter. Reuse the native backup bundle witness and cover policy with fake filesystem failure cases.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T14:18:14Z` and the exact landed tree.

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

