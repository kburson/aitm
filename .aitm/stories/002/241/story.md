---
{
  "blocked-by": [
    48,
    236,
    239,
    497,
    505,
    507,
    511
  ],
  "blocking": [
    242,
    512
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
    "attachments/timing/2026-12-10-241-partial-clock.json",
    "plan/2026-12-10-c88-decision-order.md",
    "plan/2026-12-10-c88-exact-jit.json",
    "plan/2026-12-10-c88-hosted-application.md",
    "plan/2026-12-10-c88-jit.md",
    "plan/2026-12-10-c88-ordered-effects.md",
    "plan/2026-12-10-c88-plan.md",
    "plan/pr-1132-final-core.json",
    "plan/pr-1132-final-verifier.json",
    "plan/pr-1132-premerge-readback.json",
    "plan/pr-1132-refresh-grant-candidate.json",
    "plan/pr-1132-refresh-grant-ci-attempt-1.json",
    "plan/pr-1132-refresh-grant-ci-attempt-1.md",
    "plan/pr-1132-refresh-grant-core.json",
    "plan/pr-1132-refresh-grant-disposition.md",
    "plan/pr-1132-refresh-grant-verifier.json",
    "plan/pr-1132-reviewed-verifier.json",
    "plan/pr-1132-test-candidate.json",
    "plan/reviews/2026-12-10-c88-architecture-review.json",
    "plan/reviews/2026-12-10-c88-architecture-review.md",
    "plan/reviews/2026-12-10-c88-preliminary-findings.md",
    "plan/reviews/pr-1132-first-sar.json",
    "plan/reviews/pr-1132-first-sar.md",
    "plan/reviews/pr-1132-refresh-grant-sar.json",
    "plan/reviews/pr-1132-refresh-grant-sar.md",
    "retro/2026-12-10-241-agent-cost.md",
    "retro/2026-12-10-241-closeout-readback.json",
    "retro/2026-12-10-241-delivery-retro.md",
    "retro/pr-1132-verified-landing.json"
  ],
  "id": 241,
  "issue": "https://github.com/kburson/aitm/issues/241",
  "kind": "story",
  "origin": ".aitm/stories/000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md",
  "parent": 489,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C88] Core policy for managed PR operations",
  "trips": []
}
---

# [Core C88] Core policy for managed PR operations

[Issue](https://github.com/kburson/aitm/issues/241)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#489](https://github.com/kburson/aitm/issues/489). Key: C88. Estimate: **4 h**. Blocked by: #48, #236, #239, #497, #505, #507, #511.

Register composed source for Dev, mount pickup and governed PR operations through the shared catalog, and require local proof before push and current hosted CI/XPR for merge. Retirement happens after verified closeout under its retained dependent fence. C100/C101 prove the mounted order and parity.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

[GitHub issue #241](https://github.com/kburson/aitm/issues/241) · [Parent #2](../../000/2/story.md) · Backlog.

## Scope

Provider-neutral admission for scoped observation, push/refresh, ready/retarget and merge, without a generic proxy.

**Estimate** 4 implementation agent-hours, P1/S, including fixture verification and independent source review. Recheck the four-hour bound at leaf JIT.

**Blocked by** [C41 / #48](../../000/48/story.md), [C84 / #236](../236/story.md), [C86 / #239](../239/story.md).

**Blocking** [C89 / #242](../242/story.md).

**Owned areas** src/aitm_core/managed/operations.py; packages/aitm-core/tests/integration/test_c88.py.

## Acceptance criteria

- [ ] Use deterministic broker doubles to deny unqualified routes, stale runtime scope and cross-story operations. Scope observation to the bound PR and allowed evidence. Enforce dual-role target write policy, invalidation on retarget, C41 and default-only host prerequisites. Check that managed non-default delivery ignores the trunk hold, and a positive #158 boundary without qualified readiness holds integrated repair.
- [ ] Run the named Core test module and affected contracts, then retain exact review and delivery evidence under the leaf's applicable plan.

[Accepted parent amendment](../../000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md) · [Child reconciliation](../../000/2/plan/2026-11-11-2-governed-pr-lifecycle-reconciliation.md#c88).

The leaf's own applicable Design, Plan, JIT and pickup authority are separate.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **40** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #489 with scope entry **C88**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Verified delivery

[Linked PR #1132](https://github.com/kburson/aitm/pull/1132) landed the independently accepted C88 tree on the EP20 integration branch. [Implementer sign-off](retro/2026-12-10-241-delivery-retro.md) · [Agent Cost](retro/2026-12-10-241-agent-cost.md) · [Verified landing](retro/pr-1132-verified-landing.json) · [GitHub closure and Project Done readback](retro/2026-12-10-241-closeout-readback.json).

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

