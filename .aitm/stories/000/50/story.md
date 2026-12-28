---
{
  "blocked-by": [
    14,
    17,
    22,
    37,
    40,
    42,
    74
  ],
  "blocking": [
    58,
    63,
    64,
    65,
    234,
    509
  ],
  "children": [],
  "estimate": {
    "agent_hours": 3.5,
    "basis": "effort",
    "phase": "decomposition",
    "priority": "P1",
    "rationale": "../2/plan/2026-11-11-2-governed-pr-lifecycle-reconciliation.md",
    "size": "S",
    "source": null
  },
  "expansions": [],
  "files": [
    "attachments/timing/50-native-engagement-1-50.json",
    "draft.md",
    "plan/2026-11-29-dev-admission.md",
    "plan/2026-11-29-planning-admission.md",
    "plan/2026-11-29-pr-617-actual-readback.json",
    "plan/2026-11-29-pr-617-branch-gates.json",
    "plan/2026-11-29-pr-617-delivery.json",
    "plan/2026-11-29-pr-617-first-hosted-hold.md",
    "plan/2026-11-29-pr-617-first-qualified-branch-gates.json",
    "plan/2026-11-29-pr-617-first-qualified-hosted.json",
    "plan/2026-11-29-pr-617-first-qualified-readiness.json",
    "plan/2026-11-29-pr-617-first-qualified-source-sar.json",
    "plan/2026-11-29-pr-617-first-qualified-source-sar.md",
    "plan/2026-11-29-pr-617-first-qualified-verifier-before-readiness.json",
    "plan/2026-11-29-pr-617-hosted.json",
    "plan/2026-11-29-pr-617-linked-native-readback.json",
    "plan/2026-11-29-pr-617-native-completed-readback.json",
    "plan/2026-11-29-pr-617-native-done-transition.json",
    "plan/2026-11-29-pr-617-native-recovery-review-transition.json",
    "plan/2026-11-29-pr-617-native-review-transition.json",
    "plan/2026-11-29-pr-617-native-rework-transition.json",
    "plan/2026-11-29-pr-617-premerge-gates.json",
    "plan/2026-11-29-pr-617-premerge-verifier.json",
    "plan/2026-11-29-pr-617-readiness.json",
    "plan/2026-11-29-pr-617-source-sar.json",
    "plan/2026-11-29-pr-617-source-sar.md",
    "plan/2026-11-29-pr-617-verifier-before-readiness.json",
    "retro/2026-11-29-50-delivery.md"
  ],
  "id": 50,
  "issue": "https://github.com/kburson/aitm/issues/50",
  "kind": "story",
  "last-worktree": "da9c1af87971322ce693a1905874c4fe0fce79b5daddbcce66f604e78044db8c",
  "origin": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "parent": 483,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C43] Durable resident-action queue and replay",
  "trips": []
}
---

# [Core C43] Durable resident-action queue and replay

[Issue](https://github.com/kburson/aitm/issues/50)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#483](https://github.com/kburson/aitm/issues/483). Key: C43. Estimate: **4 h**. Blocked by: #14, #17, #22, #37, #40, #42, #74.

Resume authored closeout against verified delivery and finalize with proposed sign-off in one transaction. Pin durable actions and pending review/retirement work to the historical revision. Aggregate only accepted required scope and designated integration delivery.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

**GitHub issue:** [kburson/aitm#50](https://github.com/kburson/aitm/issues/50) · **Parent:** [#2](../2/story.md) · **State:** Backlog.

**Separate full-file validation completed:** the core design and parent implementation plan passed separately authorized native XPR, with complete actual input retrieval verified in every round. [Plan validation](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/review-manifest.md). The historical procedure limitation is retained in its audit and resolved by these new records. This does not establish leaf Design/Plan/JIT acceptance or implementation authority.

## User story

As a developer delivering aitm-core, I want the bounded C43 capability and proof described below so the accepted core design can be delivered with auditable dependencies and acceptance evidence.

## Scope and estimate rationale

The baseline estimate of 3 implementation agent-hours (P1/S) comes from the [accepted parent plan](../2/plan/core-implementation-plan.md#c43-durable-resident-action-queue-and-replay), publication `bd4adf06c90fcf02bf0930bbdec5d477aa951740`. The estimate includes local verification and source-review engagement; it is not measured actuals or a calendar promise. S means this scoped deliverable is estimated at no more than four hours; P1 follows the core's foundational priority. Prerequisite interfaces and fixtures are reused as stated in the plan. At JIT, resplit/review if current evidence makes the cap implausible; expansion is not planned overflow.

**Blocked by:** [C09 / #17](../17/story.md), [C13 / #14](../14/story.md), [C17 / #22](../22/story.md), [C28 / #37](../37/story.md), [C35 / #42](../42/story.md), [C31 / #40](../40/story.md), [C74 / #74](../74/story.md).

**Blocking:** [C64 / #58](../58/story.md), [C62 / #63](../63/story.md), [C63 / #64](../64/story.md), [C49 / #65](../65/story.md), [C81 / #234](../../002/234/story.md).

Dependencies include shared-file serialization, not only functional dependencies. A closed issue without delivered required interfaces is insufficient. This is an ordinary child, not an expansion. [Execution order and independent work](../2/plan/leaf-stories.md).

## Accepted decomposition excerpt

The exact current parent-plan section follows. C-keys are stable plan identities; actual issue dependencies are mapped above. This is parent decomposition evidence, not this leaf's own Design/Plan/JIT acceptance.

**Estimate:** 3 h · **Depends on:** C09, C13, C17, C28, C35, C31, C74 · **Parent:** #2 · **Priority/size:** P1/S.

**Mandatory shared-file predecessors:** C35, C31, C74. These are included in Depends on and must be carried into the leaf issue graph.

**Touched files:** src/aitm_core/machine/actions.py; src/aitm_core/cli/actions.py; src/aitm_core/services.py; src/aitm_core/store/sync.py; src/aitm_core/cli/sync.py; packages/aitm-core/tests/integration/test_c43.py.

**Consumes:** delivered contracts from the listed dependencies (or no core prerequisite for C01). **Produces:** `run_pending(snapshot, registry) -> ActionBatchResult; retry_action(key: ActionKey) -> ActionResult`. Domain request/result records live with this producer and reference the shared typed contracts above.

- [ ] **Test first:** test_action_recovery: crash before first call leaves pending record; missing/disabled version stays unavailable. Shared action runs only after publication and uses latest state; stale retry/lost ACK and provider monotonic-or-fenced contract tested with doubles. Local no-op projection records completion. Install the PendingActionRunner port. Real aitm sync discovers/retries a durable action after crash before first call, and actions retry uses the identical owner/version/key route; no helper-only qualification. In test_c43.py prove production sync/actions resolve PendingActionRunner; C17 deliberately-unregistered-slot negative vectors remain unchanged.
- [ ] **Implement:** the named contract and its owned adapter within the stated paths; preserve every global constraint and failure distinction.
- [ ] **Verify and retain:** run `uv run --package aitm-core pytest packages/aitm-core/tests/integration/test_c43.py -q` to PASS plus affected contract suites and Ruff; complete source review/delivery evidence under the common cycle.

**Risk/boundary:** M2 owns actual hosted endpoint proof; core must not claim fake-provider tests demonstrate GitHub safety.

## JIT reminders and likely defects

Likely defects are the refusal, identity, timing, omission or recovery failures named in **Test first**; retain each corresponding negative assertion, not just the nominal path. Risk boundary: M2 owns actual hosted endpoint proof; core must not claim fake-provider tests demonstrate GitHub safety.

Pin current source and prerequisite delivery evidence before Develop. Keep the common plan verification/review/delivery cycle and exact touched-path ownership.

## Bootstrap provenance

Created from accepted epic decomposition under the owner's 2026-11-09 planning assignment. GitHub issue creation occurred at `2026-11-09T08:02:58Z`; this local record was written at `2026-11-09T08:17:42Z`. Events are explicitly manual bootstrap v0 records. No unavailable core command, runtime guard, leaf review, JIT, Develop clock or implementation delivery is claimed. The original epic Refine estimate remains unchanged.

## Current decomposition reconciliation — 2026-11-09

The current accepted parent section is published `bd4adf06c90fcf02bf0930bbdec5d477aa951740`, full-plan SHA-256 `19b607f81a82ce7680339abab2adbd96ca91351c229c9bcf4dc2c0fc89d887b8`, section SHA-256 `f3c03eed37bd0770318f8df98464b0a0c158e8ae60d989ca17cafb3b9cd92410`. This record and GitHub issue keep the same permanent identity. Estimate and dependency revisions are manual bootstrap planning facts; no native reconcile/transition or runtime acceptance is asserted. [Reconciliation receipt](../2/plan/leaf-reconciliation-receipt.json).

[Design phase retrospective](../2/design/reviews/xpr-2026-11-09-core-design-fullfile/retrospective.md) and [plan phase retrospective](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/retrospective.md) review the planning work, not this leaf's future Review→Done sign-off.

Original plan-origin metadata (retained as historical source; old events/draft remain unchanged):

```json
{
  "kind": "accepted-parent-plan",
  "story": 2,
  "key": "C43",
  "path": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "publication": "55b94bbe77a19002ff077c122560cf185652d25c",
  "raw-sha256": "2106b881d255f4547247e2ec0b9adfdfa7e51be9ec4ac12fd0cca5f05b9bf0dd",
  "section-sha256": "fa5a19732396fde50308e0331d8cc60e72f204d3d7efe4886824939db2b0cbd2"
}
```

<!-- aitm-core-lifecycle-reconciliation -->
## Governed PR lifecycle amendment

Expose a replay-safe terminal action envelope keyed by the exact completed or retired incarnation and usable only after shared publication. Exercise restart and duplicate replay. C85 supplies retirement-specific action policy and effect orchestration.

The current planning estimate is **3.5 implementation agent-hours** (P1/S). The baseline decomposition recorded **3 h**.

New dependent leaves [C81 / #234](../../002/234/story.md).

[Amendment reconciliation](../2/plan/2026-11-11-2-governed-pr-lifecycle-reconciliation.md). This is a Backlog planning update.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **10** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #483 with scope entry **C43**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## EP14 delivery

[Native Linked PR #617](https://github.com/kburson/aitm/pull/617) · [Coordinator sign-off, exact receipts and Agent Cost](retro/2026-11-29-50-delivery.md)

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
    "rationale": "../2/plan/2026-11-11-2-governed-pr-lifecycle-reconciliation.md",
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

