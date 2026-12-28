---
{
  "blocked-by": [
    8,
    15,
    23,
    500
  ],
  "blocking": [],
  "children": [
    29,
    32,
    33,
    34,
    35
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-477.json",
    "draft.md",
    "plan/2026-11-27-pickup.md",
    "plan/2026-11-28-pr-573-branch-gates.json",
    "plan/2026-11-28-pr-573-delivery.json",
    "plan/2026-11-28-pr-573-ep08-composition.json",
    "plan/2026-11-28-pr-573-hosted.json",
    "plan/2026-11-28-pr-573-native-link.json",
    "plan/2026-11-28-pr-573-postmerge-verifier.json",
    "plan/2026-11-28-pr-573-premerge-verifier.json",
    "plan/2026-11-28-pr-573-readiness.json",
    "plan/2026-11-28-pr-573-source-sar.json",
    "plan/2026-11-28-pr-573-source-sar.md",
    "plan/2026-11-28-pr-573-verification.md",
    "plan/2026-11-28-pr-573-verifier.json",
    "retro/2026-11-28-delivery.md"
  ],
  "id": 477,
  "issue": "https://github.com/kburson/aitm/issues/477",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/477/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Design and plan review evidence",
  "trips": []
}
---

# [Epic] Core — Design and plan review evidence

[Issue](https://github.com/kburson/aitm/issues/477)

**GitHub issue:** [#477](https://github.com/kburson/aitm/issues/477)

## Scope

Reconstruct, import, and invalidate actual reviewed document bytes under the applicable policy.

Parent: #1. Core coordination: #2. State: Ready for Planning.

## Delivery

Integration owner: #35. Require verified sibling deliveries #29, #32, #33, #34, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #8, #15, #23, #500.

## Children

- #29 · C24 · 3 h
- #32 · C57 · 2.5 h
- #33 · C58 · 2.5 h
- #34 · C25 · 3 h
- #35 · C26 · 4 h

Estimate: **15 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **80** · **P1/Feature** · **15 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP08**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Active manual pickup

[Scoped pickup and evidence](plan/2026-11-27-pickup.md). This records manual bootstrap work without a runtime transition or implementation clock.


## Verified delivery

[Scoped JIT](plan/2026-11-27-pickup.md) · [Coordinator sign-off and Agent Cost](retro/2026-11-28-delivery.md) · [Native Linked PR #573](https://github.com/kburson/aitm/pull/573).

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

