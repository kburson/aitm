---
{
  "blocked-by": [
    82,
    234
  ],
  "blocking": [
    237,
    240
  ],
  "children": [],
  "estimate": {
    "agent_hours": 3.0,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": "story.md",
    "size": "S",
    "source": null
  },
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-235.json",
    "plan/2026-12-08-c82.md",
    "plan/2026-12-08-dev-admission.json",
    "plan/2026-12-08-dev-admission.md",
    "plan/2026-12-08-planning-admission.json",
    "plan/2026-12-08-pr-1067-disposition.md",
    "plan/2026-12-08-pr-1067-first-source-sar.json",
    "plan/2026-12-08-pr-1067-first-source-sar.md",
    "plan/2026-12-08-pr-1067-hosted.json",
    "plan/2026-12-08-pr-1067-landing.json",
    "plan/2026-12-08-pr-1067-merged.json",
    "plan/2026-12-08-pr-1067-premerge-readback.json",
    "plan/2026-12-08-pr-1067-review-return.md",
    "plan/2026-12-08-pr-1067-source-sar.json",
    "plan/2026-12-08-pr-1067-source-sar.md",
    "plan/2026-12-08-pr-1067-verifier-premerge.json",
    "plan/2026-12-08-review-admission.json",
    "plan/2026-12-08-review-admission.md",
    "plan/2026-12-08-review-retry-admission.json",
    "plan/2026-12-08-review-retry-admission.md",
    "plan/2026-12-08-review-return-admission.json",
    "retro/2026-12-08-235-agent-cost.md",
    "retro/2026-12-08-235-delivery.md",
    "retro/2026-12-08-235-native-completion.json"
  ],
  "id": 235,
  "issue": "https://github.com/kburson/aitm/issues/235",
  "kind": "story",
  "origin": ".aitm/stories/000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md",
  "parent": 485,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C82] Explicit target backfill for graduated stories",
  "trips": []
}
---

# [Core C82] Explicit target backfill for graduated stories

[Issue](https://github.com/kburson/aitm/issues/235)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#485](https://github.com/kburson/aitm/issues/485). Key: C82. Estimate: **3 h**. Blocked by: #82, #234.

Reserve or backfill exact target and incarnation at pickup. Separate published branch and draft effect claims and their ambiguity recovery. Do not accept provisioning CI as candidate proof. Verify a supported bootstrap commit has the same tree.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

[GitHub issue #235](https://github.com/kburson/aitm/issues/235) · [Parent #2](../../000/2/story.md) · Backlog.

## Scope

Published target backfill entry point independent of branch creation, with deterministic read-set and validation.

**Estimate** 3 implementation agent-hours, P1/S, including fixture verification and independent source review. Recheck the four-hour bound at leaf JIT.

**Blocked by** [C75 / #82](../../000/82/story.md), [C81 / #234](../234/story.md).

**Blocking** [C83 / #237](../237/story.md), [C87 / #240](../240/story.md).

**Owned areas** src/aitm_core/managed/targets.py; packages/aitm-core/tests/integration/test_c82.py.

## Acceptance criteria

- [ ] Exercise authorized publication for an existing numbered story. Resolve the literal repository/ref and optional target incarnation. Deny unauthorized, absent, self, sibling, stale and implicit-default substitutions. Identical backfill is replay-safe and an ambiguous old target leaves provisioning pending.
- [ ] Run the named Core test module and affected contracts, then retain exact review and delivery evidence under the leaf's applicable plan.

[Accepted parent amendment](../../000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md) · [Child reconciliation](../../000/2/plan/2026-11-11-2-governed-pr-lifecycle-reconciliation.md#c82).

The leaf's own applicable Design, Plan, JIT and pickup authority are separate.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **20** · **P1/S** · **3 agent-hours**. Design accepted for this manual workflow through issue #485 with scope entry **C82**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Planning admission — 2026-12-08

[Admission record](plan/2026-12-08-c82.md) · [Native readback](plan/2026-12-08-planning-admission.json).

## Dev admission — 2026-12-08

[Admission record](plan/2026-12-08-dev-admission.md) · [Native readback](plan/2026-12-08-dev-admission.json).

## In review admission — 2026-12-08

[Admission record](plan/2026-12-08-review-admission.md) · [Native readback](plan/2026-12-08-review-admission.json).

## Dev admission — 2026-12-08

[Admission record](plan/2026-12-08-pr-1067-review-return.md) · [Native readback](plan/2026-12-08-review-return-admission.json).

## In review admission — 2026-12-08

[Admission record](plan/2026-12-08-review-retry-admission.md) · [Native readback](plan/2026-12-08-review-retry-admission.json).

## Verified delivery — 2026-12-08

[Delivery evidence](retro/2026-12-08-235-delivery.md) · [Agent Cost](retro/2026-12-08-235-agent-cost.md).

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
    "agent_hours": 3.0,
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

