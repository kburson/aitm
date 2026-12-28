---
{
  "blocked-by": [
    35,
    501
  ],
  "blocking": [
    37,
    237,
    479,
    480,
    484,
    485,
    486,
    487,
    488,
    508
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-502.json",
    "draft.md",
    "plan/2026-11-28-pickup.md",
    "plan/2026-11-28-pr-583-branch-gates.json",
    "plan/2026-11-28-pr-583-delivery.json",
    "plan/2026-11-28-pr-583-hosted.json",
    "plan/2026-11-28-pr-583-native-link.json",
    "plan/2026-11-28-pr-583-premerge-verifier.json",
    "plan/2026-11-28-pr-583-readiness.json",
    "plan/2026-11-28-pr-583-source-sar.json",
    "plan/2026-11-28-pr-583-source-sar.md",
    "plan/2026-11-28-pr-583-verification.md",
    "plan/2026-11-28-pr-583-verifier.json",
    "retro/2026-11-28-delivery.md"
  ],
  "id": 502,
  "issue": "https://github.com/kburson/aitm/issues/502",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/005/502/events.jsonl#L1",
  "parent": 478,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C94] Material child-JIT change reconciliation",
  "trips": []
}
---

# [Core C94] Material child-JIT change reconciliation

[Issue](https://github.com/kburson/aitm/issues/502)

**GitHub issue:** [#502](https://github.com/kburson/aitm/issues/502)

## Current scope and parent

Parent: #478. Core coordination: #2. State: Ready for Planning.

`src/aitm_core/machine/jit_scope.py` · `evaluate_jit_scope(parent_entry, jit_record, reviews) -> ScopeResult`. `tests/unit/test_c94.py` passes a recorded in-scope adjustment and blocks independent scope, criteria, commitment, and ambiguity cases. A review of an earlier reconciled digest cannot pass.

**Integration owner.** Prepare the authorized slice resource if applicable. Require exact sibling deliveries #36, #75, #501, slice proof, and the applicable trunk gates before landing. The sibling-delivery set gates merge and is separate from native code prerequisites.

**Estimate:** 4 implementation agent-hours including verification and review. **Blocked by:** #35, #501.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **40** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #478 with scope entry **C94**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).


## Verified delivery

[Scoped JIT](plan/2026-11-28-pickup.md) · [Coordinator sign-off and Agent Cost](retro/2026-11-28-delivery.md) · [Native Linked PR #583](https://github.com/kburson/aitm/pull/583).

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

