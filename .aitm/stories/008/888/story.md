---
{
  "blocked-by": [],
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
  "id": 888,
  "issue": "https://github.com/kburson/aitm/issues/888",
  "kind": "story",
  "origin": ".aitm/stories/008/888/story.md",
  "parent": 695,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters C05 follow-up] Route publication request blobs through selected Git adapters",
  "trips": []
}
---

# [External adapters C05 follow-up] Route publication request blobs through selected Git adapters

[Issue](https://github.com/kburson/aitm/issues/888)

Preserve exact request and supersession bytes, literal retained ref,
and existing conflict and invalid-request handling. Reuse native object
and ref evidence and keep the workflow fake-backed. Retire three raw
Git guard rows.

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

