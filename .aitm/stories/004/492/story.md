---
{
  "blocked-by": [],
  "blocking": [],
  "children": [
    515,
    516,
    517,
    518
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "draft.md",
    "plan/delivery-checklist.md",
    "plan/jit.md",
    "plan/review.md",
    "retro/checks.md",
    "retro/delivery.md",
    "retro/local.txt",
    "retro/release.json",
    "retro/reverified.json",
    "retro/reviews.md",
    "retro/verified.json"
  ],
  "id": 492,
  "issue": "https://github.com/kburson/aitm/issues/492",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/492/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] TIA package",
  "trips": []
}
---

# [Epic] TIA package

[Issue](https://github.com/kburson/aitm/issues/492)

**GitHub issue:** [#492](https://github.com/kburson/aitm/issues/492)

## Scope

Deliver the independently installable and versioned TIA package. Preserve the separate Core release path and exact source/wheel receipts.

Parent: #1. Core coordination: #2. State: Done.

## Delivery

Integration owner: #518. Require verified sibling deliveries #515, #516, #517, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: None.

## Children

- #515 · TIA1 · 4 h
- #516 · TIA2 · 4 h
- #517 · TIA3 · 3.5 h
- #518 · TIA4 · 3.5 h

Estimate: **15 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Delivery record

[Checklist](plan/delivery-checklist.md)

[Linked PR #1173](https://github.com/kburson/aitm/pull/1173) · [Delivery and Agent Cost](retro/delivery.md)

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
    "label": "Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "plan",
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

