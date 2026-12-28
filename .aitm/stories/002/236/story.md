---
{
  "blocked-by": [
    234
  ],
  "blocking": [
    237,
    241
  ],
  "children": [],
  "estimate": {
    "agent_hours": 3.5,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": "story.md",
    "size": "S",
    "source": null
  },
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-236.json",
    "plan/2026-12-08-c84.md",
    "plan/2026-12-08-dev-admission.json",
    "plan/2026-12-08-dev-admission.md",
    "plan/2026-12-08-planning-admission.json",
    "plan/2026-12-08-pr-1068-disposition.md",
    "plan/2026-12-08-pr-1068-first-source-sar.json",
    "plan/2026-12-08-pr-1068-first-source-sar.md",
    "plan/2026-12-08-pr-1068-hosted.json",
    "plan/2026-12-08-pr-1068-landing.json",
    "plan/2026-12-08-pr-1068-merged.json",
    "plan/2026-12-08-pr-1068-premerge-readback.json",
    "plan/2026-12-08-pr-1068-review-return.md",
    "plan/2026-12-08-pr-1068-source-sar.json",
    "plan/2026-12-08-pr-1068-source-sar.md",
    "plan/2026-12-08-pr-1068-verifier-premerge.json",
    "plan/2026-12-08-review-admission.json",
    "plan/2026-12-08-review-admission.md",
    "plan/2026-12-08-review-retry-admission.json",
    "plan/2026-12-08-review-retry-admission.md",
    "plan/2026-12-08-review-return-admission.json",
    "retro/2026-12-08-236-agent-cost.md",
    "retro/2026-12-08-236-delivery.md",
    "retro/2026-12-08-236-native-completion.json"
  ],
  "id": 236,
  "issue": "https://github.com/kburson/aitm/issues/236",
  "kind": "story",
  "origin": ".aitm/stories/000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md",
  "parent": 485,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C84] Dependent admission and retirement fence",
  "trips": []
}
---

# [Core C84] Dependent admission and retirement fence

[Issue](https://github.com/kburson/aitm/issues/236)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#485](https://github.com/kburson/aitm/issues/485). Key: C84. Estimate: **3.5 h**. Blocked by: #234.

Retain the historical deliverable and proof where they remain applicable. Apply the parent, estimate, and dependencies in this section.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

[GitHub issue #236](https://github.com/kburson/aitm/issues/236) · [Parent #2](../../000/2/story.md) · Backlog.

## Scope

A shared order for parent-incarnation admissions and retirement, consumed by provisioning, retarget and terminal cleanup.

**Estimate** 3.5 implementation agent-hours, P1/S, including fixture verification and independent source review. Recheck the four-hour bound at leaf JIT.

**Blocked by** [C81 / #234](../234/story.md).

**Blocking** [C83 / #237](../237/story.md), [C88 / #241](../241/story.md).

**Owned areas** src/aitm_core/managed/retirement_fence.py; packages/aitm-core/tests/integration/test_c84.py.

## Acceptance criteria

- [ ] Race child provisioning, reparent and retarget against retirement at an unchanged parent OID. A winning dependent holds the ref and a winning fence rejects later dependency admission. In-flight or uncontrolled host routes remain pending. Restart reproduces the same admission order.
- [ ] Run the named Core test module and affected contracts, then retain exact review and delivery evidence under the leaf's applicable plan.

[Accepted parent amendment](../../000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md) · [Child reconciliation](../../000/2/plan/2026-11-11-2-governed-pr-lifecycle-reconciliation.md#c84).

The leaf's own applicable Design, Plan, JIT and pickup authority are separate.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **30** · **P1/S** · **3.5 agent-hours**. Design accepted for this manual workflow through issue #485 with scope entry **C84**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Planning admission — 2026-12-08

[Admission record](plan/2026-12-08-c84.md) · [Native readback](plan/2026-12-08-planning-admission.json).

## Dev admission — 2026-12-08

[Admission record](plan/2026-12-08-dev-admission.md) · [Native readback](plan/2026-12-08-dev-admission.json).

## In review admission — 2026-12-08

[Admission record](plan/2026-12-08-review-admission.md) · [Native readback](plan/2026-12-08-review-admission.json).

## Dev admission — 2026-12-08

[Admission record](plan/2026-12-08-pr-1068-review-return.md) · [Native readback](plan/2026-12-08-review-return-admission.json).

## In review admission — 2026-12-08

[Admission record](plan/2026-12-08-review-retry-admission.md) · [Native readback](plan/2026-12-08-review-retry-admission.json).

## Verified delivery — 2026-12-08

[Delivery evidence](retro/2026-12-08-236-delivery.md) · [Agent Cost](retro/2026-12-08-236-agent-cost.md).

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
{
  "decomposition": {
    "agent_hours": 3.5,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": "story.md",
    "size": "S",
    "source": null
  }
}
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

