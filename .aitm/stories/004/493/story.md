---
{
  "blocked-by": [],
  "blocking": [],
  "children": [
    230,
    519,
    520,
    521
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "draft.md",
    "plan/delivery.md",
    "plan/reviews.md",
    "retro/2026-12-14-delivery.md",
    "retro/final-verifier.json",
    "retro/qualification.md",
    "retro/reviews.md"
  ],
  "id": 493,
  "issue": "https://github.com/kburson/aitm/issues/493",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/493/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Agent Cost Capture package",
  "trips": []
}
---

# [Epic] Agent Cost Capture package

[Issue](https://github.com/kburson/aitm/issues/493)

**Done** · [Delivery evidence and Agent Cost](retro/2026-12-14-delivery.md). Earlier backlog status below is historical.

**GitHub issue:** [#493](https://github.com/kburson/aitm/issues/493)

## Scope

Deliver the independently installable and versioned Agent Cost Capture package. Preserve the separate Core release path and exact source/wheel receipts.

Parent: #1. Core coordination: #2. State: Backlog.

## Delivery

Integration owner: #521. Require verified sibling deliveries #519, #520, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Live #230 qualification follows the package delivery when the plugin is selected. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: None.

## Children

- #519 · COST1 · 4 h
- #520 · COST2 · 3.5 h
- #521 · COST3 · 3 h
- #230 · COST4 · 3.25 h

Estimate: **13.75 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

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

