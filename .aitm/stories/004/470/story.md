---
{
  "blocked-by": [
    83
  ],
  "blocking": [],
  "children": [
    3,
    4,
    5,
    6,
    7,
    8
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-470.json",
    "draft.md",
    "plan/2026-11-27-integration-pickup.md",
    "plan/2026-11-27-pr-529-grok-sar.md",
    "plan/2026-11-27-slice-admission.md",
    "retro/2026-11-27-delivery.md"
  ],
  "id": 470,
  "issue": "https://github.com/kburson/aitm/issues/470",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/470/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Core records and reducers",
  "trips": []
}
---

# [Epic] Core — Core records and reducers

[Issue](https://github.com/kburson/aitm/issues/470)

**GitHub issue:** [#470](https://github.com/kburson/aitm/issues/470)

## Scope

Install the package and replay typed records into deterministic state from a fixture.

Parent: #1. Core coordination: #2. State: Planning.

## Delivery

Integration owner: #8. Require verified sibling deliveries #3, #4, #5, #6, #7, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream prerequisite: #83 (completed).

## Children

- #3 · C01 · 3.5 h
- #4 · C02 · 2.5 h
- #5 · C03 · 3.5 h
- #6 · C54 · 3.5 h
- #7 · C55 · 3.5 h
- #8 · C56 · 3.5 h

Estimate: **20 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Planning** · rank **10** · **P1/Feature** · **20 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP01**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

[Integration pickup and branch](plan/2026-11-27-integration-pickup.md).

[Draft slice integration PR #529](https://github.com/kburson/aitm/pull/529) accumulates the independently delivered children. #8 owns trunk admission.

## Done

[PR #529](https://github.com/kburson/aitm/pull/529) · [Verified delivery, sign-off and Agent Cost](retro/2026-11-27-delivery.md). GitHub issue closed at 2026-11-27T10:18:49Z. Project #24 read back Done.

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

