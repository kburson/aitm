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
  "id": 1352,
  "issue": "https://github.com/kburson/aitm/issues/1352",
  "kind": "spike",
  "origin": ".aitm/stories/013/1351/retro/findings.md",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Can Core attach execution evidence to an existing GitHub and v0 identity?",
  "trips": []
}
---

# [Spike] Can Core attach execution evidence to an existing GitHub and v0 identity?

[Issue](https://github.com/kburson/aitm/issues/1352)

Independent research for #1 after #1351 · P1 · S · Two research hours maximum.

Use GitHub #1239 and its original planning record as read-only authorities. Can installed Core bind new execution evidence separately without issuing a second identity, converting the legacy backlog or creating an independent lifecycle?

- [x] Compare supported installed routes, separate evidence storage and a native positive control. Exercise real evidence writes on disposable fixtures where supported.
- [x] Test restart, identity collisions, changed issue and planning inputs, mismatched proof and replay. Inspect parent and blocker continuity. Distinguish native enforcement from an external comparison.
- [x] Record evidence, counterexamples, limitations and the smallest next decision.

No product edits, production activation, migration, pilot changes, delivery of #1239 or live writes outside research tracking.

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

