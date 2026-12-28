---
{
  "blocked-by": [
    240,
    241,
    499
  ],
  "blocking": [
    513,
    514,
    1136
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
    "attachments/timing/ep21-clock.json",
    "plan/2026-12-10-jit-acceptance.json",
    "plan/2026-12-10-jit.md",
    "plan/2026-12-10-test-admission.md",
    "plan/pr-1135-initial-core.json",
    "plan/pr-1135-initial-reviewed-verifier.json",
    "plan/pr-1135-initial-verifier.json",
    "plan/pr-1135-test-candidate.json",
    "plan/reviews/2026-12-10-jit-initial-findings.md",
    "plan/reviews/2026-12-10-jit-review.md",
    "plan/reviews/pr-1135-initial-source-acceptance.json",
    "plan/reviews/pr-1135-initial-source-acceptance.md",
    "retro/ep21-closed-readback.json",
    "retro/ep21-delivery.md",
    "retro/ep21-verified-landing.json"
  ],
  "id": 242,
  "issue": "https://github.com/kburson/aitm/issues/242",
  "kind": "story",
  "origin": ".aitm/stories/000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md",
  "parent": 490,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C89] Installed managed PR and evidence commands",
  "trips": []
}
---

# [Core C89] Installed managed PR and evidence commands

[Issue](https://github.com/kburson/aitm/issues/242)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#490](https://github.com/kburson/aitm/issues/490). Key: C89. Estimate: **3.5 h**. Blocked by: #240, #241, #499.

Register composed source for Dev, mount pickup and governed PR operations through the shared catalog, and require local proof before push and current hosted CI/XPR for merge. Retirement happens after verified closeout under its retained dependent fence. C100/C101 prove the mounted order and parity.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

[GitHub issue #242](https://github.com/kburson/aitm/issues/242) · [Parent #2](../../000/2/story.md) · Backlog.

## Scope

Thin installed command handlers and a catalog/dispatch contract for aitm-github and aitm-harness.

**Estimate** 3 implementation agent-hours, P1/S, including fixture verification and independent source review. Recheck the four-hour bound at leaf JIT.

**Blocked by** [C87 / #240](../240/story.md), [C88 / #241](../241/story.md).

**Blocking** none.

**Owned areas** src/aitm_core/cli/managed_pr.py; packages/aitm-core/tests/integration/test_c89.py.

## Acceptance criteria

- [ ] Through the installed entrypoint, invoke authorized push/refresh, ready/retarget, merge and scoped PR, review and CI evidence reads through the same Core dispatcher. Compare help, catalog, typed results and denied routes. Keep unavailable host operations visible as unavailable. Skill/MCP parity and real hosted controls are the receiving packages' fixtures.
- [ ] Run the named Core test module and affected contracts, then retain exact review and delivery evidence under the leaf's applicable plan.

[Accepted parent amendment](../../000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md) · [Child reconciliation](../../000/2/plan/2026-11-11-2-governed-pr-lifecycle-reconciliation.md#c89).

The leaf's own applicable Design, Plan, JIT and pickup authority are separate.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **20** · **P1/S** · **3.5 agent-hours**. Design accepted for this manual workflow through issue #490 with scope entry **C89**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Verified delivery

Signed by the Codex delivery coordinator at `2026-12-10T09:24:33Z`. [PR #1135](https://github.com/kburson/aitm/pull/1135) landed on `codex/490-integration` at `13d7b4dcb1e04c3f6d3523d4d127c1fa63d1200e`. The ordered parents and result tree match the independently accepted candidate. All 109 selected Core qualification nodes passed in authenticated CI. [Hosted Core proof](plan/pr-1135-initial-core.json) · [Independent source acceptance](plan/reviews/pr-1135-initial-source-acceptance.md) · [Reviewed verifier](plan/pr-1135-initial-reviewed-verifier.json)

C89 installs eight governed PR and evidence commands through the existing Core dispatcher. The mounted test exercised the scoped operational gates, separate source and target refresh, exact original merge recovery without duplicate sends, and retained structured Review findings while comment projection was pending.

## Actual clock time

Partial Actual of 840.806 measured agent-seconds (0.23355722 hours). Measured activity covers the attributable planning and implementation intervals through the exact source cutoff. Explicit passive mailbox waits, independent review duration, hosted CI, and unallocated coordinator time are outside measured Actual. [Timing evidence](attachments/timing/ep21-clock.json)

## Agent Cost

| Attributed work | Cached input tokens | New input tokens | Output tokens | Provider-reported cost | Billed cost |
| --- | ---: | ---: | ---: | --- | --- |
| Codex C89 boundary inventory | 2,140,928 | 20,159 | 3,657 | Unknown | Unknown |
| Codex C89 JIT draft | 2,638,976 | 19,310 | 4,456 | Unknown | Unknown |
| Codex C89 JIT refinement | 1,950,848 | 7,064 | 3,051 | Unknown | Unknown |
| Codex C89 plan feasibility | 2,409,984 | 11,674 | 1,080 | Unknown | Unknown |
| Codex C89 implementation | 12,863,488 | 32,358 | 21,715 | Unknown | Unknown |
| Grok 4.7 initial JIT findings | 161,152 | 93,699 | 8,023 | $0.10747808 | Unknown |
| Grok 4.7 independent JIT | 634,112 | 127,970 | 12,967 | $0.22127132 | Unknown |
| Grok 4.7 exact source acceptance | 1,505,664 | 94,728 | 14,862 | $0.35069640 | Unknown |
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

