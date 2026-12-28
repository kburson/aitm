---
{
  "blocked-by": [
    15,
    23,
    27,
    35,
    497,
    500,
    502
  ],
  "blocking": [],
  "children": [
    37,
    38,
    76,
    503,
    504
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-479.json",
    "draft.md",
    "plan/2026-11-28-pickup.md",
    "plan/2026-11-28-pr-584-branch-gates.json",
    "plan/2026-11-28-pr-584-composed-proof.json",
    "plan/2026-11-28-pr-584-delivery.json",
    "plan/2026-11-28-pr-584-ep10-composition.json",
    "plan/2026-11-28-pr-584-hosted.json",
    "plan/2026-11-28-pr-584-native-link.json",
    "plan/2026-11-28-pr-584-postmerge-verifier.json",
    "plan/2026-11-28-pr-584-premerge-verifier.json",
    "plan/2026-11-28-pr-584-readiness.json",
    "plan/2026-11-28-pr-584-source-sar.json",
    "plan/2026-11-28-pr-584-source-sar.md",
    "plan/2026-11-28-pr-584-verification.md",
    "plan/2026-11-28-pr-584-verifier.json",
    "retro/2026-11-28-delivery.md"
  ],
  "id": 479,
  "issue": "https://github.com/kburson/aitm/issues/479",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/479/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Configured state transitions",
  "trips": []
}
---

# [Epic] Core — Configured state transitions

[Issue](https://github.com/kburson/aitm/issues/479)

**GitHub issue:** [#479](https://github.com/kburson/aitm/issues/479)

## Scope

Load two differently shaped workflows and prove typed guards, directives, terminal routes and split/recovery destinations.

Parent: #1. Core coordination: #2. State: Ready for Planning.

## Delivery

Integration owner: #504. Require verified sibling deliveries #503, #37, #76, #38, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #15, #23, #27, #35, #497, #500, #502.

## Children

- #503 · C91 · 4 h
- #37 · C28 · 4 h
- #76 · C71 · 3.5 h
- #38 · C29 · 4 h
- #504 · C105 · 2 h

Estimate: **17.5 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **100** · **P1/Feature** · **17.5 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP10**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).


## Verified delivery

[Scoped JIT](plan/2026-11-28-pickup.md) · [Coordinator sign-off and Agent Cost](retro/2026-11-28-delivery.md) · [Native Linked PR #584](https://github.com/kburson/aitm/pull/584).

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

