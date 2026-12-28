---
{
  "blocked-by": [
    26,
    27,
    37,
    40,
    58,
    64,
    75,
    79,
    80
  ],
  "blocking": [
    66,
    69,
    235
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
    "attachments/timing/native-model-recovery-20261209-82.json",
    "draft.md",
    "plan/2026-12-08-current-base-pickup.md",
    "plan/2026-12-08-pr-1061-close-after.json",
    "plan/2026-12-08-pr-1061-delivery.json",
    "plan/2026-12-08-pr-1061-disposition.md",
    "plan/2026-12-08-pr-1061-github-landing.json",
    "plan/2026-12-08-pr-1061-native-readiness.json",
    "plan/2026-12-08-pr-1061-source-sar.json",
    "plan/2026-12-08-pr-1061-source-sar.md",
    "plan/2026-12-08-pr-1061-verifier-premerge.json",
    "retro/2026-12-08-82-agent-cost.md"
  ],
  "id": 82,
  "issue": "https://github.com/kburson/aitm/issues/82",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "parent": 484,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C75] Plan-entry graduation and provenance reconciliation",
  "trips": []
}
---

# [Core C75] Plan-entry graduation and provenance reconciliation

[Issue](https://github.com/kburson/aitm/issues/82)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#484](https://github.com/kburson/aitm/issues/484). Key: C75. Estimate: **3.5 h**. Blocked by: #26, #27, #37, #40, #58, #64, #75, #79, #80.

Keep attempts and phase estimates. Freeze parent plan digest and child entry fields needed at pickup. Reconcile existing child identities and source provenance if parent entry changes. C93/C94 own evaluation and the peer-review threshold.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

**GitHub issue:** [kburson/aitm#82](https://github.com/kburson/aitm/issues/82) · **Parent:** [#2](../2/story.md) · **State:** Backlog.

**Separate full-file validation completed:** the core design and parent implementation plan passed separately authorized native XPR, with complete actual input retrieval verified in every round. [Plan validation](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/review-manifest.md). The historical procedure limitation is retained in its audit and resolved by these new records. This does not establish leaf Design/Plan/JIT acceptance or implementation authority.

## User story

As a developer delivering aitm-core, I want the bounded C75 capability and proof below so the accepted core design can be delivered with auditable dependencies and acceptance evidence.

## Scope and estimate rationale

This is a 3.5 implementation agent-hour, P1/S leaf from the [accepted parent plan](../2/plan/core-implementation-plan.md#c75-plan-entry-graduation-and-provenance-reconciliation). S is the bounded ≤4 h scope; P1 follows the foundational core priority. The estimate includes local verification and source review, reuses delivered prerequisite contracts, and is not measured actuals or a calendar promise. Resplit/review at JIT if the cap is not defensible; expansion is not planned overflow.

**Blocked by:** [C72 / #75](../75/story.md), [C21 / #27](../27/story.md), [C22 / #26](../26/story.md), [C28 / #37](../37/story.md), [C31 / #40](../40/story.md), [C64 / #58](../58/story.md), [C63 / #64](../64/story.md), [C76 / #79](../79/story.md), [C79 / #80](../80/story.md).

**Blocking:** [C67 / #66](../66/story.md), [C59 / #69](../69/story.md), [C82 / #235](../../002/235/story.md).

Dependencies include shared-file serialization. Required interfaces and evidence must actually be delivered; a closed issue alone is insufficient. This is an ordinary child, not an expansion. [Execution order and independent work](../2/plan/leaf-stories.md).

## Accepted decomposition excerpt

This exact parent section is input to the leaf's later own Design/Plan/JIT, not an acceptance of those documents.

**Estimate:** 3.5 h · **Depends on:** C72, C21, C22, C28, C31, C64, C63, C76, C79 · **Parent:** #2 · **Priority/size:** P1/S.

**Mandatory shared-file predecessors:** C22, C79. These are included in Depends on and must be carried into the leaf issue graph.

**Touched files:** src/aitm_core/decompose.py; src/aitm_core/graduation.py; src/aitm_core/cli/decompose.py; src/aitm_core/services.py; packages/aitm-core/tests/integration/test_c75.py.

**Consumes:** delivered contracts from the listed dependencies. **Produces:** `decompose(epic, entry, expected_plan) -> GraduationResult; reconcile_decomposition(child, expected_source, proposed_source) -> OperationResult`. Domain request/result records live with this producer and reference the shared typed contracts above.

- [ ] **Test first:** test_decompose_once uses C64's shared-store harness and actual installed decompose --entry --expected-plan. C72 freezes typed source and C20/C21/C22 reserve/issue/finalize one Backlog child per parent/key with explicit kind, reciprocal parent and decomposition estimate, no draft creation. Two clones/lost ACK/retry after plan revision cannot issue a second child; changed source is retained pending reconciliation. Resolve descriptor dependency keys to permanent IDs via cycle-checked links; unresolved required entries remain visible blockers. test_decomposition_reconcile retains old/new scope and identities, applies explicit scoped reconciliation and invalidates affected description/design/plan applicability; it cannot invent renewed acceptance or auto-overwrite authored files. Own leaf design and explicit Refine estimate are still required. Prove ordinary graduation uses the same generic source predicate and that a missing plan-source adapter returns unavailable before dispatch. Register the C72 applicability service and production source route at the listed sites.
- [ ] **Implement:** the named contract and owned adapter within these paths; keep source preparation, authority, publication and effective evidence distinct.
- [ ] **Verify and retain:** run `uv run --package aitm-core pytest packages/aitm-core/tests/integration/test_c75.py -q` to PASS plus affected contract suites and Ruff; complete source review/delivery evidence under the common cycle.

**Risk/boundary:** 3.5 h integrates already tested descriptor, allocator, relations and publication contracts using C64 fixtures; no new allocator or inherited review mechanism. It lands after C63 to serialize services/graduation wiring, before CLI/release qualification.

## JIT reminders and likely defects

Retain every negative assertion under Test first; these identify likely failure cases, not just the nominal path. Risk boundary: 3.5 h integrates already tested descriptor, allocator, relations and publication contracts using C64 fixtures; no new allocator or inherited review mechanism. It lands after C63 to serialize services/graduation wiring, before CLI/release qualification.

Pin current source/prerequisite deliveries before Develop, follow the common plan verification/source-review/delivery cycle and preserve exact touched-path ownership.

## Bootstrap provenance

Created from accepted epic decomposition under the owner's scoped planning authority. GitHub issue creation: `2026-11-09T13:42:14Z`; local bootstrap record: `2026-11-09T13:53:09Z`. No unavailable core command, leaf acceptance, runtime guard, JIT, implementation clock or delivery is claimed. The initial epic Refine estimate remains unchanged.

## Current decomposition reconciliation — 2026-11-09

The current accepted parent section is published `bd4adf06c90fcf02bf0930bbdec5d477aa951740`, full-plan SHA-256 `19b607f81a82ce7680339abab2adbd96ca91351c229c9bcf4dc2c0fc89d887b8`, section SHA-256 `f165431a5c590a27f3fedaac03ea5dc3d4998e6271999343b83e9fc9b3f6888e`. This record and GitHub issue keep the same permanent identity. Estimate and dependency revisions are manual bootstrap planning facts; no native reconcile/transition or runtime acceptance is asserted. [Reconciliation receipt](../2/plan/leaf-reconciliation-receipt.json).

[Design phase retrospective](../2/design/reviews/xpr-2026-11-09-core-design-fullfile/retrospective.md) and [plan phase retrospective](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/retrospective.md) review the planning work, not this leaf's future Review→Done sign-off.

<!-- aitm-core-lifecycle-reconciliation -->
## Governed PR lifecycle amendment

This leaf supplies a prerequisite interface to the managed lifecycle amendment.

New dependent leaves [C82 / #235](../../002/235/story.md).

[Amendment reconciliation](../2/plan/2026-11-11-2-governed-pr-lifecycle-reconciliation.md). This is a Backlog planning update.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **50** · **P1/S** · **3.5 agent-hours**. Design accepted for this manual workflow through issue #484 with scope entry **C75**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## EP15 delivery

[Linked PR #1061](https://github.com/kburson/aitm/pull/1061) · [Delivery receipt](plan/2026-12-08-pr-1061-delivery.json) · [Agent Cost](retro/2026-12-08-82-agent-cost.md).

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

