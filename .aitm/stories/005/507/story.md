---
{
  "blocked-by": [
    38,
    40,
    46
  ],
  "blocking": [
    65,
    80,
    241,
    513
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/c103-native-engagement-1-507.json",
    "attachments/timing/c103-native-engagement-2-507.json",
    "draft.md",
    "plan/2026-11-30-dev-admission.json",
    "plan/2026-11-30-dev-admission.md",
    "plan/2026-11-30-planning-admission.json",
    "plan/2026-11-30-planning-admission.md",
    "plan/2026-11-30-pr-629-after-readiness-gates.json",
    "plan/2026-11-30-pr-629-before-readiness-gates.json",
    "plan/2026-11-30-pr-629-coordinator-disposition.md",
    "plan/2026-11-30-pr-629-delivery.json",
    "plan/2026-11-30-pr-629-final-pr-gates.json",
    "plan/2026-11-30-pr-629-github-landing.json",
    "plan/2026-11-30-pr-629-hosted.json",
    "plan/2026-11-30-pr-629-integration-alerts.json",
    "plan/2026-11-30-pr-629-native-review.json",
    "plan/2026-11-30-pr-629-packet-identity.json",
    "plan/2026-11-30-pr-629-readiness.json",
    "plan/2026-11-30-pr-629-review-admission.md",
    "plan/2026-11-30-pr-629-source-sar.json",
    "plan/2026-11-30-pr-629-source-sar.md",
    "plan/2026-11-30-pr-629-target-branch-gates.json",
    "plan/2026-11-30-pr-629-target-rules.json",
    "plan/2026-11-30-pr-629-verifier-before-readiness.json",
    "plan/2026-11-30-pr-629-verifier-premerge.json",
    "retro/2026-11-30-507-agent-cost.md",
    "retro/2026-11-30-507-delivery.md",
    "retro/2026-11-30-507-native-completion.json"
  ],
  "id": 507,
  "issue": "https://github.com/kburson/aitm/issues/507",
  "kind": "story",
  "last-worktree": "0eb41cf7875f116387a5ceddb8444c0b2d01cb2bbe798520f2cabb10fdf34b4b",
  "origin": ".aitm/stories/005/507/events.jsonl#L1",
  "parent": 484,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C103] Uncertain-merge and post-delivery recovery fence",
  "trips": []
}
---

# [Core C103] Uncertain-merge and post-delivery recovery fence

[Issue](https://github.com/kburson/aitm/issues/507)

**GitHub issue:** [#507](https://github.com/kburson/aitm/issues/507)

## Current scope and parent

Parent: #484. Core coordination: #2. State: Ready for Planning.

`src/aitm_core/machine/delivery_fence.py` · `admit_after_delivery_observation(snapshot, operation) -> AdmissionResult`. `tests/integration/test_c103.py` denies incompatible operations during uncertain merge, reconciles the exact result, and allows only supported evidence and closeout after verified delivery.

**Estimate:** 3.5 implementation agent-hours including verification and review. **Blocked by:** #38, #40, #46.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **30** · **P1/S** · **3.5 agent-hours**. Design accepted for this manual workflow through issue #484 with scope entry **C103**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Delivery

[Verified C103 delivery](retro/2026-11-30-507-delivery.md) · [Agent Cost](retro/2026-11-30-507-agent-cost.md).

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

