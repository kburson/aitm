---
{
  "blocked-by": [
    15,
    23,
    27,
    31,
    48,
    58,
    497,
    502,
    504,
    505
  ],
  "blocking": [],
  "children": [
    79,
    80,
    81,
    82,
    506,
    507
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/ep484-native-engagement-1-484.json",
    "draft.md",
    "plan/2026-11-30-dev-admission.json",
    "plan/2026-11-30-dev-admission.md",
    "plan/2026-11-30-ep15-review-hold.md",
    "plan/2026-11-30-kickoff-actual-readback.json",
    "plan/2026-11-30-native-status-timeline.json",
    "plan/2026-11-30-planning-admission.json",
    "plan/2026-11-30-planning-admission.md",
    "plan/2026-12-07-ep15-current-trunk-replan.md",
    "plan/2026-12-08-pr-624-close-after.json",
    "plan/2026-12-08-pr-624-composition.json",
    "plan/2026-12-08-pr-624-coverage-gate.json",
    "plan/2026-12-08-pr-624-delivery.json",
    "plan/2026-12-08-pr-624-disposition.md",
    "plan/2026-12-08-pr-624-github-landing.json",
    "plan/2026-12-08-pr-624-native-readiness.json",
    "plan/2026-12-08-pr-624-review-transport.json",
    "plan/2026-12-08-pr-624-source-sar.json",
    "plan/2026-12-08-pr-624-source-sar.md",
    "plan/2026-12-08-pr-624-trunk-landing.md",
    "plan/2026-12-08-pr-624-trunk-runs.json",
    "plan/2026-12-08-pr-624-verifier-premerge.json",
    "retro/2026-12-08-484-agent-cost.md",
    "retro/Epic-aggregate-metrics.md"
  ],
  "id": 484,
  "issue": "https://github.com/kburson/aitm/issues/484",
  "kind": "epic",
  "last-worktree": "0eb41cf7875f116387a5ceddb8444c0b2d01cb2bbe798520f2cabb10fdf34b4b",
  "origin": ".aitm/stories/004/484/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Installed lifecycle guards and recovery",
  "trips": []
}
---

# [Epic] Core — Installed lifecycle guards and recovery

[Issue](https://github.com/kburson/aitm/issues/484)

**GitHub issue:** [#484](https://github.com/kburson/aitm/issues/484)

## Scope

Exercise the installed guard and explanation paths, same-attempt rework, and post-delivery mutation fencing.

Parent: #1. Core coordination: #2. State: Ready for Planning.

## Delivery

Integration owner: #81. Require verified sibling deliveries #79, #80, #82, #506, #507, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #15, #23, #27, #31, #48, #58, #497, #502, #504, #505.

## Children

- #79 · C76 · 3 h
- #80 · C79 · 4 h
- #81 · C78 · 4 h
- #82 · C75 · 3.5 h
- #506 · C102 · 3.5 h
- #507 · C103 · 3.5 h

Estimate: **21.5 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **150** · **P1/Feature** · **21.5 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP15**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## EP15 delivery

[Linked PR #624](https://github.com/kburson/aitm/pull/624) · [Delivery receipt](plan/2026-12-08-pr-624-delivery.json) · [Direct Agent Cost](retro/2026-12-08-484-agent-cost.md) · [Epic aggregate metrics](retro/Epic-aggregate-metrics.md).

[Verified trunk landing and push checks](plan/2026-12-08-pr-624-trunk-landing.md).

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

