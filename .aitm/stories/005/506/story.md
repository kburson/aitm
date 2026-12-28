---
{
  "blocked-by": [
    37,
    40,
    45
  ],
  "blocking": [
    65,
    80,
    513
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/c102-native-engagement-1-506.json",
    "attachments/timing/c102-native-engagement-2-506.json",
    "draft.md",
    "plan/2026-11-30-dev-admission.json",
    "plan/2026-11-30-dev-admission.md",
    "plan/2026-11-30-planning-admission.json",
    "plan/2026-11-30-planning-admission.md",
    "plan/2026-11-30-pr-626-after-readiness-gates.json",
    "plan/2026-11-30-pr-626-before-readiness-gates.json",
    "plan/2026-11-30-pr-626-coordinator-disposition.md",
    "plan/2026-11-30-pr-626-delivery.json",
    "plan/2026-11-30-pr-626-final-pr-gates.json",
    "plan/2026-11-30-pr-626-github-landing.json",
    "plan/2026-11-30-pr-626-hosted.json",
    "plan/2026-11-30-pr-626-integration-alerts.json",
    "plan/2026-11-30-pr-626-native-review.json",
    "plan/2026-11-30-pr-626-packet-identity.json",
    "plan/2026-11-30-pr-626-readiness.json",
    "plan/2026-11-30-pr-626-review-admission.md",
    "plan/2026-11-30-pr-626-source-sar.json",
    "plan/2026-11-30-pr-626-source-sar.md",
    "plan/2026-11-30-pr-626-target-branch-gates.json",
    "plan/2026-11-30-pr-626-target-rules.json",
    "plan/2026-11-30-pr-626-verifier-before-readiness.json",
    "plan/2026-11-30-pr-626-verifier-premerge.json",
    "retro/2026-11-30-506-agent-cost.md",
    "retro/2026-11-30-506-delivery.md",
    "retro/2026-11-30-506-native-completion.json"
  ],
  "id": 506,
  "issue": "https://github.com/kburson/aitm/issues/506",
  "kind": "story",
  "last-worktree": "0eb41cf7875f116387a5ceddb8444c0b2d01cb2bbe798520f2cabb10fdf34b4b",
  "origin": ".aitm/stories/005/506/events.jsonl#L1",
  "parent": 484,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C102] Same-attempt Review to Dev rework",
  "trips": []
}
---

# [Core C102] Same-attempt Review to Dev rework

[Issue](https://github.com/kburson/aitm/issues/506)

**GitHub issue:** [#506](https://github.com/kburson/aitm/issues/506)

## Current scope and parent

Parent: #484. Core coordination: #2. State: Ready for Planning.

`src/aitm_core/machine/rework.py` · `resume_implementation_for_rework(request) -> OperationResult`. `tests/integration/test_c102.py` retains attempt, generation, consumed expansion, and earlier findings while restarting the applicable clock, revokes obsolete approval, and handles failed review equivalence or explicit invalidation.

**Estimate:** 3.5 implementation agent-hours including verification and review. **Blocked by:** #37, #40, #45.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **20** · **P1/S** · **3.5 agent-hours**. Design accepted for this manual workflow through issue #484 with scope entry **C102**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Delivery

[Verified C102 delivery](retro/2026-11-30-506-delivery.md) · [Agent Cost](retro/2026-11-30-506-agent-cost.md).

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

