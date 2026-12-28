---
{
  "blocked-by": [
    80,
    237
  ],
  "blocking": [
    241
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
    "plan/2026-12-09-jit-acceptance.json",
    "plan/2026-12-09-jit.md",
    "plan/2026-12-10-test-candidate.json",
    "plan/pr-1130-compat-candidate.json",
    "plan/pr-1130-compat-core.json",
    "plan/pr-1130-compat-verifier.json",
    "plan/pr-1130-initial-core.json",
    "plan/pr-1130-initial-verifier.json",
    "plan/pr-1130-premerge-readback.json",
    "plan/pr-1130-refresh1-candidate.json",
    "plan/pr-1130-reviewed-verifier.json",
    "plan/pr-1130-rework-candidate.json",
    "plan/pr-1130-rework-hosted-failure.json",
    "plan/pr-1130-rework-hosted-failure.md",
    "plan/reviews/2026-12-09-jit-review.md",
    "plan/reviews/pr-1130-compat-sar.json",
    "plan/reviews/pr-1130-compat-sar.md",
    "plan/reviews/pr-1130-initial-sar.json",
    "plan/reviews/pr-1130-initial-sar.md",
    "retro/2026-12-10-239-closeout-readback.json",
    "retro/2026-12-10-239-delivery-retro.md",
    "retro/pr-1130-verified-landing.json"
  ],
  "id": 239,
  "issue": "https://github.com/kburson/aitm/issues/239",
  "kind": "story",
  "origin": ".aitm/stories/000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md",
  "parent": 489,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C86] Composed-source eligibility for integration delivery",
  "trips": []
}
---

# [Core C86] Composed-source eligibility for integration delivery

[Issue](https://github.com/kburson/aitm/issues/239)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#489](https://github.com/kburson/aitm/issues/489). Key: C86. Estimate: **4 h**. Blocked by: #80, #237.

Register composed source for Dev, mount pickup and governed PR operations through the shared catalog, and require local proof before push and current hosted CI/XPR for merge. Retirement happens after verified closeout under its retained dependent fence. C100/C101 prove the mounted order and parity.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

[GitHub issue #239](https://github.com/kburson/aitm/issues/239) · [Parent #2](../../000/2/story.md) · Backlog.

## Scope

A typed composed-source receipt and an explicitly scoped C76 guard path.

**Estimate** 4 implementation agent-hours, P1/S, including fixture verification and independent source review. Recheck the four-hour bound at leaf JIT.

**Blocked by** [C79 / #80](../../000/80/story.md), [C83 / #237](../237/story.md).

**Blocking** [C88 / #241](../241/story.md).

**Owned areas** src/aitm_core/managed/composed_source.py and the C76 source guard extension; packages/aitm-core/tests/integration/test_c86.py.

## Acceptance criteria

- [ ] Drive Develop exit for the designated integration story with an exact nonempty delta mapped from verified child deliveries. Bind its literal upstream, pinned baseline, incarnation and exact head/tree. Test distinct nested non-default upstream and wrong-default/sibling, stale/empty/unexplained source, recorded versus foreign empty bootstrap, and separate current Test, independent Review and C41 admission.
- [ ] Run the named Core test module and affected contracts, then retain exact review and delivery evidence under the leaf's applicable plan.

[Accepted parent amendment](../../000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md) · [Child reconciliation](../../000/2/plan/2026-11-11-2-governed-pr-lifecycle-reconciliation.md#c86).

The leaf's own applicable Design, Plan, JIT and pickup authority are separate.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **20** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #489 with scope entry **C86**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Verified delivery

[Linked PR #1130](https://github.com/kburson/aitm/pull/1130) landed the independently accepted C86 composed-source tree on the EP20 integration branch. [Implementer sign-off and Agent Cost](retro/2026-12-10-239-delivery-retro.md) · [Verified landing](retro/pr-1130-verified-landing.json) · [GitHub closure and Project Done readback](retro/2026-12-10-239-closeout-readback.json).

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

