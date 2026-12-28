---
{
  "blocked-by": [
    505,
    516
  ],
  "blocking": [
    518
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "draft.md",
    "plan/delivery-checklist.md",
    "retro/delivery.md"
  ],
  "id": 517,
  "issue": "https://github.com/kburson/aitm/issues/517",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/005/517/events.jsonl#L1",
  "parent": 492,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[TIA package] Expose installed selector and advisory command",
  "trips": []
}
---

# [TIA package] Expose installed selector and advisory command

[Issue](https://github.com/kburson/aitm/issues/517)

**GitHub issue:** [#517](https://github.com/kburson/aitm/issues/517)

## Current scope and parent

Parent: #492. Core coordination: #2. State: Done.

Consume Core C95's typed selection contract using a compatible fixture. Prove enabled selection and disabled or missing baseline behavior with no authority over the required hosted verifier.

**Estimate:** 3.5 implementation agent-hours including verification and review. **Blocked by:** #505, #516.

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

