---
{
  "blocked-by": [
    5,
    6
  ],
  "blocking": [
    53
  ],
  "children": [],
  "estimate": {
    "agent_hours": 2.5,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": "story.md",
    "size": "S",
    "source": null
  },
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-78.json",
    "draft.md",
    "plan/2026-12-08-c77.md",
    "plan/2026-12-08-dev-admission.json",
    "plan/2026-12-08-dev-admission.md",
    "plan/2026-12-08-planning-admission.json",
    "plan/2026-12-08-pr-1074-hosted.json",
    "plan/2026-12-08-pr-1074-native-admission.json",
    "plan/2026-12-08-pr-1074-source-sar.json",
    "plan/2026-12-08-pr-1074-source-sar.md",
    "plan/2026-12-08-pr-1074-verifier-premerge.json",
    "plan/2026-12-08-pr-1074-verifier-review.json",
    "plan/2026-12-08-review-admission.json",
    "plan/2026-12-08-test-admission.json",
    "plan/reviews/2026-12-08-c77-jit-round-1.md",
    "plan/reviews/2026-12-08-c77-jit-round-2.md",
    "plan/reviews/2026-12-08-c77-jit-round-3.md",
    "plan/reviews/2026-12-08-c77-jit-round-4.md",
    "retro/2026-12-08-78-agent-cost.md",
    "retro/2026-12-08-78-delivery.md",
    "retro/2026-12-08-78-grok-usage.json",
    "retro/2026-12-08-78-landing.json",
    "retro/2026-12-08-78-native-completion.json"
  ],
  "id": 78,
  "issue": "https://github.com/kburson/aitm/issues/78",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "parent": 486,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C77] Legacy kind normalization and unresolved inventory",
  "trips": []
}
---

# [Core C77] Legacy kind normalization and unresolved inventory

[Issue](https://github.com/kburson/aitm/issues/78)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#486](https://github.com/kburson/aitm/issues/486). Key: C77. Estimate: **2.5 h**. Blocked by: #5, #6.

Retain the historical deliverable and proof where they remain applicable. Apply the parent, estimate, and dependencies in this section.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

**GitHub issue:** [kburson/aitm#78](https://github.com/kburson/aitm/issues/78) · **Parent:** [#2](../2/story.md) · **State:** Backlog.

**Separate full-file validation completed:** the core design and parent implementation plan passed separately authorized native XPR, with complete actual input retrieval verified in every round. [Plan validation](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/review-manifest.md). The historical procedure limitation is retained in its audit and resolved by these new records. This does not establish leaf Design/Plan/JIT acceptance or implementation authority.

## User story

As a developer delivering aitm-core, I want the bounded C77 capability and proof below so the accepted core design can be delivered with auditable dependencies and acceptance evidence.

## Scope and estimate rationale

This is a 2.5 implementation agent-hour, P1/S leaf from the [accepted parent plan](../2/plan/core-implementation-plan.md#c77-legacy-kind-normalization-and-unresolved-inventory). S is the bounded ≤4 h scope; P1 follows the foundational core priority. The estimate includes local verification and source review, reuses delivered prerequisite contracts, and is not measured actuals or a calendar promise. Resplit/review at JIT if the cap is not defensible; expansion is not planned overflow.

**Blocked by:** [C03 / #5](../5/story.md), [C54 / #6](../6/story.md).

**Blocking:** [C46 / #53](../53/story.md).

Dependencies include shared-file serialization. Required interfaces and evidence must actually be delivered; a closed issue alone is insufficient. This is an ordinary child, not an expansion. [Execution order and independent work](../2/plan/leaf-stories.md).

## Accepted decomposition excerpt

This exact parent section is input to the leaf's later own Design/Plan/JIT, not an acceptance of those documents.

**Estimate:** 2.5 h · **Depends on:** C03, C54 · **Parent:** #2 · **Priority/size:** P1/S.

**Touched files:** src/aitm_core/models/migration_kind.py; src/aitm_core/migration/kinds.py; packages/aitm-core/tests/unit/test_c77.py.

**Consumes:** delivered contracts from the listed dependencies. **Produces:** `map_legacy_kind(header, existing_facts, source_provenance) -> KindMapping`. Domain records live with this producer and reuse the existing typed evidence/guard contracts.

- [ ] **Test first:** test_legacy_kind_mapping maps explicit legacy kind to the normalized initial graduation/kind fact, retaining header path and raw digest. Table vectors cover story/defect/spike/epic; #1/#2 sample headers remain epic. Missing, unknown or contradictory header/fact kinds produce unresolved required inventory, never a story default. No historical split is synthesized. This pure helper owns only kind resolution; C46 supplies pinned actual header bytes/provenance and integrates its unresolved entries, C48 blocks apply, and C51 proves actual whole-corpus folds. The model/result is reused by C46 rather than redefining MigrationInventory.
- [ ] **Implement:** the named bounded contract and production adapter within these paths; no hidden later wiring.
- [ ] **Verify and retain:** run `uv run --package aitm-core pytest packages/aitm-core/tests/unit/test_c77.py -q` to PASS plus affected contract suites and Ruff; complete source review/delivery evidence under the common cycle.

**Risk/boundary:** Pure in-memory vectors only; no Git/process/network in this unit lane. Retain the distinction between authoritative historical facts and header-derived backfill.

## JIT reminders and likely defects

Retain every negative assertion under Test first; these identify likely failure cases, not just the nominal path. Risk boundary: Pure in-memory vectors only; no Git/process/network in this unit lane. Retain the distinction between authoritative historical facts and header-derived backfill.

Pin current source/prerequisite deliveries before Develop, follow the common plan verification/source-review/delivery cycle and preserve exact touched-path ownership.

## Bootstrap provenance

Created from accepted epic decomposition under the owner's scoped planning authority. GitHub issue creation: `2026-11-09T13:42:09Z`; local bootstrap record: `2026-11-09T13:53:09Z`. No unavailable core command, leaf acceptance, runtime guard, JIT, implementation clock or delivery is claimed. The initial epic Refine estimate remains unchanged.

## Current decomposition reconciliation — 2026-11-09

The current accepted parent section is published `bd4adf06c90fcf02bf0930bbdec5d477aa951740`, full-plan SHA-256 `19b607f81a82ce7680339abab2adbd96ca91351c229c9bcf4dc2c0fc89d887b8`, section SHA-256 `35eb268529173fb55c14fc63e78ad3206c3e738367554c25f2fc8712d42ffab5`. This record and GitHub issue keep the same permanent identity. Estimate and dependency revisions are manual bootstrap planning facts; no native reconcile/transition or runtime acceptance is asserted. [Reconciliation receipt](../2/plan/leaf-reconciliation-receipt.json).

[Design phase retrospective](../2/design/reviews/xpr-2026-11-09-core-design-fullfile/retrospective.md) and [plan phase retrospective](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/retrospective.md) review the planning work, not this leaf's future Review→Done sign-off.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **10** · **P1/S** · **2.5 agent-hours**. Design accepted for this manual workflow through issue #486 with scope entry **C77**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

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
    "agent_hours": 2.5,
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

