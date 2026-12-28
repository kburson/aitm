---
{
  "blocked-by": [
    37,
    50,
    503
  ],
  "blocking": [
    237,
    240,
    513
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/native-model-recovery-20261209-509.json",
    "draft.md",
    "plan/2026-12-08-c97.md",
    "plan/2026-12-08-dev-admission.json",
    "plan/2026-12-08-dev-admission.md",
    "plan/2026-12-08-planning-admission.json",
    "plan/2026-12-08-pr-1066-disposition.md",
    "plan/2026-12-08-pr-1066-hosted.json",
    "plan/2026-12-08-pr-1066-landing.json",
    "plan/2026-12-08-pr-1066-merged.json",
    "plan/2026-12-08-pr-1066-premerge-readback.json",
    "plan/2026-12-08-pr-1066-source-sar.json",
    "plan/2026-12-08-pr-1066-source-sar.md",
    "plan/2026-12-08-pr-1066-verifier-premerge.json",
    "plan/2026-12-08-review-admission.json",
    "plan/2026-12-08-review-admission.md",
    "retro/2026-12-08-509-agent-cost.md",
    "retro/2026-12-08-509-delivery.md",
    "retro/2026-12-08-509-native-completion.json"
  ],
  "id": 509,
  "issue": "https://github.com/kburson/aitm/issues/509",
  "kind": "story",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/005/509/events.jsonl#L1",
  "parent": 485,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Core C97] Durable transition preparation and repin",
  "trips": []
}
---

# [Core C97] Durable transition preparation and repin

[Issue](https://github.com/kburson/aitm/issues/509)

**GitHub issue:** [#509](https://github.com/kburson/aitm/issues/509)

## Current scope and parent

Parent: #485. Core coordination: #2. State: Ready for Planning.

`src/aitm_core/machine/preparation.py` · `prepare_transition(request) -> PreparationResult`. `tests/integration/test_c97.py` proves the source remains Plan, published scoped intent precedes effects, and repinning after effects blocks stale planning or trip races before entry.

**Estimate:** 3.5 implementation agent-hours including verification and review. **Blocked by:** #37, #50, #503.

[Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md). The parent plan does not establish this child’s Design, Plan, JIT applicability, or implementation authority.

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **40** · **P1/S** · **3.5 agent-hours**. Design accepted for this manual workflow through issue #485 with scope entry **C97**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Planning admission — 2026-12-08

[Admission record](plan/2026-12-08-c97.md) · [Native readback](plan/2026-12-08-planning-admission.json).

## Dev admission — 2026-12-08

[Admission record](plan/2026-12-08-dev-admission.md) · [Native readback](plan/2026-12-08-dev-admission.json).

## In review admission — 2026-12-08

[Admission record](plan/2026-12-08-review-admission.md) · [Native readback](plan/2026-12-08-review-admission.json).

## Verified delivery — 2026-12-08

[Delivery evidence](retro/2026-12-08-509-delivery.md) · [Agent Cost](retro/2026-12-08-509-agent-cost.md).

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

