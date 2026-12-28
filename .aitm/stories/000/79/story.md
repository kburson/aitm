---
{
  "blocked-by": [
    37,
    38,
    40,
    42,
    45,
    46,
    47,
    48,
    49,
    63,
    64
  ],
  "blocking": [
    61,
    62,
    65,
    66,
    80,
    81,
    82,
    1090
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
    "attachments/timing/c76-native-engagement-1-79.json",
    "attachments/timing/c76-native-engagement-2-79.json",
    "draft.md",
    "plan/2026-11-30-dev-admission.json",
    "plan/2026-11-30-dev-admission.md",
    "plan/2026-11-30-initial-actual-readback.json",
    "plan/2026-11-30-native-status-timeline.json",
    "plan/2026-11-30-planning-admission.json",
    "plan/2026-11-30-planning-admission.md",
    "plan/2026-11-30-pr-625-after-readiness-gates.json",
    "plan/2026-11-30-pr-625-before-readiness-gates.json",
    "plan/2026-11-30-pr-625-coordinator-disposition.md",
    "plan/2026-11-30-pr-625-delivery.json",
    "plan/2026-11-30-pr-625-disposition-reconciled.json",
    "plan/2026-11-30-pr-625-final-pr-gates.json",
    "plan/2026-11-30-pr-625-github-landing.json",
    "plan/2026-11-30-pr-625-hosted.json",
    "plan/2026-11-30-pr-625-integration-alerts.json",
    "plan/2026-11-30-pr-625-native-review.json",
    "plan/2026-11-30-pr-625-packet-identity.json",
    "plan/2026-11-30-pr-625-review-admission.md",
    "plan/2026-11-30-pr-625-source-sar.json",
    "plan/2026-11-30-pr-625-source-sar.md",
    "plan/2026-11-30-pr-625-target-branch-gates.json",
    "plan/2026-11-30-pr-625-verifier-before-readiness.json",
    "plan/2026-11-30-pr-625-verifier-premerge.json",
    "retro/2026-11-30-79-agent-cost.md",
    "retro/2026-11-30-79-delivery.md",
    "retro/2026-11-30-79-native-completion.json"
  ],
  "id": 79,
  "issue": "https://github.com/kburson/aitm/issues/79",
  "kind": "story",
  "last-worktree": "0eb41cf7875f116387a5ceddb8444c0b2d01cb2bbe798520f2cabb10fdf34b4b",
  "origin": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "parent": 484,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C76] Source commit guard and retained source evidence",
  "trips": []
}
---

# [Core C76] Source commit guard and retained source evidence

[Issue](https://github.com/kburson/aitm/issues/79)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#484](https://github.com/kburson/aitm/issues/484). Key: C76. Estimate: **3 h**. Blocked by: #37, #38, #40, #42, #45, #46, #47, #48, #49, #63, #64.

Move the old Test check into the Dev candidate guard. Bind pre-push proof to exact source and test inputs, require tagged/composed source and resolved expansion, and combine authenticated hosted CI with pre-Review and final closeout through typed ports. C95 owns selection policy.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

**GitHub issue:** [kburson/aitm#79](https://github.com/kburson/aitm/issues/79) · **Parent:** [#2](../2/story.md) · **State:** Backlog.

**Separate full-file validation completed:** the core design and parent implementation plan passed separately authorized native XPR, with complete actual input retrieval verified in every round. [Plan validation](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/review-manifest.md). The historical procedure limitation is retained in its audit and resolved by these new records. This does not establish leaf Design/Plan/JIT acceptance or implementation authority.

## User story

As a developer delivering aitm-core, I want the bounded C76 capability and proof below so the accepted core design can be delivered with auditable dependencies and acceptance evidence.

## Scope and estimate rationale

This is a 3 implementation agent-hour, P1/S leaf from the [accepted parent plan](../2/plan/core-implementation-plan.md#c76-source-commit-guard-and-retained-source-evidence). S is the bounded ≤4 h scope; P1 follows the foundational core priority. The estimate includes local verification and source review, reuses delivered prerequisite contracts, and is not measured actuals or a calendar promise. Resplit/review at JIT if the cap is not defensible; expansion is not planned overflow.

**Blocked by:** [C28 / #37](../37/story.md), [C29 / #38](../38/story.md), [C31 / #40](../40/story.md), [C35 / #42](../42/story.md), [C38 / #45](../45/story.md), [C39 / #46](../46/story.md), [C40 / #47](../47/story.md), [C41 / #48](../48/story.md), [C42 / #49](../49/story.md), [C62 / #63](../63/story.md), [C63 / #64](../64/story.md).

**Blocking:** [C79 / #80](../80/story.md), [C65 / #61](../61/story.md), [C66 / #62](../62/story.md), [C78 / #81](../81/story.md), [C49 / #65](../65/story.md), [C75 / #82](../82/story.md), [C67 / #66](../66/story.md).

Dependencies include shared-file serialization. Required interfaces and evidence must actually be delivered; a closed issue alone is insufficient. This is an ordinary child, not an expansion. [Execution order and independent work](../2/plan/leaf-stories.md).

## Accepted decomposition excerpt

This exact parent section is input to the leaf's later own Design/Plan/JIT, not an acceptance of those documents.

**Estimate:** 3 h · **Depends on:** C28, C29, C31, C35, C38, C39, C40, C41, C42, C62, C63 · **Parent:** #2 · **Priority/size:** P1/S.

**Mandatory shared-file predecessors:** C29, C31, C63. These are included in Depends on and must be carried into the leaf issue graph.

**Touched files:** src/aitm_core/machine/source_guards.py; src/aitm_core/machine/guards.py; src/aitm_core/machine/transitions.py; src/aitm_core/services.py; packages/aitm-core/tests/integration/test_c76.py.

**Consumes:** delivered contracts from the listed dependencies. **Produces:** `evaluate_source_exit(snapshot, attempt) -> GuardResults; capture_source_commits(attempt, source) -> SourceCommitEvidence`. Domain records live with this producer and reuse the existing typed evidence/guard contracts.

- [ ] **Test first:** test_source_commit_guard exercises real story/defect Develop-exit promote with the production source-edge evaluator registered in StoryExitGuards: exact subject prefix [#<positive decimal story ID>] including its trailing space, no substring matching; reject [#12] for story 1, embedded prefixes, missing trailing space, nondecimal/zero/negative IDs, commits outside the recorded attempt branch or before its pinned baseline, and empty/tagged merge-only changes with no implementation delta. Preflight/evaluation retains matching source commit IDs and reviewed head/tree in typed evidence/read-set; recheck on CAS/source changes. C31 trip preflight remains first. Reuse C39/C40/C41 source-mapping fixtures to prove squash/rebase target messages without the prefix preserve valid source evidence; target-message text alone is insufficient. Register only the Develop-exit evaluator here through services.py and C28's edge-dispatched port. Until C79 supplies Test/Review exit evaluators those required edges remain unknown/unavailable, not passing. Prove this with explicit unregistered-edge fixtures. Existing C29/C62 spike/epic substitutions stay intact.
- [ ] **Implement:** the named bounded contract and production adapter within these paths; no hidden later wiring.
- [ ] **Verify and retain:** run `uv run --package aitm-core pytest packages/aitm-core/tests/integration/test_c76.py -q` to PASS plus affected contract suites and Ruff; complete source review/delivery evidence under the common cycle.

**Risk/boundary:** Bounded source-commit selection, retained evidence and one edge registration over delivered Git/delivery interfaces. C79 separately owns completion composites and signoff wiring. Re-estimate/split before Develop if the 3 h bound is not defensible.

## JIT reminders and likely defects

Retain every negative assertion under Test first; these identify likely failure cases, not just the nominal path. Risk boundary: Bounded source-commit selection, retained evidence and one edge registration over delivered Git/delivery interfaces. C79 separately owns completion composites and signoff wiring. Re-estimate/split before Develop if the 3 h bound is not defensible.

Pin current source/prerequisite deliveries before Develop, follow the common plan verification/source-review/delivery cycle and preserve exact touched-path ownership.

## Bootstrap provenance

Created from accepted epic decomposition under the owner's scoped planning authority. GitHub issue creation: `2026-11-09T13:42:10Z`; local bootstrap record: `2026-11-09T13:53:09Z`. No unavailable core command, leaf acceptance, runtime guard, JIT, implementation clock or delivery is claimed. The initial epic Refine estimate remains unchanged.

## Current decomposition reconciliation — 2026-11-09

The current accepted parent section is published `bd4adf06c90fcf02bf0930bbdec5d477aa951740`, full-plan SHA-256 `19b607f81a82ce7680339abab2adbd96ca91351c229c9bcf4dc2c0fc89d887b8`, section SHA-256 `cd996ca3e63bba34abbda6cda18d03e7a801f126a690ea43c1bf7fb25dfa5e9d`. This record and GitHub issue keep the same permanent identity. Estimate and dependency revisions are manual bootstrap planning facts; no native reconcile/transition or runtime acceptance is asserted. [Reconciliation receipt](../2/plan/leaf-reconciliation-receipt.json).

[Design phase retrospective](../2/design/reviews/xpr-2026-11-09-core-design-fullfile/retrospective.md) and [plan phase retrospective](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/retrospective.md) review the planning work, not this leaf's future Review→Done sign-off.

<!-- aitm-core-lifecycle-reconciliation -->
## Governed PR lifecycle amendment

Keep the tagged, nonempty ordinary source guard and its evidence contract. C86 adds the separately registered, tightly scoped alternative only for a designated integration delivery.

The current planning estimate is **3 implementation agent-hours** (P1/S). The baseline decomposition recorded **3 h**.

[Amendment reconciliation](../2/plan/2026-11-11-2-governed-pr-lifecycle-reconciliation.md). This is a Backlog planning update.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **10** · **P1/S** · **3 agent-hours**. Design accepted for this manual workflow through issue #484 with scope entry **C76**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Delivery

[Verified C76 delivery](retro/2026-11-30-79-delivery.md) · [Agent Cost](retro/2026-11-30-79-agent-cost.md).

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

