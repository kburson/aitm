---
{
  "blocked-by": [],
  "blocking": [
    516
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "draft.md",
    "plan/delivery-checklist.md",
    "retro/delivery.md"
  ],
  "id": 515,
  "issue": "https://github.com/kburson/aitm/issues/515",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/005/515/events.jsonl#L1",
  "parent": 492,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[TIA package] Extract portable input and inventory configuration",
  "trips": []
}
---

# [TIA package] Extract portable input and inventory configuration

[Issue](https://github.com/kburson/aitm/issues/515)

**GitHub issue:** [#515](https://github.com/kburson/aitm/issues/515)

## Current scope and parent

Parent: #492. Core coordination: #2. State: Done.

Extract the selector from AITM-specific paths and pytest assumptions. Exercise two distinct repository layouts against pinned tree and inventory inputs.

**Estimate:** 4 implementation agent-hours including verification and review. **Blocked by:** None.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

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

