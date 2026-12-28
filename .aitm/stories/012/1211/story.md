---
{
  "blocked-by": [
    1207
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/delivery-checklist.md",
    "plan/reviews/claude-91229006a70b.json",
    "plan/reviews/claude-91229006a70b.md",
    "plan/selection.md",
    "retro/delivery.md",
    "retro/signoff.md"
  ],
  "id": 1211,
  "issue": "https://github.com/kburson/aitm/issues/1211",
  "kind": "story",
  "origin": ".aitm/stories/011/1199/story.md",
  "parent": 1199,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Metrics 12] Exclude incompatible measurements from effort calibration",
  "trips": []
}
---

# [Metrics 12] Exclude incompatible measurements from effort calibration

[Issue](https://github.com/kburson/aitm/issues/1211)

[GitHub issue #1211](https://github.com/kburson/aitm/issues/1211) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1226](https://github.com/kburson/aitm/pull/1226) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Provide #523 with a reproducible eligibility decision for every candidate estimate and outcome. Keep data quality independent of model implementation.

Parent #1199 · Done · P2 · S · Preliminary estimate of 3 implementation agent-hours.

**Blocked by** #1207

## Acceptance criteria

- [x] Require an authenticated pre-work effort estimate, matching scope and units, final close lineage, complete attributed effort and stable evidence version. Exclude elapsed-only or mixed-scope pairs.
- [x] Reject imputed estimates, historical reconstructions, cancellation placeholders, incomplete attribution, duplicated parent and child samples, and shared windows posing as independent labels. Preserve rejection reasons.
- [x] Prove a valid synthetic effort pair is admitted, the #522 historical corpus retains its zero eligible training rows under existing evidence, and corrections cannot leak into a frozen evaluation set.

## Verification and handoff

Publish a versioned selection report and negative fixtures. Leave sample sufficiency, holdout evaluation and model activation to #523.

At pickup, review the scope, estimate, execution strategy and file ownership. Start with isolated unit tests and controlled clocks or provider fakes. Use integration tests only at external API boundaries. Retain sanitized evidence and document any missing coverage.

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

