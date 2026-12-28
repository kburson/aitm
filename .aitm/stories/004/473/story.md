---
{
  "blocked-by": [
    8,
    13
  ],
  "blocking": [],
  "children": [
    14,
    15,
    28,
    233,
    498,
    499
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-473.json",
    "draft.md",
    "plan/2026-11-27-pickup-review.md",
    "plan/2026-11-27-pickup.md",
    "plan/2026-11-27-pr-549-composition.json",
    "plan/2026-11-27-pr-549-source-sar-r1.md",
    "plan/2026-11-27-pr-549-source-sar.md",
    "retro/2026-11-27-delivery.md"
  ],
  "id": 473,
  "issue": "https://github.com/kburson/aitm/issues/473",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/473/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Extension contracts and owned ingress",
  "trips": []
}
---

# [Epic] Core — Extension contracts and owned ingress

[Issue](https://github.com/kburson/aitm/issues/473)

**GitHub issue:** [#473](https://github.com/kburson/aitm/issues/473)

## Scope

Exercise an installed-interface fixture for safe provider and activity records; validate ownership and keep unsupported activity unqualified.

Parent: #1. Core coordination: #2. State: Ready for Planning.

## Delivery

Integration owner: #15. Require verified sibling deliveries #14, #28, #233, #498, #499, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #8, #13.

## Children

- #14 · C13 · 4 h
- #15 · C14 · 3.5 h
- #28 · C23 · 3.5 h
- #233 · C80 · 3.5 h
- #498 · C90 · 3.5 h
- #499 · C92 · 3.5 h

Estimate: **21.5 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **40** · **P1/Feature** · **21.5 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP04**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Verified delivery

[Linked PR #549](https://github.com/kburson/aitm/pull/549) · [Verified delivery, sign-off and Agent Cost](retro/2026-11-27-delivery.md).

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
  },
  {
    "capability": null,
    "label": "Ready for Plan",
    "revision": "7244cd261d824b033a206029c49b630d5dd4f600f03389c6f1f06af162e4d73b",
    "state_id": "ready-for-plan",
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

