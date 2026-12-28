---
{
  "blocked-by": [
    1384
  ],
  "blocking": [
    1386
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 1385,
  "issue": "https://github.com/kburson/aitm/issues/1385",
  "kind": "story",
  "origin": ".aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md",
  "parent": 1380,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "Publish with a durable receipt journal",
  "trips": []
}
---

# Publish with a durable receipt journal

[Issue](https://github.com/kburson/aitm/issues/1385)

Parent #1380 · Rank 20 within parent · 4 estimated agent-hours · P2

Direct prerequisites — #1384. Parent admission also applies.

## Acceptance criteria

- [ ] Implement the missing controlled-host adapter with exclusive authority, preimage, mapping, row, latest pin and durable append-only receipts. Every field edit and its receipt must commit together under compare-and-swap. Refuse ordinary GraphQL mutations lacking this guarantee.
- [ ] Persist intent first, mark pending, apply the owned prefix, set current last. Reject stale pins, competing writers, partial ownership and wrong currency. Readers verify the full receipt chain. Demonstrate isolated success and refusal without live user mutations.

No activation or release grant. Recheck scope, authorization, estimate, validation and dependencies in an independently accepted item-specific plan before implementation.

[Reviewed product order and acceptance](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md)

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

