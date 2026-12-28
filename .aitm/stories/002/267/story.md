---
{
  "blocked-by": [
    143
  ],
  "blocking": [
    172,
    285
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/timing/133-native-progress-20261116-267.json",
    "plan/2026-11-13-267-measurement-plan.md",
    "plan/closure-receipt.json",
    "plan/delivery.json",
    "plan/measurement/2026-11-13-267-measurement-plan.md",
    "plan/measurement/benchmark-notes.md",
    "plan/measurement/evidence.json",
    "plan/measurement/recipe.md",
    "plan/measurement/report.md",
    "plan/reviews/267-formal-review.md",
    "plan/reviews/267-plan-review.md"
  ],
  "id": 267,
  "issue": "https://github.com/kburson/aitm/issues/267",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/2026-11-12-133-advisory-and-qualification-replan.md",
  "parent": 133,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[#133 T35L] Measure local TIA and testmon advisory performance",
  "trips": []
}
---

# [#133 T35L] Measure local TIA and testmon advisory performance

[Issue](https://github.com/kburson/aitm/issues/267)

Parent #133. Required predecessor #143, delivered. Rank 60, 3 implementation agent-hours, M, P2.

Measure local TIA and advisory pytest-testmon using disposable fixture changes on a pinned AITM revision with the normal #143 command and pinned tool versions. Compare serial full-reference inventory and outcomes, #143 advisory selection and testmon suggestions. Predeclare the expected impacted or outcome-changing IDs for each seed. Count misses against that expectation. Include a non-code change, unavailable or stale history and uncertain impact that chooses full fallback. Record missing and extra IDs, elapsed time and runner/fixture conditions. If measuring parallel execution, record the approved 80% worker calculation, private fixtures, reconciled outcomes, and capability limits.

Deliver a sanitized report and repeatable local recipe. Its results are advisory evidence for #172. This leaf owns its fixture and report. Runtime changes have their own reviewed pickup.

[Reviewed replan](https://github.com/kburson/aitm/blob/dc1317219fdc255a86b63c9ce5170a06bd61cca3/.aitm/stories/001/133/plan/2026-11-12-133-advisory-and-qualification-replan.md)

## Pickup order

Rank 60 pickup is blocked by owner sequencing until Rank 50 #146 is resolved. [Rank order](../../001/133/plan/2026-11-12-133-rank-order.md).

## Rank 60 advisory pickup

The Rank 50 replacement is recorded. The prior Rank 60 pickup hold has ended. Keep the existing advisory scope and completed prerequisite #143. Its measurements are retained for advisory evaluation under the revised #133 plan. [Replan](https://github.com/kburson/aitm/blob/62b2c5f5af388a1b889c8440d91bc89a365effbd/.aitm/stories/001/133/plan/2026-11-12-133-ci-warning-manual-recovery-replan.md).

## Predeclared measurement

[Plan](plan/2026-11-13-267-measurement-plan.md) · [Independent plan review](plan/reviews/267-plan-review.md).

## Reviewed local advisory measurement

[Sanitized report](plan/measurement/report.md) · [Exact outcomes](plan/measurement/evidence.json) · [Reproduction recipe](plan/measurement/recipe.md) · [Independent review](plan/reviews/267-formal-review.md).

## Delivery

[Verified measurement delivery](plan/delivery.json).

## Closure

[Verified closure receipt](plan/closure-receipt.json).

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

