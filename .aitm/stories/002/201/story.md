---
{
  "blocked-by": [
    199
  ],
  "blocking": [
    119,
    202
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/2026-11-10-201-durable-revision-succession-plan-held-r1.md",
    "plan/2026-11-10-201-durable-revision-succession-plan.md",
    "plan/2026-11-10-201-pickup-review-r1.md",
    "plan/2026-11-10-201-pickup-review-r2.md",
    "plan/close-dependency-readback.json",
    "plan/delivery-checklist.md",
    "plan/hosted-ci-receipt.json",
    "plan/hosted-ci-replacement-receipt.json",
    "plan/post-ci-source-review-held-r1.md",
    "plan/post-ci-source-review.md",
    "retro/2026-11-10-201-journal-adjudication-implementer-retrospective.md",
    "retro/2026-11-10-201-store-migration-implementer-retrospective.md"
  ],
  "id": 201,
  "issue": "https://github.com/kburson/aitm/issues/201",
  "kind": "story",
  "origin": ".aitm/stories/001/100/plan/multi-project-usage-monitor-implementation-plan.md",
  "parent": 100,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[M08b2] Durable causal revision succession",
  "trips": []
}
---

# [M08b2] Durable causal revision succession

[Issue](https://github.com/kburson/aitm/issues/201)

[GitHub issue #201](https://github.com/kburson/aitm/issues/201) · [Epic #100](../100/story.md) · [Exact split](../199/plan/2026-11-10-199-m08b-proof-split.md)

Use #199 writer-issued proof to reserve exact successors whose predecessor material equals the durable head, retain verified older no-op and historic views across restart, and migrate the dormant v1 store only through reviewed exact schema compatibility. Keep every unresolved source, quota and scope replay obligation. No destination write or ACK.

Project 24 Rank 226. Size and Estimate follow its own independent Refine and JIT. Start Date follows Develop.

## Accepted pickup

[Exact #201 JIT](plan/2026-11-10-201-durable-revision-succession-plan.md) passed its [second independent review](plan/2026-11-10-201-pickup-review-r2.md). #199 is Closed Completed and Project Done. #201 stays a direct #119 and #202 prerequisite. The earlier-cursor cold-read fixture is a hard gate.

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

