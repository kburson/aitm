---
{
  "blocked-by": [
    23,
    56,
    59,
    60,
    61,
    62,
    65,
    66,
    67
  ],
  "blocking": [
    69,
    1158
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
    "draft.md",
    "plan/2026-12-10-baseline.md",
    "plan/2026-12-10-c52-frozen-reference.json",
    "plan/2026-12-10-c52-pickup.md",
    "plan/2026-12-10-c52-transition-replan.md",
    "plan/pr-1154-hosted-exact-5f70622d.json",
    "plan/pr-1154-local-batched-attempt.json",
    "plan/pr-1154-local-exact-5f70622d.json",
    "plan/pr-1154-local-first-attempt.json",
    "plan/pr-1154-local-full-repeat.json",
    "plan/pr-1154-local-isolated-and-spike.json",
    "plan/pr-1154-local-transition-rerun.json",
    "plan/pr-1154-reviewed-verifier.json",
    "plan/pr-1154-trusted-verifier.json",
    "plan/reviews/2026-12-10-c52-isolation-protocol.md",
    "plan/reviews/2026-12-10-c52-jit.md",
    "plan/reviews/2026-12-10-c52-transition-replan.md",
    "plan/reviews/pr-1154-exact-source-acceptance.md",
    "retro/delivery-signoff.md",
    "retro/native-closeout.json",
    "retro/verified-landing.json"
  ],
  "id": 68,
  "issue": "https://github.com/kburson/aitm/issues/68",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "parent": 491,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C52] Entrypoint performance and unit-isolation budgets",
  "trips": []
}
---

# [Core C52] Entrypoint performance and unit-isolation budgets

[Issue](https://github.com/kburson/aitm/issues/68)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#491](https://github.com/kburson/aitm/issues/491). Key: C52. Estimate: **3 h**. Blocked by: #23, #56, #59, #60, #61, #62, #65, #66, #67.

Retain the historical deliverable and proof where they remain applicable. Apply the parent, estimate, and dependencies in this section.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

**GitHub issue:** [kburson/aitm#68](https://github.com/kburson/aitm/issues/68) · **Parent:** [#2](../2/story.md) · **State:** Backlog.

**Separate full-file validation completed:** the core design and parent implementation plan passed separately authorized native XPR, with complete actual input retrieval verified in every round. [Plan validation](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/review-manifest.md). The historical procedure limitation is retained in its audit and resolved by these new records. This does not establish leaf Design/Plan/JIT acceptance or implementation authority.

## User story

As a developer delivering aitm-core, I want the bounded C52 capability and proof described below so the accepted core design can be delivered with auditable dependencies and acceptance evidence.

## Scope and estimate rationale

This is the 3 implementation agent-hour, P1/S leaf from the [accepted parent plan](../2/plan/core-implementation-plan.md#c52-entrypoint-performance-and-unit-isolation-budgets), publication `bd4adf06c90fcf02bf0930bbdec5d477aa951740`. The estimate includes local verification and source-review engagement; it is not measured actuals or a calendar promise. S means this scoped deliverable is estimated at no more than four hours; P1 follows the core's foundational priority. Prerequisite interfaces and fixtures are reused as stated in the plan. At JIT, resplit/review if current evidence makes the cap implausible; expansion is not planned overflow.

**Blocked by:** [C18 / #23](../23/story.md), [C49 / #65](../65/story.md), [C50 / #60](../60/story.md), [C51 / #56](../56/story.md), [C65 / #61](../61/story.md), [C66 / #62](../62/story.md), [C67 / #66](../66/story.md), [C68 / #67](../67/story.md), [C70 / #59](../59/story.md).

**Blocking:** [C59 / #69](../69/story.md).

Dependencies include shared-file serialization, not only functional dependencies. A closed issue without delivered required interfaces is insufficient. This is an ordinary child, not an expansion. [Execution order and independent work](../2/plan/leaf-stories.md).

## Accepted decomposition excerpt

The exact current parent-plan section follows. C-keys are stable plan identities; actual issue dependencies are mapped above. This is parent decomposition evidence, not this leaf's own Design/Plan/JIT acceptance.

**Estimate:** 3 h · **Depends on:** C18, C49, C50, C51, C65, C66, C67, C68, C70 · **Parent:** #2 · **Priority/size:** P1/S.

**Touched files:** tests/performance/test_budgets.py; docs/learn/core-performance.md.

**Consumes:** delivered contracts from the listed dependencies (or no core prerequisite for C01). **Produces:** `measure_entrypoint(fixture: BenchmarkFixture) -> BudgetReport`. Domain request/result records live with this producer and reference the shared typed contracts above.

- [ ] **Test first:** test_budgets: declared warm-cache laptop show/list/explain <150ms including interpreter; local transition <1s; measure the entire MemoryBackend unit suite <10s by launching its pytest command from this non-unit performance lane; C01 tests/unit/conftest.py traps child-suite subprocess/network access from the first unit test. Record corpus/hardware/OS/repeats and cold rebuild/remote/actions/push/total wall separately. Keep Git patch replay C24 in integration lane. The parent performance test records complete child-suite wall time including collection/startup, exit status and collection count; it lives outside tests/unit and its own process launch is permitted. CI also runs the unit directory directly under the same C01 guards. C52 never adds a subprocess test inside the unit suite. The warm explain budget covers C78's full guard-explaining installed path, including lazy guard/extension loading and interpreter startup; no freshness-only shortcut or suppressed unknown/pending information is allowed.
- [ ] **Implement:** the named contract and its owned adapter within the stated paths; preserve every global constraint and failure distinction.
- [ ] **Verify and retain:** run `uv run --package aitm-core pytest packages/aitm-core/tests/performance/c52_performance_budgets.py -q` to PASS plus affected contract suites and Ruff; complete source review/delivery evidence under the common cycle.

**Risk/boundary:** This leaf measures and performs only bounded lazy-import corrections. Any substantive failed budget becomes explicitly bounded replan, never subtraction of startup or hidden optimization scope.

## JIT reminders and likely defects

Likely defects are the refusal, identity, timing, omission or recovery failures named in **Test first**; retain each corresponding negative assertion, not just the nominal path. Risk boundary: This leaf measures and performs only bounded lazy-import corrections. Any substantive failed budget becomes explicitly bounded replan, never subtraction of startup or hidden optimization scope.

Pin current source and prerequisite delivery evidence before Develop. Keep the common plan verification/review/delivery cycle and exact touched-path ownership.

## Bootstrap provenance

Created from accepted epic decomposition under the owner's 2026-11-09 planning assignment. GitHub issue creation occurred at `2026-11-09T08:04:18Z`; this local record was written at `2026-11-09T08:17:42Z`. Events are explicitly manual bootstrap v0 records. No unavailable core command, runtime guard, leaf review, JIT, Develop clock or implementation delivery is claimed. The original epic Refine estimate remains unchanged.

## Current decomposition reconciliation — 2026-11-09

The current accepted parent section is published `bd4adf06c90fcf02bf0930bbdec5d477aa951740`, full-plan SHA-256 `19b607f81a82ce7680339abab2adbd96ca91351c229c9bcf4dc2c0fc89d887b8`, section SHA-256 `e0dae14d85ca05687d6297e1083ea2b03f395ab3e88ef20802acfec8e8bcaf20`. This record and GitHub issue keep the same permanent identity. Estimate and dependency revisions are manual bootstrap planning facts; no native reconcile/transition or runtime acceptance is asserted. [Reconciliation receipt](../2/plan/leaf-reconciliation-receipt.json).

[Design phase retrospective](../2/design/reviews/xpr-2026-11-09-core-design-fullfile/retrospective.md) and [plan phase retrospective](../2/plan/reviews/xpr-2026-11-09-core-plan-fullfile/retrospective.md) review the planning work, not this leaf's future Review→Done sign-off.

Original plan-origin metadata (retained as historical source; old events/draft remain unchanged):

```json
{
  "kind": "accepted-parent-plan",
  "story": 2,
  "key": "C52",
  "path": ".aitm/stories/000/2/plan/core-implementation-plan.md",
  "publication": "55b94bbe77a19002ff077c122560cf185652d25c",
  "raw-sha256": "2106b881d255f4547247e2ec0b9adfdfa7e51be9ec4ac12fd0cca5f05b9bf0dd",
  "section-sha256": "b33a5ffdc93bf67a668dbbb8cf413c9d3b9a4c2c5f297f610db98b63a1953518"
}
```

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **10** · **P1/S** · **3 agent-hours**. Design accepted for this manual workflow through issue #491 with scope entry **C52**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Current measured performance requirements

The owner-approved per-command measured read gate supersedes the historical `<150ms` acceptance clause above. C52 uses the pinned test-only xdist runner and the eight-worker reference laptop for the guarded 10-second suite. The one-second local transition and full guarded suite on every host remain required. #1146 is a separate follow-up. The 3.5-hour estimate includes existing reference evidence and the second baseline session needed to freeze per-command ceilings. [Approved Core M1 decision](../../004/491/plan/2026-12-10-approved-measured-read-gate.md) · [Current JIT](plan/2026-12-10-c52-pickup.md)

## Candidate Test

[Draft PR #1154](https://github.com/kburson/aitm/pull/1154) supplies the first C52 source candidate. The read, guarded inventory, dependency and worker control checks passed. The initial reference transition misses are retained, and all five strict transition trials passed on the same candidate in an isolated rerun. Exact hosted CI, trusted verifier, and independent source acceptance govern advancement. [First attempt](plan/pr-1154-local-first-attempt.json) · [Transition rerun](plan/pr-1154-local-transition-rerun.json)

## Current exact source review

The current candidate passed laptop qualification, focused native integration tests, generic hosted CI and Core CI. Independent source review is required before supplying the exact reviewed tree to the trusted verifier for the adapter policy change. [Exact hosted and local test evidence](plan/pr-1154-hosted-exact-5f70622d.json)

[Signed delivery and agent costs](retro/delivery-signoff.md)

GitHub closed the issue at `2026-12-10T23:55:14Z`. Project 24 reads Done with [PR #1154](https://github.com/kburson/aitm/pull/1154) in Linked pull requests. [Native closeout](retro/native-closeout.json)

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

