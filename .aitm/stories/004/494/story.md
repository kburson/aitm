---
{
  "blocked-by": [],
  "blocking": [
    497
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/epic-1-native-recovery-20261129-494.json",
    "draft.md",
    "plan/2026-11-27-hosted-ci-applicability.md",
    "plan/2026-11-27-pickup-review.md",
    "plan/2026-11-27-pickup.md",
    "plan/2026-11-27-pr-535-grok-sar-r1.md",
    "plan/2026-11-27-pr-535-grok-sar-r2.md",
    "plan/2026-11-27-pr-535-grok-sar.md",
    "plan/delivery-checklist.md",
    "retro/2026-11-27-delivery.md"
  ],
  "id": 494,
  "issue": "https://github.com/kburson/aitm/issues/494",
  "kind": "story",
  "last-worktree": "d75b64ddb7a98683e51431871b0ebc2462ae0d050829eaa8c90d1efa3cd31aa4",
  "origin": ".aitm/stories/004/494/events.jsonl#L1",
  "parent": 471,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C107] Inventory legacy guard conditions and exceptions",
  "trips": []
}
---

# [Core C107] Inventory legacy guard conditions and exceptions

[Issue](https://github.com/kburson/aitm/issues/494)

**GitHub issue:** [#494](https://github.com/kburson/aitm/issues/494)

## Current scope and parent

Parent: #471. Core coordination: #2. State: Ready for Planning.

`docs/architecture/legacy-sdlc/guard-facts.md`. For each pinned guard family record trigger, role/kind, exact inputs, broader activation and exception tests, and policy choices. Account for distinct discussion, hierarchy, WIP, ownership and blocker rules.

**Estimate:** 4 implementation agent-hours including verification and review. **Blocked by:** None.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **10** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #471 with scope entry **C107**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Done

[PR #535](https://github.com/kburson/aitm/pull/535) · [Verified delivery, sign-off and Agent Cost](retro/2026-11-27-delivery.md). GitHub issue closed at 2026-11-27T10:50:31Z. Project #24 read back Done.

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
{}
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

