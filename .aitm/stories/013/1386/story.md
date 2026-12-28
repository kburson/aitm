---
{
  "blocked-by": [
    1385
  ],
  "blocking": [
    257,
    259
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [],
  "id": 1386,
  "issue": "https://github.com/kburson/aitm/issues/1386",
  "kind": "story",
  "origin": ".aitm/stories/000/1/plan/2026-12-21-viewer-delivery.md",
  "parent": 1380,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "Verify recovery and independent observation",
  "trips": []
}
---

# Verify recovery and independent observation

[Issue](https://github.com/kburson/aitm/issues/1386)

Parent #1380 · Rank 30 within parent · 4 estimated agent-hours · P2

Direct prerequisites — #1385. Parent admission also applies.

## Acceptance criteria

- [ ] Interrupt each publication boundary, lose responses and restart. Resume idempotently or reverse only the owned prefix. Preserve the original estimate pair, journal and authority. A newer pin stops old forward replay.
- [ ] Verify authorized live readback through an independent channel, including partial, stale and rollback cases. Demonstrate the hosted Viewer rejects incoherent combinations. Retain sanitized receipts and drift reports. No in-memory-only signoff.

Timing parity #257 follows #1386 before #1387. No price or bill may gate #257. The existing M14 epic prerequisite supplies common actor identity and engagement evidence for timing as well as provider lineage for pricing.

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

