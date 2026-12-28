---
{
  "blocked-by": [
    80,
    237
  ],
  "blocking": [
    240,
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
    "attachments/timing/2026-12-10-source-turn-attribution.json",
    "plan/2026-12-09-jit-acceptance.json",
    "plan/2026-12-09-jit.md",
    "plan/2026-12-10-test-candidate.json",
    "plan/pr-1131-premerge-readback.json",
    "plan/pr-1131-refresh1-candidate.json",
    "plan/pr-1131-refresh1-core.json",
    "plan/pr-1131-refresh1-verifier.json",
    "plan/pr-1131-reviewed-verifier.json",
    "plan/reviews/2026-12-09-initial-jit-findings.json",
    "plan/reviews/2026-12-09-initial-jit-findings.md",
    "plan/reviews/2026-12-09-jit-review.md",
    "plan/reviews/pr-1131-refresh1-sar.json",
    "plan/reviews/pr-1131-refresh1-sar.md",
    "retro/2026-12-10-238-closeout-readback.json",
    "retro/2026-12-10-238-delivery-retro.md",
    "retro/pr-1131-verified-landing.json"
  ],
  "id": 238,
  "issue": "https://github.com/kburson/aitm/issues/238",
  "kind": "story",
  "origin": ".aitm/stories/000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md",
  "parent": 489,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C85] Terminal managed PR and worktree retirement",
  "trips": []
}
---

# [Core C85] Terminal managed PR and worktree retirement

[Issue](https://github.com/kburson/aitm/issues/238)

## Accepted workflow reconciliation

[Core plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md) · [Native reconciliation receipt](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-26-core-native-reconciliation-receipt.json).

Current parent: [#489](https://github.com/kburson/aitm/issues/489). Key: C85. Estimate: **4 h**. Blocked by: #80, #237.

Register composed source for Dev, mount pickup and governed PR operations through the shared catalog, and require local proof before push and current hosted CI/XPR for merge. Retirement happens after verified closeout under its retained dependent fence. C100/C101 prove the mounted order and parity.

The earlier decomposition below is retained as historical provenance. Current behavior and tests follow the accepted replan.

[GitHub issue #238](https://github.com/kburson/aitm/issues/238) · [Parent #2](../../000/2/story.md) · Backlog.

## Scope

Replay-safe terminal retirement orchestration using the dependent fence, exact receipts and owning worktree manager.

**Estimate** 4 implementation agent-hours, P1/S, including fixture verification and independent source review. Recheck the four-hour bound at leaf JIT.

**Blocked by** [C79 / #80](../../000/80/story.md), [C83 / #237](../237/story.md).

**Blocking** [C87 / #240](../240/story.md).

**Owned areas** src/aitm_core/managed/retire.py; packages/aitm-core/tests/integration/test_c85.py.

## Acceptance criteria

- [ ] After completion or abandonment, reconcile effects, retain a merged PR and delivery mapping, close an open abandoned PR and retire only the bound exact ref and owned worktree. Verify outstanding dependents, conditional delete or hold, host retarget invalidation, and a recoverable scrap source before deletion. Lost responses resume the same terminal intent.
- [ ] Run the named Core test module and affected contracts, then retain exact review and delivery evidence under the leaf's applicable plan.

[Accepted parent amendment](../../000/2/plan/2026-11-11-2-governed-pr-and-branch-lifecycle.md) · [Child reconciliation](../../000/2/plan/2026-11-11-2-governed-pr-lifecycle-reconciliation.md#c85).

The leaf's own applicable Design, Plan, JIT and pickup authority are separate.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **10** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #489 with scope entry **C85**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Verified delivery

[Linked PR #1131](https://github.com/kburson/aitm/pull/1131) landed the independently accepted C85 retirement tree on the EP20 integration branch. [Implementer sign-off and Agent Cost](retro/2026-12-10-238-delivery-retro.md) · [Verified landing](retro/pr-1131-verified-landing.json) · [GitHub closure and Project Done readback](retro/2026-12-10-238-closeout-readback.json).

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

