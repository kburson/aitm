---
{
  "blocked-by": [
    1030
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/source-review.md",
    "retro/delivery.md",
    "retro/publication-proof.json"
  ],
  "id": 1032,
  "issue": "https://github.com/kburson/aitm/issues/1032",
  "kind": "story",
  "origin": ".aitm/stories/010/1032/story.md",
  "parent": 1028,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[CI] Document and verify the published coverage site",
  "trips": []
}
---

# [CI] Document and verify the published coverage site

[Issue](https://github.com/kburson/aitm/issues/1032)

Parent #1028. Add the verified stable Pages report URL to the README and document how to interpret per-file line and branch coverage, read commit provenance, download the matching artifact, and retry a failed publication. After the initial #1030 deployment works, use this subsequent normal Linux trunk run to verify that the public report advances to a distinct commit. Verify the first and second published reports and a superseded deployment attempt.

Estimate 1.5 active agent-hours. P2. Direct delivery to trunk.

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

