---
{
  "blocked-by": [
    648
  ],
  "blocking": [
    695,
    842,
    1146
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 831,
  "issue": "https://github.com/kburson/aitm/issues/831",
  "kind": "story",
  "origin": ".aitm/stories/008/831/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters G01 committed policy follow-up] Select typed Git for Core committed policy facts",
  "trips": []
}
---

# [External adapters G01 committed policy follow-up] Select typed Git for Core committed policy facts

[Issue](https://github.com/kburson/aitm/issues/831)

Part of #642 and required for #695. Depends on #648. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 3.5 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Route committed regular tree entry reads, anchor/ref-format checks, and current direct revision-kind and ancestry observations in Core config through selected typed Git operations. Preserve exact committed bytes and all existing policy outcomes. Keep malformed, symbolic and failed admission decisions fake-backed; reuse the corresponding actual Git read and ref tests.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T13:40:59Z` and the exact landed tree.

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

