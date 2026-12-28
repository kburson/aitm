---
{
  "blocked-by": [
    8,
    13,
    31,
    35,
    500,
    504,
    505
  ],
  "blocking": [],
  "children": [
    45,
    46,
    47,
    48,
    49,
    77,
    608
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/ep13-hosted-qualification-hold-482.json",
    "draft.md",
    "plan/2026-11-28-dev-admission.md",
    "plan/2026-11-28-ep13-amendment-native-readback.json",
    "plan/2026-11-28-ep13-amendment-review-r1.json",
    "plan/2026-11-28-ep13-amendment-review-r1.md",
    "plan/2026-11-28-ep13-amendment-review.json",
    "plan/2026-11-28-ep13-amendment-review.md",
    "plan/2026-11-28-ep13-discovered-prerequisite-amendment.md",
    "plan/2026-11-28-planning-admission.md",
    "plan/2026-11-29-native-completed-readback.json",
    "plan/2026-11-29-pr-605-actual-readback.json",
    "plan/2026-11-29-pr-605-branch-gates.json",
    "plan/2026-11-29-pr-605-composition.json",
    "plan/2026-11-29-pr-605-delivery.json",
    "plan/2026-11-29-pr-605-hosted.json",
    "plan/2026-11-29-pr-605-linux-composed-proof.txt",
    "plan/2026-11-29-pr-605-macos-composed-proof.txt",
    "plan/2026-11-29-pr-605-native-review-transition.json",
    "plan/2026-11-29-pr-605-premerge-verifier.json",
    "plan/2026-11-29-pr-605-qualification-after-614-start.json",
    "plan/2026-11-29-pr-605-qualification-hold-composition.json",
    "plan/2026-11-29-pr-605-qualification-hold-exact-core-linux-diagnostic.txt",
    "plan/2026-11-29-pr-605-qualification-hold-linux-composed-proof.txt",
    "plan/2026-11-29-pr-605-qualification-hold-macos-composed-proof.txt",
    "plan/2026-11-29-pr-605-qualification-hold.json",
    "plan/2026-11-29-pr-605-qualification-hold.md",
    "plan/2026-11-29-pr-605-readiness.json",
    "plan/2026-11-29-pr-605-source-sar.json",
    "plan/2026-11-29-pr-605-source-sar.md",
    "plan/2026-11-29-pr-605-stale-event-recovery.json",
    "plan/2026-11-29-pr-605-synchronized-qualification.json",
    "plan/2026-11-29-pr-605-trunk-push.json",
    "plan/2026-11-29-pr-605-verifier-before-readiness.json",
    "retro/2026-11-29-482-delivery.md"
  ],
  "id": 482,
  "issue": "https://github.com/kburson/aitm/issues/482",
  "kind": "epic",
  "last-worktree": "b83b3b80a45f8580369093645c151ecf16e60615ad2212296ae2364a2cf7e415",
  "origin": ".aitm/stories/004/482/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Core — Source review, delivery and sign-off evidence",
  "trips": []
}
---

# [Epic] Core — Source review, delivery and sign-off evidence

[Issue](https://github.com/kburson/aitm/issues/482)

**GitHub issue:** [#482](https://github.com/kburson/aitm/issues/482)

## Scope

Bind review to exact source, verify target mutation and recover the sign-off inputs.

Parent: #1. Core coordination: #2. State: Done.

## Delivery

Integration owner: #48. Require verified sibling deliveries #77, #608, #45, #46, #47, #49, the exact composed-tree proof, and the applicable CI and review gates before trunk admission. Resource-only preparation may precede sibling delivery.

Required upstream trunk receipts: #8, #13, #31, #35, #500, #504, #505.

## Children

- #77 · C73 · 3 h
- #608 · Discovered binding and capture prerequisite · 4 h
- #45 · C38 · 4 h
- #46 · C39 · 3.5 h
- #47 · C40 · 3 h
- #48 · C41 · 4 h
- #49 · C42 · 4 h

Estimate: **25.5 implementation agent-hours**, including verification and review. [Reviewed implementation plan](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-configured-workflow-implementation-plan.md) · [Accepted delivery ledger](https://github.com/kburson/aitm/blob/0945941c6c024b6dd621202b2456696ae1df0154/.aitm/stories/000/2/plan/2026-11-26-core-mini-epic-ledger.md).

## Core kickoff — 2026-11-27

**Ready for Planning** · rank **130** · **P1/Feature** · **21.5 agent-hours**. Design accepted for this manual workflow through issue #1 with scope entry **EP13**. [Reviewed kickoff and pinned evidence](https://github.com/kburson/aitm/blob/planning/.aitm/stories/000/2/plan/2026-11-27-core-kickoff/kickoff.md).

## Reviewed EP13 amendment

The delivery order is #77, #608, #45, #46, #47, #49 and #48. The rank-15 landing is required before #45 resumes and is included in #48's exact composed delivery. [Accepted amendment](https://github.com/kburson/aitm/blob/bffb4c403185d0c098887c263ec232866b4284dc/.aitm/stories/004/482/plan/2026-11-28-ep13-discovered-prerequisite-amendment.md) · [Native readback](plan/2026-11-28-ep13-amendment-native-readback.json).

## Verified trunk delivery

[Linked PR #605](https://github.com/kburson/aitm/pull/605) · [Coordinator sign-off, exact receipts and Agent Cost](retro/2026-11-29-482-delivery.md).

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

