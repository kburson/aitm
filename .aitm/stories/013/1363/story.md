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
  "id": 1363,
  "issue": "https://github.com/kburson/aitm/issues/1363",
  "kind": "spike",
  "origin": ".aitm/stories/013/1357/story.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Prove read-only GitHub access for #1357 against #1239",
  "trips": []
}
---

# [Spike] Prove read-only GitHub access for #1357 against #1239

[Issue](https://github.com/kburson/aitm/issues/1363)

Independent research for #1 and #1357 after the #1356 review · P1 · S · Two research hours maximum.

Can a fresh, explicitly authorized local process read the actual issue, parent, dependency directions, Project 24 and source/planning heads without Core initialization or a write path?

- [x] Test a narrowly selected read client against #1239 and compare both relationship directions and board fields with existing planning.
- [x] Demonstrate the transport boundary, credential lifetime and failure behavior, including incomplete data, expired authorization and attempted writes on doubles.
- [x] Record exact results, remaining trust assumptions and the recommendation for #1357 before any implementation.

No product changes, activation, new credential grants, migration, delivery or live writes outside spike tracking.

[Findings and cost](retro/findings.md)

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

