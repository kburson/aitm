---
{
  "blocked-by": [
    14,
    42
  ],
  "blocking": [
    65,
    241,
    482,
    483,
    484,
    487,
    488,
    489,
    491,
    517
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-505.json",
    "draft.md",
    "plan/2026-11-28-505-selection-and-integration.md",
    "plan/2026-11-28-pr-604-branch-gates.json",
    "plan/2026-11-28-pr-604-delivery.json",
    "plan/2026-11-28-pr-604-hosted.json",
    "plan/2026-11-28-pr-604-premerge-verifier.json",
    "plan/2026-11-28-pr-604-selector-proof.txt",
    "plan/2026-11-28-pr-604-source-sar.json",
    "plan/2026-11-28-pr-604-source-sar.md",
    "plan/2026-11-28-pr-604-verifier-before-readiness.json",
    "retro/2026-11-28-505-aggregate-delivery.md",
    "retro/2026-11-28-505-leaf-delivery.md"
  ],
  "id": 505,
  "issue": "https://github.com/kburson/aitm/issues/505",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/005/505/events.jsonl#L1",
  "parent": 481,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C95] Test selection policy and execution receipt",
  "trips": []
}
---

# [Core C95] Test selection policy and execution receipt

[Issue](https://github.com/kburson/aitm/issues/505)

**GitHub issue:** [#505](https://github.com/kburson/aitm/issues/505)

## Current scope and parent

Parent: #481. Core coordination: #2. State: Done.

`src/aitm_core/verification/selection.py` · `resolve_test_selection(request, policy, registry) -> SelectionDecision`. `tests/integration/test_c95.py` binds selector obligations, policy and fallback to the exact capture. Prove baseline fallback and hold for unavailable and no successful fallback laundering for failed execution or invalid proof.

**Integration owner.** Prepare the authorized slice resource if applicable. Require exact sibling deliveries #42, #43, #44, slice proof, and the applicable trunk gates before landing. The sibling-delivery set gates merge and is separate from native code prerequisites.

**Estimate:** 4 implementation agent-hours including verification and review. **Blocked by:** #14, #42.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **40** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #481 with scope entry **C95**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Manual pickup

[Planning and aggregate proof basis](plan/2026-11-28-505-selection-and-integration.md).

## Selector leaf delivery

[Selector leaf PR #604](https://github.com/kburson/aitm/pull/604) · [Coordinator sign-off, exact receipts and Agent Cost](retro/2026-11-28-505-leaf-delivery.md).

## Verified trunk delivery

[Linked PR #600](https://github.com/kburson/aitm/pull/600) · [Coordinator sign-off, exact receipts and Agent Cost](retro/2026-11-28-505-aggregate-delivery.md).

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

