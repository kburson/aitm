---
{
  "blocked-by": [
    8,
    15,
    23,
    27,
    31,
    48,
    500,
    504,
    505
  ],
  "blocking": [],
  "children": [
    50,
    58,
    63,
    64
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/483-native-engagement-1-483.json",
    "draft.md",
    "plan/2026-11-29-dev-admission.md",
    "plan/2026-11-29-planning-admission.md",
    "plan/2026-11-30-c19-git-boundary-prerequisite.md",
    "plan/2026-11-30-core-ci-sharding-prerequisite.md",
    "plan/2026-11-30-ep14-final-native-readback.json",
    "plan/2026-11-30-integration-github-boundary.md",
    "plan/2026-11-30-integration-timing-audit.md",
    "plan/2026-11-30-integration-timing-warning-delivery.md",
    "plan/2026-11-30-pr-616-actual.json",
    "plan/2026-11-30-pr-616-branch-gates.json",
    "plan/2026-11-30-pr-616-close-timing.json",
    "plan/2026-11-30-pr-616-completed.json",
    "plan/2026-11-30-pr-616-composition.json",
    "plan/2026-11-30-pr-616-delivery.json",
    "plan/2026-11-30-pr-616-disposition.json",
    "plan/2026-11-30-pr-616-done.json",
    "plan/2026-11-30-pr-616-hosted.json",
    "plan/2026-11-30-pr-616-integration-alerts.json",
    "plan/2026-11-30-pr-616-link-timing.json",
    "plan/2026-11-30-pr-616-linked.json",
    "plan/2026-11-30-pr-616-linux-composed-proof.json",
    "plan/2026-11-30-pr-616-macos-composed-proof.txt",
    "plan/2026-11-30-pr-616-native-review-transition.json",
    "plan/2026-11-30-pr-616-premerge-gates.json",
    "plan/2026-11-30-pr-616-premerge-verifier.json",
    "plan/2026-11-30-pr-616-readiness.json",
    "plan/2026-11-30-pr-616-source-sar.json",
    "plan/2026-11-30-pr-616-source-sar.md",
    "plan/2026-11-30-pr-616-trunk-native-rules.json",
    "plan/2026-11-30-pr-616-trunk-push-jobs.json",
    "plan/2026-11-30-pr-616-trunk-push.json",
    "plan/2026-11-30-pr-616-verifier-before-readiness.json",
    "retro/2026-11-30-483-delivery.md"
  ],
  "id": 483,
  "issue": "https://github.com/kburson/aitm/issues/483",
  "kind": "epic",
  "last-worktree": "da9c1af87971322ce693a1905874c4fe0fce79b5daddbcce66f604e78044db8c",
  "origin": ".aitm/stories/004/483/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Durable actions and installed extension composition",
  "trips": []
}
---

# [Epic] Core — Durable actions and installed extension composition

[Issue](https://github.com/kburson/aitm/issues/483)

**GitHub issue:** [#483](https://github.com/kburson/aitm/issues/483)

## Scope

Replay a retained action from a second clone; prove installed extension enablement and epic required-scope reconciliation.

Parent: #1. Core coordination: #2. State: Ready for Planning.

## Delivery

Integration owner: #58. Require verified sibling deliveries #50, #63, #64, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #8, #15, #23, #27, #31, #48, #500, #504, #505.

## Children

- #50 · C43 · 4 h
- #63 · C62 · 4 h
- #64 · C63 · 3.5 h
- #58 · C64 · 3 h

Estimate: **14.5 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **140** · **P1/Feature** · **14.5 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP14**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## EP14 delivery

[Native Linked PR #616](https://github.com/kburson/aitm/pull/616) · [Coordinator sign-off and native history](retro/2026-11-30-483-delivery.md).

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

