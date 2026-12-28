---
{
  "blocked-by": [
    8,
    497
  ],
  "blocking": [],
  "children": [
    9,
    10,
    11,
    12,
    13
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-472.json",
    "draft.md",
    "plan/2026-11-27-integration-pickup-review-r1.md",
    "plan/2026-11-27-integration-pickup-review.md",
    "plan/2026-11-27-integration-pickup.md",
    "plan/2026-11-27-pr-541-composition.json",
    "plan/2026-11-27-pr-541-source-sar.md",
    "plan/2026-11-27-pr-545-sar-r1.md",
    "plan/2026-11-27-pr-545-sar-r2.md",
    "plan/2026-11-27-pr-545-sar.md",
    "plan/2026-11-27-pr-545-unit-floor-delivery.md",
    "plan/2026-11-27-pr-546-sar-r1.md",
    "plan/2026-11-27-pr-546-sar-r2.md",
    "plan/2026-11-27-pr-546-sar.md",
    "plan/2026-11-27-pr-546-unit-floor-delivery.md",
    "retro/2026-11-27-delivery.md"
  ],
  "id": 472,
  "issue": "https://github.com/kburson/aitm/issues/472",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/472/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Trusted Git story store",
  "trips": []
}
---

# [Epic] Core — Trusted Git story store

[Issue](https://github.com/kburson/aitm/issues/472)

**GitHub issue:** [#472](https://github.com/kburson/aitm/issues/472)

## Scope

Read and atomically write a pinned local store and refuse an untrusted fetch candidate.

Parent: #1. Core coordination: #2. State: Ready for Planning.

## Delivery

Integration owner: #13. Require verified sibling deliveries #9, #10, #11, #12, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #8, #497.

## Children

- #9 · C04 · 4 h
- #10 · C05 · 4 h
- #11 · C06 · 3.5 h
- #12 · C07 · 3.5 h
- #13 · C08 · 4 h

Estimate: **19 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **30** · **P1/Feature** · **19 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP03**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Integration resource

[Draft trunk PR #541](https://github.com/kburson/aitm/pull/541) is linked to the epic. The shared branch `codex/core-472-integration` was observed at `48666e85daf2bd3f42a3e09849603d0329e61cf8` against trunk `44ca79c17f80a657d6278cfd82cb988e8a19820a`. #13 owns the composed trunk delivery after verified #9 through #12 receipts.

## Verified delivery

[Linked PR #541](https://github.com/kburson/aitm/pull/541) · [Verified delivery, sign-off and Agent Cost](retro/2026-11-27-delivery.md). Verified trunk landing `ddaa65b225e54f91a9279fb59976ae6d45ced9df` via PR #541.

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

