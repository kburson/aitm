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
    "retro/delivery.md"
  ],
  "id": 865,
  "issue": "https://github.com/kburson/aitm/issues/865",
  "kind": "story",
  "origin": ".aitm/stories/008/865/story.md",
  "parent": 695,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters R10 worker follow-up] Select the category sweep worker supervisor",
  "trips": []
}
---

# [External adapters R10 worker follow-up] Select the category sweep worker supervisor

[Issue](https://github.com/kburson/aitm/issues/865)

Reuse the existing native signal and failure witnesses for the selected
Python worker supervisor. Inject a fake for nonempty lane routing,
exact arguments, filtered environment and failure propagation. Preserve
the existing process group cleanup and retire the precise legacy launch
fingerprint for category sweep supervision.

[Delivery PR #867](https://github.com/kburson/aitm/pull/867).

[Exact source acceptance](plan/source-review.md).

[Delivery sign-off and Actual](retro/delivery.md).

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

