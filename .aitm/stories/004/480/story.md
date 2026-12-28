---
{
  "blocked-by": [
    13,
    15,
    23,
    27,
    500,
    502,
    504
  ],
  "blocking": [],
  "children": [
    30,
    31,
    39,
    40,
    41,
    590,
    594,
    595
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-480.json",
    "draft.md",
    "plan/2026-11-28-480-spike-native-readback.json",
    "plan/2026-11-28-graduation-prerequisite-native-readback.json",
    "plan/2026-11-28-graduation-prerequisite-proposal.md",
    "plan/2026-11-28-graduation-prerequisite-scope-review.md",
    "plan/2026-11-28-pickup.md",
    "plan/2026-11-28-pr-589-branch-gates.json",
    "plan/2026-11-28-pr-589-composition.json",
    "plan/2026-11-28-pr-589-delivery.json",
    "plan/2026-11-28-pr-589-hosted.json",
    "plan/2026-11-28-pr-589-premerge-verifier.json",
    "plan/2026-11-28-pr-589-source-sar.json",
    "plan/2026-11-28-pr-589-source-sar.md",
    "plan/2026-11-28-pr-589-trunk-push.json",
    "plan/2026-11-28-pr-589-verifier-before-readiness.json",
    "retro/2026-11-28-480-delivery.md"
  ],
  "id": 480,
  "issue": "https://github.com/kburson/aitm/issues/480",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/480/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Attempt control and verification preparation",
  "trips": []
}
---

# [Epic] Core — Attempt control and verification preparation

[Issue](https://github.com/kburson/aitm/issues/480)

**GitHub issue:** [#480](https://github.com/kburson/aitm/issues/480)

## Scope

Fence a stopped attempt, prove single-use admission, and prepare exact captured inputs offline.

Parent: #1. Core coordination: #2. State: Done.

## Delivery

Integration owner: #31. Require verified sibling deliveries #590, #39, #40, #41, #30, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #13, #15, #23, #27, #500, #502, #504.

## Children

- #590 · C21/C22 prerequisite · 3.5 h
- #39 · C30 · 4 h
- #40 · C31 · 4 h
- #41 · C32 · 3.5 h
- #30 · C33 · 3 h
- #31 · C34 · 3.5 h

Estimate: **21.5 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **110** · **P1/Feature** · **18 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP11**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Reviewed graduation prerequisite

The delivery order is #590, #39, #40, #41, #30 and #31. The native epic estimate is 21.5 agent-hours. [Accepted C21/C22 prerequisite plan](https://github.com/kburson/aitm/blob/b4755b0c1c7c4a9c091238efb0d2c8efde9de492/.aitm/stories/004/480/plan/2026-11-28-graduation-prerequisite-proposal.md).

## EP11 research and prerequisite

The verified order is #590, #39, #594, #595, #40, #41, #30, #31. [#594](../../005/594/story.md) investigates the authority and recovery boundaries across all original children at rank 14. [#595](../../005/595/story.md) holds rank 15 and blocks #40. Claude Opus 5.5 and Grok 4.7 independently accepted the spike, and #595 landed before #40 resumed. [Exact acceptance and Agent Cost](../../005/594/retro/2026-11-28-594-acceptance.md) · [Rank-15 delivery and Agent Cost](../../005/595/retro/2026-11-28-595-delivery.md). The previously accepted 21.5-hour implementation baseline remains the estimate of the earlier scope.

#31 keeps aggregate admission ownership. Include the accepted spike receipt and the exact #595 production landing with the prior child evidence when qualifying the composed tree. [Native rank and dependency readback](plan/2026-11-28-480-spike-native-readback.json).

## Verified trunk delivery

[Linked PR #589](https://github.com/kburson/aitm/pull/589) · [Coordinator sign-off, exact receipts and Agent Cost](retro/2026-11-28-480-delivery.md).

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

