---
{
  "blocked-by": [
    19,
    38,
    55,
    80,
    237
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-510.json",
    "draft.md",
    "plan/2026-12-08-c98.md",
    "plan/2026-12-08-dev-admission.json",
    "plan/2026-12-08-native-pickup.json",
    "plan/2026-12-08-planning-admission.json",
    "plan/2026-12-08-pr-1078-hosted.json",
    "plan/2026-12-08-pr-1078-native-admission.json",
    "plan/2026-12-08-pr-1078-source-sar.json",
    "plan/2026-12-08-pr-1078-source-sar.md",
    "plan/2026-12-08-pr-1078-verifier-premerge.json",
    "plan/2026-12-08-pr-1078-verifier-review.json",
    "plan/2026-12-08-review-admission.json",
    "plan/2026-12-08-test-admission.json",
    "plan/reviews/2026-12-08-c98-jit-round-1.md",
    "plan/reviews/2026-12-08-c98-jit-round-2.md",
    "plan/reviews/2026-12-08-c98-jit.md",
    "retro/2026-12-08-510-agent-cost.md",
    "retro/2026-12-08-510-delivery.md",
    "retro/2026-12-08-510-grok-usage.json",
    "retro/2026-12-08-510-landing.json",
    "retro/2026-12-08-510-native-completion.json"
  ],
  "id": 510,
  "issue": "https://github.com/kburson/aitm/issues/510",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/005/510/events.jsonl#L1",
  "parent": 486,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C98] Versioned workflow cutover and reconciliation",
  "trips": []
}
---

# [Core C98] Versioned workflow cutover and reconciliation

[Issue](https://github.com/kburson/aitm/issues/510)

**GitHub issue:** [#510](https://github.com/kburson/aitm/issues/510)

## Current scope and parent

Parent: #486. Core coordination: #2. State: Ready for Planning.

`src/aitm_core/machine/cutover.py` · `reconcile_workflow_revision(request) -> CutoverResult`. `tests/integration/test_c98.py` maps early, active, and terminal records in a second clone, retains exact history, resumes a verified merge during closeout, and holds unresolved resource identity, unknown state, or pending host effects.

**Estimate:** 4 implementation agent-hours including verification and review. **Blocked by:** #19, #38, #55, #80, #237.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **50** · **P1/S** · **4 agent-hours**. Design accepted for this manual workflow through issue #486 with scope entry **C98**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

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

