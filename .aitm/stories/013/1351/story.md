---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "retro/findings.md"
  ],
  "id": 1351,
  "issue": "https://github.com/kburson/aitm/issues/1351",
  "kind": "spike",
  "origin": ".aitm/stories/012/1239/story.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Can installed Core support #1239 without migrating or replacing the backlog?",
  "trips": []
}
---

# [Spike] Can installed Core support #1239 without migrating or replacing the backlog?

[Issue](https://github.com/kburson/aitm/issues/1351)

Research for #1 and #1239 following #1347–#1350 · P1 · S · Two-hour timebox.

## Experiment

On disposable copies compare direct operation under the existing project policy with a separate local planning store. Use the actual #1239 identity and acceptance text as read-only inputs. Check whether installed Core can retain a verifiable link, survive restart, detect drift and preserve the existing namespace, #1 parent, #1240 dependency and original history. Exercise the delivery boundary with synthetic evidence only.

- [x] Record exact inputs, isolation checks, positive and negative controls, and where the installed workflow stops.
- [x] Distinguish supporting local execution from authoritative GitHub delivery. Recommend the smallest safe next step or no change.

No product code changes, live delivery, migration, activation, publishing, or changes to #1239.

[Results, review hold and cost](retro/findings.md). Investigation complete. #1239 remains open.

<details><summary>State history</summary>

```json
[
  {
    "capability": null,
    "label": "Backlog",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "backlog",
    "terminal": false,
    "workflow_id": "aitm-delivery"
  },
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

