---
{
  "blocked-by": [
    202
  ],
  "blocking": [
    119,
    204,
    209
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/2026-11-10-203-disposition-proof-split-held-r1.md",
    "plan/2026-11-10-203-disposition-proof-split.md",
    "plan/2026-11-10-203-native-disposition-proof-plan-held-r1.md",
    "plan/2026-11-10-203-native-disposition-proof-plan.md",
    "plan/2026-11-10-203-pickup-review-r1.md",
    "plan/2026-11-10-203-pickup-review-r2.md",
    "plan/2026-11-10-203-refine-review-r1.md",
    "plan/2026-11-10-203-refine-review-r2.md",
    "plan/baseline-id-reconciliation.json",
    "plan/close-dependency-readback.json",
    "plan/current-merge-gate-hold.json",
    "plan/delivery-checklist.md",
    "plan/hosted-ci-current-failed-a1.json",
    "plan/hosted-ci-failure-baseline-case.json",
    "plan/hosted-ci-receipt.json",
    "plan/hosted-ci-refreshed-failed-a1.json",
    "plan/hosted-ci-refreshed-historical-a2.json",
    "plan/hosted-ci-replacement-failed-a2.json",
    "plan/hosted-ci-replacement-failed.json",
    "plan/hosted-ci-replacement-historical-a3.json",
    "plan/hosted-ci-replacement-receipt.json",
    "plan/hosted-ci-resumed-receipt.json",
    "plan/native-close-receipt.json",
    "plan/native-develop-graph.json",
    "plan/native-split-receipt.json",
    "plan/post-ci-source-review-held-r1.md",
    "plan/post-ci-source-review-resumed.md",
    "plan/post-ci-source-review.md",
    "plan/project-develop-readback.json",
    "plan/project-review-resumed-readback.json",
    "plan/refreshed-baseline-id-reconciliation.json",
    "plan/resumed-baseline-id-reconciliation.json",
    "plan/verified-delivery.json",
    "retro/2026-11-11-203-codec-implementation-retrospective.md",
    "retro/2026-11-11-203-proposal-implementation-retrospective.md"
  ],
  "id": 203,
  "issue": "https://github.com/kburson/aitm/issues/203",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M08b4a] Verified native disposition proof",
  "trips": []
}
---

# [M08b4a] Verified native disposition proof

[Issue](https://github.com/kburson/aitm/issues/203)

[GitHub issue #203](https://github.com/kburson/aitm/issues/203) · [Epic #100](../100/story.md) · [Accepted Refine split](plan/2026-11-10-203-disposition-proof-split.md) · [Native graph and Project receipt](plan/native-split-receipt.json)

Require the exact current writer and an append-only native terminal receipt bound to the authenticated older owned span. Preserve strict v1 history, record the separate proof under the exact reviewed private format, and leave the effective hold and journal frontier in place. The independent ordered EOF probe verifies the receipt with an unresolved boundary and no cursor.

[#209](../209/story.md) owns atomic journal recording and coverage projection. [#210](../210/story.md) owns the effective hold and independently qualified paired settlement. [#204](../204/story.md) retains folded proof. Every disposition leaf directly gates #119.

Project 24 Rank 228. Size M, Estimate 3.85 implementation agent-hours, November 10 Start Date. [Exact JIT and delivery checkpoints](plan/delivery-checklist.md).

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

