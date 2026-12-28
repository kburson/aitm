---
{
  "blocked-by": [
    26,
    35,
    36,
    37
  ],
  "blocking": [
    38,
    40,
    66,
    504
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
    "attachments/timing/epic-1-native-recovery-20261129-76.json",
    "draft.md",
    "plan/2026-11-28-pickup.md",
    "plan/2026-11-28-pr-587-branch-gates.json",
    "plan/2026-11-28-pr-587-delivery.json",
    "plan/2026-11-28-pr-587-hosted.json",
    "plan/2026-11-28-pr-587-native-link.json",
    "plan/2026-11-28-pr-587-premerge-verifier.json",
    "plan/2026-11-28-pr-587-readiness.json",
    "plan/2026-11-28-pr-587-source-sar.json",
    "plan/2026-11-28-pr-587-source-sar.md",
    "plan/2026-11-28-pr-587-verification.md",
    "plan/2026-11-28-pr-587-verifier.json",
    "retro/2026-11-28-delivery.md"
  ],
  "id": 76,
  "issue": "https://github.com/kburson/aitm/issues/76",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "parent": 479,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C71] Bounded Refine split and kind invalidation",
  "trips": []
}
---

# [Core C71] Bounded Refine split and kind invalidation

[Issue](https://github.com/kburson/aitm/issues/76)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#479](https://github.com/kburson/aitm/issues/479). Key: C71. Estimate: **3.5 h**. Blocked by: #26, #35, #36, #37.

Drive evaluation and atomic outcomes from the resolved graph, replace kind rules and terminal destinations with typed capability bindings, and route Refine split and other design rework through Design. Keep edge legality and CAS retries. Use provider-neutral ports so early slices do not depend on late hosted composition.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

**GitHub issue:** [kburson/aitm#76](https://github.com/kburson/aitm/issues/76) · **Parent:** [#2](../2/story.md) · **State:** Backlog.

**Separate full-file validation completed:** the core design and parent implementation plan passed separately authorized native XPR, with complete actual input retrieval verified in every round. [Plan validation](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/review-manifest.md). The historical procedure limitation is retained in its audit and resolved by these new records. This does not establish leaf Design/Plan/JIT acceptance or implementation authority.

## User story

As a developer delivering aitm-core, I want the bounded C71 capability and proof below so the accepted core design can be delivered with auditable dependencies and acceptance evidence.

## Scope and estimate rationale

This is a 3.5 implementation agent-hour, P1/S leaf from the [accepted parent plan](../2/plan/core-implementation-plan.md#c71-bounded-refine-split-and-kind-invalidation). S is the bounded ≤4 h scope; P1 follows the foundational core priority. The estimate includes local verification and source review, reuses delivered prerequisite contracts, and is not measured actuals or a calendar promise. Resplit/review at JIT if the cap is not defensible; expansion is not planned overflow.

**Blocked by:** [C28 / #37](../37/story.md), [C22 / #26](../26/story.md), [C26 / #35](../35/story.md), [C27 / #36](../36/story.md).

**Blocking:** [C29 / #38](../38/story.md), [C31 / #40](../40/story.md), [C67 / #66](../66/story.md).

Dependencies include shared-file serialization. Required interfaces and evidence must actually be delivered; a closed issue alone is insufficient. This is an ordinary child, not an expansion. [Execution order and independent work](../2/plan/leaf-stories.md).

## Accepted decomposition excerpt

This exact parent section is input to the leaf's later own Design/Plan/JIT, not an acceptance of those documents.

**Estimate:** 3.5 h · **Depends on:** C28, C22, C26, C27 · **Parent:** #2 · **Priority/size:** P1/S.

**Mandatory shared-file predecessors:** C28. These are included in Depends on and must be carried into the leaf issue graph.

**Touched files:** src/aitm_core/splitting.py; src/aitm_core/machine/transitions.py; src/aitm_core/machine/guards.py; src/aitm_core/cli/split.py; src/aitm_core/services.py; packages/aitm-core/tests/integration/test_c71.py.

**Consumes:** delivered contracts from the listed dependencies. **Produces:** `split_leaf(request: SplitRequest) -> OperationResult`. Domain request/result records live with this producer and reference the shared typed contracts above.

- [ ] **Test first:** test_refine_split drives split --reason --scope-file on an oversized pre-Develop Refine story/defect/spike. One CAS keeps the permanent ID, records core.kind.changed and revised scope, returns to Backlog and invalidates effective old design/plan/JIT/estimate applicability while retaining all history. Reject expansion children, an existing attempt, unresolved execution/identity and bad relationships. A concurrent source/state change forces reevaluation or retained conflict. New own aggregate design and Refine estimate are required; Plan exit requires accepted nonempty child coverage, not conversion alone. For later Plan/JIT oversizing exercise the existing design-rework edge from Plan/JIT to Backlog, then Backlog→Refine before split; no Plan→Refine edge or post-attempt conversion. Use already delivered normal graduation/link to attach children; split dispatches no remote issue call.
- [ ] **Implement:** the named contract and owned adapter within these paths; keep source preparation, authority, publication and effective evidence distinct.
- [ ] **Verify and retain:** run `uv run --package aitm-core pytest packages/aitm-core/tests/integration/test_c71.py -q` to PASS plus affected contract suites and Ruff; complete source review/delivery evidence under the common cycle.

**Risk/boundary:** The 3.5 h budget reuses transaction, edge, description and acceptance primitives; general kind editing is out of scope. Wire the production route and guard invalidation at the listed call sites.

## JIT reminders and likely defects

Retain every negative assertion under Test first; these identify likely failure cases, not just the nominal path. Risk boundary: The 3.5 h budget reuses transaction, edge, description and acceptance primitives; general kind editing is out of scope. Wire the production route and guard invalidation at the listed call sites.

Pin current source/prerequisite deliveries before Develop, follow the common plan verification/source-review/delivery cycle and preserve exact touched-path ownership.

## Bootstrap provenance

Created from accepted epic decomposition under the owner's scoped planning authority. GitHub issue creation: `2026-11-09T13:42:07Z`; local bootstrap record: `2026-11-09T13:53:09Z`. No unavailable core command, leaf acceptance, runtime guard, JIT, implementation clock or delivery is claimed. The initial epic Refine estimate remains unchanged.

## Current decomposition reconciliation — 2026-11-09

The current accepted parent section is published `bd4adf06c90fcf02bf0930bbdec5d477aa951740`, full-plan SHA-256 `19b607f81a82ce7680339abab2adbd96ca91351c229c9bcf4dc2c0fc89d887b8`, section SHA-256 `749fbce4b86eb57cc4fdbed702c0d287e7d9ff7815cedeab909fe8558c1e098f`. This record and GitHub issue keep the same permanent identity. Estimate and dependency revisions are manual bootstrap planning facts; no native reconcile/transition or runtime acceptance is asserted. [Reconciliation receipt](../2/plan/leaf-reconciliation-receipt.json).

[Design phase retrospective](../2/design/reviews/xpr-2026-11-09-core-design-fullfile/retrospective.md) and [plan phase retrospective](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/retrospective.md) review the planning work, not this leaf's future Review→Done sign-off.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **30** · **P1/S** · **3.5 agent-hours**. Design accepted for this manual workflow through issue #479 with scope entry **C71**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).


## Verified delivery

[Scoped JIT](plan/2026-11-28-pickup.md) · [Coordinator sign-off and Agent Cost](retro/2026-11-28-delivery.md) · [Native Linked PR #587](https://github.com/kburson/aitm/pull/587).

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

