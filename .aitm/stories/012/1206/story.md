---
{
  "blocked-by": [
    1203
  ],
  "blocking": [
    1207
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/delivery-checklist.md",
    "plan/reviews/claude-f982b377c05c.json",
    "plan/reviews/claude-f982b377c05c.md",
    "retro/delivery.md",
    "retro/signoff.md"
  ],
  "id": 1206,
  "issue": "https://github.com/kburson/aitm/issues/1206",
  "kind": "story",
  "origin": ".aitm/stories/011/1199/story.md",
  "parent": 1199,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Metrics 07] Reconcile agent usage, pricing and billed cost by assignment",
  "trips": []
}
---

# [Metrics 07] Reconcile agent usage, pricing and billed cost by assignment

[Issue](https://github.com/kburson/aitm/issues/1206)

[GitHub issue #1206](https://github.com/kburson/aitm/issues/1206) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1222](https://github.com/kburson/aitm/pull/1222) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Connect session receipts and independent provider evidence to the roster using the existing #493 extension. Keep estimates and verified charges separately auditable.

Parent #1199 · Done · P2 · M · Preliminary estimate of 4 implementation agent-hours.

**Blocked by** #1203

## Acceptance criteria

- [x] Capture provider, model, actor, assignment, attempt, invocation identity, duration, cached input, new input and output. Retain provider semantics for cache creation and reasoning. No known quantity implies a verified bill.
- [x] Version currency, rate basis, cutoff and price source. Handle unsupported models, partial quantities, subscription pricing and late corrections. Keep observed subtotals and missing coverage visible.
- [x] Reconcile independent Codex, Claude and Grok examples, concurrent requests and shared reviews. Retries with new usage count once each. Duplicate exports are idempotent. Timing remains readable when pricing is unavailable.

## Verification and handoff

Deliver sanitized receipts, independently calculated token and cost totals, and evidence that private provider data stays local.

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

