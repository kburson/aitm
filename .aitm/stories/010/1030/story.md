---
{
  "blocked-by": [
    1029
  ],
  "blocking": [
    1032
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/publication-proof.json"
  ],
  "id": 1030,
  "issue": "https://github.com/kburson/aitm/issues/1030",
  "kind": "story",
  "origin": ".aitm/stories/010/1030/story.md",
  "parent": 1028,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[CI] Collect Linux trunk coverage and publish it to GitHub Pages",
  "trips": []
}
---

# [CI] Collect Linux trunk coverage and publish it to GitHub Pages

[Issue](https://github.com/kburson/aitm/issues/1030)

Parent #1028. Collect branch-enabled coverage for Core, Usage and tooling at the same successful Linux trunk commit and deploy the complete static report to GitHub Pages. Reuse the Linux CI Usage coverage artifact. Record the scope and runner time, restrict deployment to successful upstream trunk CI, prevent stale deployment, and keep the matching downloadable artifact. Verify the first live Pages report, assets and per-file data. The second successful trunk commit and operational documentation are verified in #1032. Keep publication outside ordinary PR checks.

Estimate 4 active agent-hours. P2. Direct delivery to trunk.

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

