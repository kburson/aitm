---
{
  "blocked-by": [
    51,
    72,
    229,
    522,
    1199
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "design/reviews/spec/2026-11-27-rubric-design-review-e3cc08fe8be7c89350666f9039583e47/review-e3cc08fe8be7c89350666f9039583e47-author-response-1.md",
    "design/reviews/spec/2026-11-27-rubric-design-review-e3cc08fe8be7c89350666f9039583e47/review-e3cc08fe8be7c89350666f9039583e47-review-manifest.md",
    "design/reviews/spec/2026-11-27-rubric-design-review-e3cc08fe8be7c89350666f9039583e47/review-e3cc08fe8be7c89350666f9039583e47-reviewer-response-1.md",
    "design/reviews/spec/2026-11-27-rubric-design-review-e3cc08fe8be7c89350666f9039583e47/review-e3cc08fe8be7c89350666f9039583e47-reviewer-response-2.md",
    "design/rubric-design.md",
    "draft.md"
  ],
  "id": 523,
  "issue": "https://github.com/kburson/aitm/issues/523",
  "kind": "epic",
  "origin": ".aitm/drafts/2026-11/20261108-1310-rubric/draft.md",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "backlog",
  "title": "[Epic] M8 Adaptive agent-effort estimation rubric",
  "trips": []
}
---

# [Epic] M8 Adaptive agent-effort estimation rubric

[Issue](https://github.com/kburson/aitm/issues/523)

[#523](https://github.com/kburson/aitm/issues/523) · Parent [#1](../../000/1/story.md) · Backlog

## Scope

Build and validate an optional, adaptive story-effort estimator using released Core records, qualified Actual, and the sealed corpus from [#522](https://github.com/kburson/aitm/issues/522).

## Prerequisites

Native prerequisites include [#51](https://github.com/kburson/aitm/issues/51), [#72](https://github.com/kburson/aitm/issues/72), [#229](https://github.com/kburson/aitm/issues/229), [#522](https://github.com/kburson/aitm/issues/522) and [#1199](https://github.com/kburson/aitm/issues/1199).

#229 is the tracked qualified-Actual route. #228 may replace that edge after equivalent evidence has been verified and the dependency decision recorded.

## Design

[Draft design](design/rubric-design.md) · [Graduated draft](draft.md) · [Native readback](../../000/1/plan/2026-11-26-m7-m8-graduation.json). Size, estimate, and bounded child decomposition remain for refinement.

## Reviewed sizing and delivery order

**Rank 490 · Feature · 21.5 implementation agent-hours.** Installed adaptive estimator and fixture-qualified feedback pipeline. Real-data model activation has separate sufficiency and evaluation gates. [Claude Opus 5.5 XPR](design/reviews/spec/2026-11-27-rubric-design-review-e3cc08fe8be7c89350666f9039583e47/review-e3cc08fe8be7c89350666f9039583e47-review-manifest.md).

## Effort eligibility after #522

#1199 is a required predecessor to this epic. Retain the existing Core and history prerequisites. Use #1211 eligibility decisions and #1210 reconciliation evidence before fitting or evaluating an effort estimator.

- [ ] Match a recorded pre-work effort estimate to complete, independently attributed Agent Effort for the same scope and version. Native Actual alone cannot establish engaged agent-hours.
- [ ] Reject elapsed-only windows, backfilled estimates, retrospective timing proxies, cancellation zeros, unknown shared allocations and overlapping parent/child examples. Retain auditable exclusion reasons and keep related deliveries together in evaluation splits.
- [ ] Preserve the #522 corpus finding of zero eligible training rows under its original evidence. Demonstrate the insufficient-data outcome and retain the independent sample sufficiency, baseline and held-out evaluation gates before numeric activation.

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

