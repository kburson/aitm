---
{
  "blocked-by": [
    8,
    12,
    21,
    32
  ],
  "blocking": [
    45,
    511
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
    "attachments/timing/ep13-native-activity-1-77.json",
    "attachments/timing/epic-1-native-recovery-20261129-77.json",
    "draft.md",
    "plan/2026-11-28-dev-admission.md",
    "plan/2026-11-28-planning-admission.md",
    "plan/2026-11-28-pr-606-branch-gates.json",
    "plan/2026-11-28-pr-606-delivery.json",
    "plan/2026-11-28-pr-606-hosted.json",
    "plan/2026-11-28-pr-606-premerge-verifier.json",
    "plan/2026-11-28-pr-606-readiness.json",
    "plan/2026-11-28-pr-606-source-sar.json",
    "plan/2026-11-28-pr-606-source-sar.md",
    "plan/2026-11-28-pr-606-verifier-before-readiness.json",
    "retro/2026-11-28-77-delivery.md"
  ],
  "id": 77,
  "issue": "https://github.com/kburson/aitm/issues/77",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "parent": 482,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C73] Source-review envelope and independence validation",
  "trips": []
}
---

# [Core C73] Source-review envelope and independence validation

[Issue](https://github.com/kburson/aitm/issues/77)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#482](https://github.com/kburson/aitm/issues/482). Key: C73. Estimate: **3 h**. Blocked by: #8, #12, #21, #32.

Retain the historical deliverable and proof where they remain applicable. Apply the parent, estimate, and dependencies in this section.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

**GitHub issue:** [kburson/aitm#77](https://github.com/kburson/aitm/issues/77) · **Parent:** [#2](../2/story.md) · **State:** Backlog.

**Separate full-file validation completed:** the core design and parent implementation plan passed separately authorized native XPR, with complete actual input retrieval verified in every round. [Plan validation](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/review-manifest.md). The historical procedure limitation is retained in its audit and resolved by these new records. This does not establish leaf Design/Plan/JIT acceptance or implementation authority.

## User story

As a developer delivering aitm-core, I want the bounded C73 capability and proof below so the accepted core design can be delivered with auditable dependencies and acceptance evidence.

## Scope and estimate rationale

This is a 3 implementation agent-hour, P1/S leaf from the [accepted parent plan](../2/plan/core-implementation-plan.md#c73-source-review-envelope-and-independence-validation). S is the bounded ≤4 h scope; P1 follows the foundational core priority. The estimate includes local verification and source review, reuses delivered prerequisite contracts, and is not measured actuals or a calendar promise. Resplit/review at JIT if the cap is not defensible; expansion is not planned overflow.

**Blocked by:** [C07 / #12](../12/story.md), [C16 / #21](../21/story.md), [C56 / #8](../8/story.md), [C57 / #32](../32/story.md).

**Blocking:** [C38 / #45](../45/story.md).

Dependencies include shared-file serialization. Required interfaces and evidence must actually be delivered; a closed issue alone is insufficient. This is an ordinary child, not an expansion. [Execution order and independent work](../2/plan/leaf-stories.md).

## Accepted decomposition excerpt

This exact parent section is input to the leaf's later own Design/Plan/JIT, not an acceptance of those documents.

**Estimate:** 3 h · **Depends on:** C07, C16, C56, C57 · **Parent:** #2 · **Priority/size:** P1/S.

**Touched files:** src/aitm_core/models/source_review.py; src/aitm_core/reviews/source_record.py; packages/aitm-core/tests/unit/test_c73.py.

**Consumes:** delivered contracts from the listed dependencies. **Produces:** `validate_source_review(record, responses, binding_history, policy) -> ValidatedSourceReview`. Domain request/result records live with this producer and reference the shared typed contracts above.

- [ ] **Test first:** test_source_review_record parses aitm.source-review/v1: stable ID/story/attempt/reviewed generation, repository/base/head/tree/input-manifest or deliverable digest/baseline, participant identities/provenance, verdict, findings/dispositions, immutable response paths/digests and assurance. Retain/cross-check actual bytes; reject path escape, changed identity bytes, omitted implementing session, self-review, incomparable identity, source mismatch and unresolved required finding. Independence checks every implementing session from retained bindings, not caller claims; optional distinct-provider and allowed-assurance policy are enforced. Preserve declared-manual limits and require observation proof for provider claims. Recovery lineage may map unchanged-source generation explicitly, never by ignoring it. These are pure typed/bundle validation tests; activation and event writes belong to C38.
- [ ] **Implement:** the named contract and owned adapter within these paths; keep source preparation, authority, publication and effective evidence distinct.
- [ ] **Verify and retain:** run `uv run --package aitm-core pytest packages/aitm-core/tests/unit/test_c73.py -q` to PASS plus affected contract suites and Ruff; complete source review/delivery evidence under the common cycle.

**Risk/boundary:** Reuse C57 compare_participants and its explicit unknown relation, not a second heuristic. No provider endpoint or authentication claim is invented.

## JIT reminders and likely defects

Retain every negative assertion under Test first; these identify likely failure cases, not just the nominal path. Risk boundary: Reuse C57 compare_participants and its explicit unknown relation, not a second heuristic. No provider endpoint or authentication claim is invented.

Pin current source/prerequisite deliveries before Develop, follow the common plan verification/source-review/delivery cycle and preserve exact touched-path ownership.

## Bootstrap provenance

Created from accepted epic decomposition under the owner's scoped planning authority. GitHub issue creation: `2026-11-09T13:42:08Z`; local bootstrap record: `2026-11-09T13:53:09Z`. No unavailable core command, leaf acceptance, runtime guard, JIT, implementation clock or delivery is claimed. The initial epic Refine estimate remains unchanged.

## Current decomposition reconciliation — 2026-11-09

The current accepted parent section is published `bd4adf06c90fcf02bf0930bbdec5d477aa951740`, full-plan SHA-256 `19b607f81a82ce7680339abab2adbd96ca91351c229c9bcf4dc2c0fc89d887b8`, section SHA-256 `ca1734e797629a9965ca7d2728487b24ff9d91d6f510d9a862b603bd180dc095`. This record and GitHub issue keep the same permanent identity. Estimate and dependency revisions are manual bootstrap planning facts; no native reconcile/transition or runtime acceptance is asserted. [Reconciliation receipt](../2/plan/leaf-reconciliation-receipt.json).

[Design phase retrospective](../2/design/reviews/xpr-2026-11-09-core-design-fullfile/retrospective.md) and [plan phase retrospective](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/retrospective.md) review the planning work, not this leaf's future Review→Done sign-off.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **10** · **P1/S** · **3 agent-hours**. Design accepted for this manual workflow through issue #482 with scope entry **C73**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Delivery

[Native Linked PR #606](https://github.com/kburson/aitm/pull/606) · [Coordinator sign-off, exact receipts and Agent Cost](retro/2026-11-28-77-delivery.md).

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

