---
{
  "blocked-by": [
    8,
    13,
    15
  ],
  "blocking": [],
  "children": [
    16,
    17,
    18,
    23
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-474.json",
    "draft.md",
    "plan/2026-11-27-pickup.md",
    "plan/2026-11-27-pr-555-composition.json",
    "plan/2026-11-27-pr-555-source-sar.md",
    "plan/2026-11-27-pr-555-verifier.json",
    "retro/2026-11-27-delivery.md"
  ],
  "id": 474,
  "issue": "https://github.com/kburson/aitm/issues/474",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/474/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Store readback and publication recovery",
  "trips": []
}
---

# [Epic] Core — Store readback and publication recovery

[Issue](https://github.com/kburson/aitm/issues/474)

**GitHub issue:** [#474](https://github.com/kburson/aitm/issues/474)

## Scope

Show a deterministic fresh-clone view, lost-publish recovery and forward-only repair.

Parent: #1. Core coordination: #2. State: Done.

## Delivery

Integration owner: #23. Require verified sibling deliveries #16, #17, #18, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #8, #13, #15.

## Children

- #16 · C15 · 2.5 h
- #23 · C18 · 4 h
- #17 · C09 · 4 h
- #18 · C10 · 4 h

Estimate: **14.5 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **50** · **P1/Feature** · **14.5 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP05**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Delivered on November 27, 2026

Linked PR [#555](https://github.com/kburson/aitm/pull/555). Exact reviewed trunk landing `2f5a1f7bf5d33b54cc24dd376d9ee1f377568699`. [Delivery sign-off and Agent Cost](retro/2026-11-27-delivery.md).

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

