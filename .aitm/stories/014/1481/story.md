---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "retro/closed.json",
    "retro/native-validation/9aeca7f5445d08c12056aa070fe50a46fa0f2d78f4a761a37c5ab50739957eef/request.json",
    "retro/signoff.md",
    "retro/trunk.json"
  ],
  "id": 1481,
  "issue": "https://github.com/kburson/aitm/issues/1481",
  "kind": "story",
  "origin": ".aitm/stories/014/1481/story.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Batch legacy planning history reads when creating a draft",
  "trips": []
}
---

# Batch legacy planning history reads when creating a draft

[Issue](https://github.com/kburson/aitm/issues/1481)

From #1478 under #1455. A draft repeatedly starts Git once per historical parent. Use the existing batch reader and preserve parent checks. Verify a wrong parent is rejected and a draft publishes on the 5,522-commit copy. Record elapsed time.

[Results and cost](retro/signoff.md) · [PR #1483](https://github.com/kburson/aitm/pull/1483)

<details><summary>State history</summary>

```json
[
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

