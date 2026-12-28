---
{
  "blocked-by": [
    38,
    76,
    503
  ],
  "blocking": [
    480,
    482,
    483,
    484,
    485,
    486,
    487,
    488
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-504.json",
    "draft.md",
    "plan/2026-11-28-pickup.md",
    "plan/2026-11-28-pr-584-branch-gates.json",
    "plan/2026-11-28-pr-584-delivery.json",
    "plan/2026-11-28-pr-584-hosted.json",
    "plan/2026-11-28-pr-584-native-link.json",
    "plan/2026-11-28-pr-584-premerge-verifier.json",
    "plan/2026-11-28-pr-584-readiness.json",
    "plan/2026-11-28-pr-584-source-sar.json",
    "plan/2026-11-28-pr-584-source-sar.md",
    "plan/2026-11-28-pr-584-verification.md",
    "plan/2026-11-28-pr-584-verifier.json",
    "retro/2026-11-28-delivery.md"
  ],
  "id": 504,
  "issue": "https://github.com/kburson/aitm/issues/504",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/005/504/events.jsonl#L1",
  "parent": 479,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C105] Integrate configured state transitions on trunk",
  "trips": []
}
---

# [Core C105] Integrate configured state transitions on trunk

[Issue](https://github.com/kburson/aitm/issues/504)

**GitHub issue:** [#504](https://github.com/kburson/aitm/issues/504)

## Current scope and parent

Parent: #479. Core coordination: #2. State: Ready for Planning.

Integration owner for configured transitions. Prove the composed loader, terminal/rework routing, and split through the transition route and its typed decision result. Review and land the slice on trunk.

**Integration owner.** Prepare the authorized slice resource if applicable. Require exact sibling deliveries #503, #37, #76, #38, slice proof, and the applicable trunk gates before landing. The sibling-delivery set gates merge and is separate from native code prerequisites.

**Estimate:** 2 implementation agent-hours including verification and review. **Blocked by:** #38, #76, #503.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **50** · **P1/S** · **2 agent-hours**. Design accepted for this manual workflow through issue #479 with scope entry **C105**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).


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

