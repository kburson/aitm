---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "retro/closed.json",
    "retro/signoff.md"
  ],
  "id": 1482,
  "issue": "https://github.com/kburson/aitm/issues/1482",
  "kind": "story",
  "origin": ".aitm/stories/014/1482/story.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Use the current binding after sync during Review promotion",
  "trips": []
}
---

# Use the current binding after sync during Review promotion

[Issue](https://github.com/kburson/aitm/issues/1482)

From #1479 under #1455. Sync refreshes path revisions while promotion retains an older binding. Reload the same binding for the capture check. Verify first-attempt promotion and refusal of a stale or missing input.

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

