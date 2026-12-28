---
{
  "blocked-by": [
    21,
    25,
    26,
    50,
    58,
    233
  ],
  "blocking": [
    235,
    236
  ],
  "children": [],
  "estimate": {
    "agent_hours": 4.0,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": "story.md",
    "size": "S",
    "source": null
  },
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-234.json",
    "plan/2026-12-08-c81.md",
    "plan/2026-12-08-dev-admission.json",
    "plan/2026-12-08-dev-admission.md",
    "plan/2026-12-08-planning-admission.json",
    "plan/2026-12-08-pr-1065-disposition.md",
    "plan/2026-12-08-pr-1065-hosted.json",
    "plan/2026-12-08-pr-1065-landing.json",
    "plan/2026-12-08-pr-1065-merged.json",
    "plan/2026-12-08-pr-1065-premerge-readback.json",
    "plan/2026-12-08-pr-1065-source-sar.json",
    "plan/2026-12-08-pr-1065-source-sar.md",
    "plan/2026-12-08-pr-1065-verifier-premerge.json",
    "plan/2026-12-08-review-admission.json",
    "plan/2026-12-08-review-admission.md",
    "retro/2026-12-08-234-agent-cost.md",
    "retro/2026-12-08-234-delivery.md",
    "retro/2026-12-08-234-native-completion.json"
  ],
  "id": 234,
  "issue": "https://github.com/kburson/aitm/issues/234",
  "kind": "story",
  "origin": ".aitm/stories/000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md",
  "parent": 485,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C81] Managed incarnation reservation and effect claims",
  "trips": []
}
---

# [Core C81] Managed incarnation reservation and effect claims

[Issue](https://github.com/kburson/aitm/issues/234)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#485](https://github.com/kburson/aitm/issues/485). Key: C81. Estimate: **4 h**. Blocked by: #21, #25, #26, #50, #58, #233.

Reserve or backfill exact target and incarnation at pickup. Separate published branch and draft effect claims and their ambiguity recovery. Do not accept provisioning CI as candidate proof. Verify a supported bootstrap commit has the same tree.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

[GitHub issue #234](https://github.com/kburson/aitm/issues/234) · [Parent #2](../../000/2/story.md) · Backlog.

## Scope

Stable resource identity and durable per-effect claims for pre-pickup, current session and terminal service roles.

**Estimate** 4 implementation agent-hours, P1/S, including fixture verification and independent source review. Recheck the four-hour bound at leaf JIT.

**Blocked by** [C16 / #21](../../000/21/story.md), [C20 / #25](../../000/25/story.md), [C22 / #26](../../000/26/story.md), [C43 / #50](../../000/50/story.md), [C64 / #58](../../000/58/story.md), [C80 / #233](../233/story.md).

**Blocking** [C82 / #235](../235/story.md), [C84 / #236](../236/story.md).

**Owned areas** src/aitm_core/managed/incarnations.py and claims.py; packages/aitm-core/tests/integration/test_c81.py.

## Acceptance criteria

- [ ] Reuse the C64 two-clone fixture. Race different operation and incarnation proposals for one permanent story/repository/role. One CAS slot wins. Ordinary rebind keeps the incarnation and fences the old session. Duplicate effects share one claim, unsent claims emit zero writes, and sent ambiguous effects hold until positive adoption or proven safe replay. Reject foreign lookalikes and same-ref/OID reuse while the old request can land.
- [ ] Run the named Core test module and affected contracts, then retain exact review and delivery evidence under the leaf's applicable plan.

[Accepted parent amendment](../../000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md) · [Child reconciliation](../../000/2/plan/2026-11-11-2-governed-pr-lifecycle-reconciliation.md#c81).

The leaf's own applicable Design, Plan, JIT and pickup authority are separate.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **10** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #485 with scope entry **C81**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Planning admission — 2026-12-08

[Implementation plan](plan/2026-12-08-c81.md) · [Native readback](plan/2026-12-08-planning-admission.json).

## Dev admission — 2026-12-08

[Dev admission](plan/2026-12-08-dev-admission.md).

## In review admission — 2026-12-08

[Admission record](plan/2026-12-08-review-admission.md) · [Native readback](plan/2026-12-08-review-admission.json).

## Verified delivery — 2026-12-08

[Delivery evidence](retro/2026-12-08-234-delivery.md) · [Agent Cost](retro/2026-12-08-234-agent-cost.md).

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
{
  "decomposition": {
    "agent_hours": 4.0,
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

