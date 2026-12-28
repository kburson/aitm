---
{
  "blocked-by": [
    868,
    878
  ],
  "blocking": [
    694,
    885
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 877,
  "issue": "https://github.com/kburson/aitm/issues/877",
  "kind": "story",
  "origin": ".aitm/stories/008/877/story.md",
  "parent": 694,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters C04 follow-up] Run Darwin observation only on demand",
  "trips": []
}
---

# [External adapters C04 follow-up] Run Darwin observation only on demand

[Issue](https://github.com/kburson/aitm/issues/877)

Keep the hosted observer available for explicit qualification. Do not
start it for ordinary Core or workflow changes. Preserve the separate
Linux CI and the observer's manual evidence and budget limits. The
[platform CI inventory](../../006/694/plan/platform-ci-inventory.md)
records the relevant native coverage and trigger recommendation.

The exact approved trunk sweep from #878 is available. The observer runs through an explicit diagnostic-only dispatch on the same sweep.

[Delivery and Agent Cost](retro/delivery.md).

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

