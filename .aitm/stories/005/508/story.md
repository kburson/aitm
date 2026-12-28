---
{
  "blocked-by": [
    63,
    237,
    502
  ],
  "blocking": [
    240,
    486,
    489,
    490,
    513
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-508.json",
    "draft.md",
    "plan/2026-12-08-aggregate-correction-review-admission.json",
    "plan/2026-12-08-aggregate-correction-review-admission.md",
    "plan/2026-12-08-aggregate-return-admission.json",
    "plan/2026-12-08-aggregate-return.md",
    "plan/2026-12-08-c96.md",
    "plan/2026-12-08-composition-return-admission.json",
    "plan/2026-12-08-composition-return.md",
    "plan/2026-12-08-correction-review-admission.json",
    "plan/2026-12-08-correction-review-admission.md",
    "plan/2026-12-08-dev-admission.json",
    "plan/2026-12-08-dev-admission.md",
    "plan/2026-12-08-planning-admission.json",
    "plan/2026-12-08-pr-1070-disposition.md",
    "plan/2026-12-08-pr-1070-first-source-sar.json",
    "plan/2026-12-08-pr-1070-first-source-sar.md",
    "plan/2026-12-08-pr-1070-hosted.json",
    "plan/2026-12-08-pr-1070-landing.json",
    "plan/2026-12-08-pr-1070-merged.json",
    "plan/2026-12-08-pr-1070-premerge-readback.json",
    "plan/2026-12-08-pr-1070-review-return.md",
    "plan/2026-12-08-pr-1070-source-sar.json",
    "plan/2026-12-08-pr-1070-source-sar.md",
    "plan/2026-12-08-pr-1070-verifier-premerge.json",
    "plan/2026-12-08-pr-1071-disposition.md",
    "plan/2026-12-08-pr-1071-hosted.json",
    "plan/2026-12-08-pr-1071-landing.json",
    "plan/2026-12-08-pr-1071-merged.json",
    "plan/2026-12-08-pr-1071-premerge-readback.json",
    "plan/2026-12-08-pr-1071-source-sar.json",
    "plan/2026-12-08-pr-1071-source-sar.md",
    "plan/2026-12-08-pr-1071-verifier-premerge.json",
    "plan/2026-12-08-pr-1072-disposition.md",
    "plan/2026-12-08-pr-1072-hosted.json",
    "plan/2026-12-08-pr-1072-landing.json",
    "plan/2026-12-08-pr-1072-merged.json",
    "plan/2026-12-08-pr-1072-premerge-readback.json",
    "plan/2026-12-08-pr-1072-source-sar.json",
    "plan/2026-12-08-pr-1072-source-sar.md",
    "plan/2026-12-08-pr-1072-verifier-premerge.json",
    "plan/2026-12-08-review-admission.json",
    "plan/2026-12-08-review-admission.md",
    "plan/2026-12-08-review-retry-admission.json",
    "plan/2026-12-08-review-retry-admission.md",
    "plan/2026-12-08-review-return-admission.json",
    "retro/2026-12-08-508-agent-cost.md",
    "retro/2026-12-08-508-delivery.md",
    "retro/2026-12-08-508-native-completion.json"
  ],
  "id": 508,
  "issue": "https://github.com/kburson/aitm/issues/508",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/005/508/events.jsonl#L1",
  "parent": 485,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C96] Provision an integration resource in Plan",
  "trips": []
}
---

# [Core C96] Provision an integration resource in Plan

[Issue](https://github.com/kburson/aitm/issues/508)

**GitHub issue:** [#508](https://github.com/kburson/aitm/issues/508)

## Current scope and parent

Parent: #485. Core coordination: #2. State: Ready for Planning.

`src/aitm_core/managed/integration_resource.py` · `prepare_integration_resource(request) -> ResourceResult`. `tests/integration/test_c96.py` proves the qualified owner can provision an exact Plan-bound resource without child deliveries or an attempt clock, safely unlock child pickup, and reconcile the same role/claim on restart.

**Integration owner.** Prepare the authorized slice resource if applicable. Require exact sibling deliveries #234, #235, #236, #237, #509, slice proof, and the applicable trunk gates before landing. The sibling-delivery set gates merge and is separate from native code prerequisites.

**Estimate:** 4 implementation agent-hours including verification and review. **Blocked by:** #63, #237, #502.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **60** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #485 with scope entry **C96**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Planning admission — 2026-12-08

[Admission record](plan/2026-12-08-c96.md) · [Native readback](plan/2026-12-08-planning-admission.json).

## Dev admission — 2026-12-08

[Admission record](plan/2026-12-08-dev-admission.md) · [Native readback](plan/2026-12-08-dev-admission.json).

## In review admission — 2026-12-08

[Admission record](plan/2026-12-08-review-admission.md) · [Native readback](plan/2026-12-08-review-admission.json).

## Dev admission — 2026-12-08

[Admission record](plan/2026-12-08-pr-1070-review-return.md) · [Native readback](plan/2026-12-08-review-return-admission.json).

## In review admission — 2026-12-08

[Admission record](plan/2026-12-08-review-retry-admission.md) · [Native readback](plan/2026-12-08-review-retry-admission.json).

## Dev admission — 2026-12-08

[Admission record](plan/2026-12-08-composition-return.md) · [Native readback](plan/2026-12-08-composition-return-admission.json).

## In review admission — 2026-12-08

[Admission record](plan/2026-12-08-correction-review-admission.md) · [Native readback](plan/2026-12-08-correction-review-admission.json).

## Dev admission — 2026-12-08

[Admission record](plan/2026-12-08-aggregate-return.md) · [Native readback](plan/2026-12-08-aggregate-return-admission.json).

## In review admission — 2026-12-08

[Admission record](plan/2026-12-08-aggregate-correction-review-admission.md) · [Native readback](plan/2026-12-08-aggregate-correction-review-admission.json).

## Verified delivery — 2026-12-08

[Delivery evidence](retro/2026-12-08-508-delivery.md) · [Agent Cost](retro/2026-12-08-508-agent-cost.md).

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

