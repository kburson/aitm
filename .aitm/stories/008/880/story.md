---
{
  "blocked-by": [],
  "blocking": [
    695,
    884
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/trusted-verifier.json"
  ],
  "id": 880,
  "issue": "https://github.com/kburson/aitm/issues/880",
  "kind": "story",
  "origin": ".aitm/stories/008/880/story.md",
  "parent": 695,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[External adapters C05 follow-up] Route workspace identity and tree names through the Git adapter",
  "trips": []
}
---

# [External adapters C05 follow-up] Route workspace identity and tree names through the Git adapter

[Issue](https://github.com/kburson/aitm/issues/880)

Preserve exact worktree and Git directory identity, canonical path handling,
immutable tree selection, and scope refusal. Keep binding behavior fake-backed
and retire only the three matching legacy guard entries.

[Exact source review and verification](plan/source-review.md).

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

