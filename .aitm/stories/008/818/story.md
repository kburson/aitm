---
{
  "blocked-by": [
    780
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
  "id": 818,
  "issue": "https://github.com/kburson/aitm/issues/818",
  "kind": "story",
  "origin": ".aitm/stories/008/818/story.md",
  "parent": 642,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters F09 legacy read follow-up] Route legacy Usage export input through selected filesystem",
  "trips": []
}
---

# [External adapters F09 legacy read follow-up] Route legacy Usage export input through selected filesystem

[Issue](https://github.com/kburson/aitm/issues/818)

Part of #642 and required for #695. Depends on #780. Follow the [accepted design](https://github.com/kburson/aitm/pull/644).

**Estimate** · 1.5 active hours
**Delivery target** · One independently reviewed PR to `trunk`

Route the approved legacy export manifest and Usage payload reads through a selected exact-byte filesystem. Preserve byte and error handling, side effects, shape checks and digest validation. Reuse native byte custody evidence with fake-backed export policy.

[Independent source review](plan/source-review.md).

[Delivery sign-off](retro/delivery.md) records the trunk CI gate at `2026-12-03T12:50:55Z` and the exact landed tree.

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

