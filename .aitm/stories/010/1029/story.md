---
{
  "blocked-by": [],
  "blocking": [
    1030
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md"
  ],
  "id": 1029,
  "issue": "https://github.com/kburson/aitm/issues/1029",
  "kind": "story",
  "origin": ".aitm/stories/010/1029/story.md",
  "parent": 1028,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[CI] Render a unified browsable code coverage report",
  "trips": []
}
---

# [CI] Render a unified browsable code coverage report

[Issue](https://github.com/kburson/aitm/issues/1029)

Parent #1028. Generate a browsable static HTML and JSON report for Core, Usage and tooling coverage evidence. Show independent per-file line and branch counts and percentages. Provide file search or sorting and annotate covered, missed, excluded and partial-branch source lines. Handle zero hits, no branches and missing evidence distinctly. Require recognized source roots and tracked regular files from the exact checkout. Use tests for totals, missing input, unsafe source paths and output navigation. The report works at a GitHub Pages project subpath and from the downloadable bundle.

Estimate 3 active agent-hours. P2. Direct delivery to trunk.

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

