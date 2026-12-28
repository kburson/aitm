---
{
  "blocked-by": [
    66,
    235,
    238,
    508,
    509
  ],
  "blocking": [
    242,
    1146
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
    "attachments/timing/ep21-clock.json",
    "plan/2026-12-10-jit-acceptance.json",
    "plan/2026-12-10-jit.md",
    "plan/2026-12-10-test-admission.md",
    "plan/pr-1134-lazy-core.json",
    "plan/pr-1134-lazy-reviewed-verifier.json",
    "plan/pr-1134-lazy-verifier.json",
    "plan/pr-1134-test-candidate.json",
    "plan/reviews/2026-12-10-jit-review.md",
    "plan/reviews/pr-1134-lazy-source-acceptance.json",
    "plan/reviews/pr-1134-lazy-source-acceptance.md",
    "retro/ep21-closed-readback.json",
    "retro/ep21-delivery.md",
    "retro/ep21-verified-landing.json"
  ],
  "id": 240,
  "issue": "https://github.com/kburson/aitm/issues/240",
  "kind": "story",
  "origin": ".aitm/stories/000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md",
  "parent": 490,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C87] Installed managed lifecycle commands and operation catalog",
  "trips": []
}
---

# [Core C87] Installed managed lifecycle commands and operation catalog

[Issue](https://github.com/kburson/aitm/issues/240)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#490](https://github.com/kburson/aitm/issues/490). Key: C87. Estimate: **4 h**. Blocked by: #66, #235, #238, #508, #509.

Register composed source for Dev, mount pickup and governed PR operations through the shared catalog, and require local proof before push and current hosted CI/XPR for merge. Retirement happens after verified closeout under its retained dependent fence. C100/C101 prove the mounted order and parity.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

[GitHub issue #240](https://github.com/kburson/aitm/issues/240) · [Parent #2](../../000/2/story.md) · Backlog.

## Scope

One coordinated extension to the Core route registry and the installed managed lifecycle entry points.

**Estimate** 4 implementation agent-hours, P1/S, including fixture verification and independent source review. Recheck the four-hour bound at leaf JIT.

**Blocked by** [C67 / #66](../../000/66/story.md), [C82 / #235](../235/story.md), [C85 / #238](../238/story.md).

**Blocking** [C89 / #242](../242/story.md).

**Owned areas** src/aitm_core/cli/catalog.py and managed_lifecycle.py; packages/aitm-core/tests/integration/test_c87.py.

## Acceptance criteria

- [ ] Run installed help and versioned catalog with explicit command, argument, capability and result schema parity. Invoke create/reconcile, pickup, backfill and terminal lifecycle against Core fixtures. Missing handlers or capability remain unavailable. The catalog cannot provide direct provider access.
- [ ] Run the named Core test module and affected contracts, then retain exact review and delivery evidence under the leaf's applicable plan.

[Accepted parent amendment](../../000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md) · [Child reconciliation](../../000/2/plan/2026-11-11-2-governed-pr-lifecycle-reconciliation.md#c87).

The leaf's own applicable Design, Plan, JIT and pickup authority are separate.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **10** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #490 with scope entry **C87**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Verified delivery

Signed by the Codex delivery coordinator at `2026-12-10T08:52:56Z`. [PR #1134](https://github.com/kburson/aitm/pull/1134) landed on `codex/490-integration` at `7559a8931eecc4d82207deb5a6dea1a4bea60ed2`. The ordered parents and result tree match the independently accepted candidate. All 208 selected Core qualification nodes passed in authenticated CI. [Hosted Core proof](plan/pr-1134-lazy-core.json) · [Independent source acceptance](plan/reviews/pr-1134-lazy-source-acceptance.md) · [Reviewed verifier](plan/pr-1134-lazy-reviewed-verifier.json)

C87 delivers the versioned managed lifecycle catalog and typed dispatcher, verified installed command discovery, exact resource recovery and qualified pickup, target backfill and terminal retirement. The mounted shared-Git test recovered the original branch and draft, published C97 preparation before Develop, and sent each expected effect once.

## Actual clock time

Partial Actual of 1,416.324 measured agent-seconds (0.39342333 hours). Measured activity covers the attributable plan, implementation and installed compatibility intervals through exact source cutoffs. Explicit passive waits, independent review duration, hosted CI and unallocated coordinator time are outside measured Actual. [Timing evidence](attachments/timing/ep21-clock.json)

## Agent Cost

| Attributed work | Cached input tokens | New input tokens | Output tokens | Provider-reported cost | Billed cost |
| --- | ---: | ---: | ---: | --- | --- |
| Codex C87 plan preparation | 2,895,744 | 36,187 | 8,157 | Unknown | Unknown |
| Codex C87 implementation | 18,954,112 | 56,679 | 39,892 | Unknown | Unknown |
| Codex C87 installed compatibility correction | 10,152,832 | 18,743 | 9,770 | Unknown | Unknown |
| Grok 4.7 independent JIT | 323,328 | 160,121 | 11,259 | $0.18681640 | Unknown |
| Grok 4.7 exact source acceptance | 1,462,656 | 166,479 | 12,458 | $0.38727156 | Unknown |
| Shared integration and closeout | Unknown | Unknown | Unknown | Unknown | Unknown |

Provider totals reflect the retained review receipts. Verified billed amounts are unknown.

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

