---
{
  "blocked-by": [],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/findings.md"
  ],
  "id": 1408,
  "issue": "https://github.com/kburson/aitm/issues/1408",
  "kind": "spike",
  "origin": ".aitm/stories/014/1408/events.jsonl#L1",
  "parent": null,
  "schema": "aitm.story/v1",
  "state": "refine",
  "title": "[Spike] How can we safely remove orphaned test repositories with GitHub CLI or GraphQL?",
  "trips": []
}
---

# [Spike] How can we safely remove orphaned test repositories with GitHub CLI or GraphQL?

[Issue](https://github.com/kburson/aitm/issues/1408)

Research for #1400 and #1401 · P1 · S · Two-hour ceiling

Compare GitHub CLI, REST through gh and GraphQL against live schema, local authentication metadata and official documentation. Determine what works with the current account and what requires a new scope. Design a read-only inventory, explicit repository list approval and revalidation before any future deletion.

- [x] Establish supported paths, required rights and limitations without changing credentials or deleting anything.
- [x] Reject ordinary, uncertain, renamed, transferred, replaced, changed and unapproved repositories with offline controls. A name pattern alone never authorizes deletion.
- [x] Specify owner evidence, exact candidate list, post-delete checks, failure handling and a no-change option. Document findings and decision.

Research only. No product change or expanded manual delivery. Do not create or delete resources for this spike. The owner requires a presented list and explicit approval for any repository deletion.

Delivery status · Refine · [Findings and offline controls](https://github.com/kburson/aitm/blob/planning/.aitm/stories/014/1408/plan/findings.md) recorded. REST needs authorization. No GraphQL deletion mutation found. No deletion approved.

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
    "label": "Refine",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "refine",
    "terminal": false,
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

