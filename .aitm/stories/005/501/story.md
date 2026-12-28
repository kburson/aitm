---
{
  "blocked-by": [
    35,
    36,
    75
  ],
  "blocking": [
    502
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-501.json",
    "draft.md",
    "plan/2026-11-28-pickup.md",
    "plan/2026-11-28-pr-582-branch-gates.json",
    "plan/2026-11-28-pr-582-delivery.json",
    "plan/2026-11-28-pr-582-hosted.json",
    "plan/2026-11-28-pr-582-native-link.json",
    "plan/2026-11-28-pr-582-premerge-verifier.json",
    "plan/2026-11-28-pr-582-readiness.json",
    "plan/2026-11-28-pr-582-source-sar.json",
    "plan/2026-11-28-pr-582-source-sar.md",
    "plan/2026-11-28-pr-582-verification.md",
    "plan/2026-11-28-pr-582-verifier.json",
    "retro/2026-11-28-delivery.md"
  ],
  "id": 501,
  "issue": "https://github.com/kburson/aitm/issues/501",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/005/501/events.jsonl#L1",
  "parent": 478,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C93] Standalone, epic and child-JIT basis evaluator",
  "trips": []
}
---

# [Core C93] Standalone, epic and child-JIT basis evaluator

[Issue](https://github.com/kburson/aitm/issues/501)

**GitHub issue:** [#501](https://github.com/kburson/aitm/issues/501)

## Current scope and parent

Parent: #478. Core coordination: #2. State: Ready for Planning.

`src/aitm_core/machine/pickup_basis.py` · `evaluate_pickup_basis(snapshot, request) -> PickupBasisResult`. `tests/integration/test_c93.py` distinguishes standalone, epic, and child JIT, binds the current reviewed parent entry and source, and rejects a stale or wrong parent entry.

**Estimate:** 3.5 implementation agent-hours including verification and review. **Blocked by:** #35, #36, #75.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **30** · **P1/S** · **3.5 agent-hours**. Design accepted for this manual workflow through issue #478 with scope entry **C93**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).


## Scoped manual pickup and verified delivery

[Scoped JIT](plan/2026-11-28-pickup.md) · [Coordinator sign-off and Agent Cost](retro/2026-11-28-delivery.md) · [Native Linked PR #582](https://github.com/kburson/aitm/pull/582).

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

