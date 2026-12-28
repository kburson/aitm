---
{
  "blocked-by": [],
  "blocking": [
    523,
    1384
  ],
  "children": [
    1200,
    1201,
    1202,
    1203,
    1204,
    1205,
    1206,
    1207,
    1208,
    1209,
    1210,
    1211
  ],
  "estimate": null,
  "expansions": [],
  "files": [
    "design/metrics.md",
    "design/reviews/grok-4.7-round-1.json",
    "design/reviews/grok-4.7-round-1.md",
    "plan/acceptance.md",
    "plan/activity.json",
    "plan/activity.md",
    "plan/delivery-checklist.md",
    "plan/housekeeping.md",
    "plan/implementation.md",
    "plan/reconciliation.md",
    "plan/reviews/grok-4.7-round-1.json",
    "plan/reviews/grok-4.7-round-1.md",
    "plan/reviews/grok-4.7-round-2.json",
    "plan/reviews/grok-4.7-round-2.md",
    "plan/reviews/grok-4.7-round-3.json",
    "plan/reviews/grok-4.7-round-3.md",
    "plan/reviews/grok-4.7-round-4.json",
    "plan/reviews/grok-4.7-round-4.md",
    "retro/delivery.md"
  ],
  "id": 1199,
  "issue": "https://github.com/kburson/aitm/issues/1199",
  "kind": "epic",
  "origin": ".aitm/stories/011/1199/events.jsonl#L1",
  "parent": 1,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Epic] Reliable delivery metrics and agent accounting",
  "trips": []
}
---

# [Epic] Reliable delivery metrics and agent accounting

[Issue](https://github.com/kburson/aitm/issues/1199)

[GitHub issue #1199](https://github.com/kburson/aitm/issues/1199) · [Parent #1](https://github.com/kburson/aitm/issues/1) · Done

Grok 4.7 passed the [specification](design/metrics.md) and [implementation plan](plan/implementation.md). [Review evidence and dispositions](plan/acceptance.md)

[Delivery checklist](plan/delivery-checklist.md) · [Two clocks, agent cost and verified merges](plan/reconciliation.md)



## Outcome

As a delivery owner, I need to see how long a delivery took and how much work the team performed, so I can compare sequential, parallel and shared execution without counting the same work twice.

[Case study #522](https://github.com/kburson/aitm/issues/522) moved six dependent children together in one implementation worktree. The 1.2028 h board window omitted activity before Dev and after issue closure. Its reconstructed engagement is unsuitable for calibration. Preserve the historical receipts and version each new measure.

## Measures

- **Actual (delivery hours)** measures elapsed time from accepted pickup through verified, communicated completion. Count overlapping activity once and include validation, CI and review waits. Deduct only documented user-only pauses and defined parked or closed gaps. Show gross calendar elapsed, exclusions, approval-to-report and board timestamps separately.
- **Agent Effort (agent-hours)** unions engaged intervals for each independent actor before adding actors. Count coordinator, implementation and independent reviews once each. Exclude unattended waits. Preserve direct, descendant, shared and inclusive scopes. One shared batch with no attributable child intervals leaves child effort unknown.
- **Cost** separates verified bills, provider figures and rate-based estimates. Keep cached input, new input and output subtotals. Each measure has its own source, coverage, cutoff and reason for gaps.
- Average concurrency is comparable effort divided by positive delivery hours over the same population and window. Incremental effort and time saved require a comparable baseline.

## Acceptance

- [x] Demonstrate sequential, parallel, dependent and shared work from automatic pickup through closeout, replay and reporting. Prove numerical results with independent evidence and negative tests.
- [x] Preserve legacy measures, prevent unsupported allocation and prove incomplete evidence cannot silently become zero, verified totals or estimator training data.
- [x] Verify private reporting and board readback with recovery evidence. Hand off separate timing and pricing parity fixtures to #257 and #259. Their deferred hosting scope stays with #1171.
- [x] Complete all twelve children and publish an auditable reconciliation before #523 proceeds. Training sufficiency remains a separate M8 gate.

Build on #866, #1141, #442, #468, #493 and #1182. This backlog admission authorizes planning only. No deployment, billing commitment, release, historical rewrite or live activation is included.

## Delivery order

Parent #1 · P2 · Done · Rank 300. Preliminary estimate **43.5 implementation agent-hours**, the sum of the twelve children. Re-estimate at refinement. Elapsed delivery and additional coordination effort are unknown.

| Story | Deliverable | Agent-hours | Blocked by |
|---|---|---:|---|
| #1200 | Define versioned delivery, effort and cost measures | 3.5 | None |
| #1201 | Calculate epic elapsed time and cumulative effort independently | 4 | #1200 |
| #1202 | Enroll delivery sessions at pickup and recover missed boundaries | 4 | #1200 |
| #1203 | Track worker assignments, handoffs and releases | 3.5 | #1202 |
| #1204 | Declare execution strategy and verify story attribution | 3 | #1203 |
| #1205 | Attribute shared review, integration and validation once | 3.5 | #1201, #1203 |
| #1206 | Reconcile agent usage, pricing and billed cost by assignment | 4 | #1203 |
| #1207 | Reconcile delivery metrics at close and after recovery | 4 | #1204, #1205, #1206 |
| #1208 | Project delivery hours and agent effort to the backlog | 3.5 | #1207 |
| #1209 | Show elapsed time, agent activity and cost in the local viewer | 3.5 | #1207 |
| #1210 | Qualify capture and reporting on representative deliveries | 4 | #1208, #1209 |
| #1211 | Exclude incompatible measurements from effort calibration | 3 | #1207 |

## Execution and evidence

Agree on #1200 first. #1201 and #1202 can then proceed independently. After the roster is available, run #1204, #1205 and #1206 against agreed interfaces as dependencies permit. #1207 integrates these changes. #1208, #1209 and #1211 may proceed in separate worktrees. #1210 compares both reporting paths. Recheck file ownership and record real assignments at pickup. Schedule integration separately if files overlap.

Use isolated unit tests with injected clocks, fakes and synthetic provider receipts first. Restrict integration tests to external API exposure and keep them at or below 8% of automation. Record one shared contribution for common validation. At close, reconcile all twelve scopes, capture independent review evidence and publish the two clocks and cost coverage. The local evidence path must work without #258, a hosted viewer or a public release.

## Live qualification PASS · 2026-12-17

[Three signed runs, raw timing formulas, token totals and controls](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1210/plan/live.md). The private receipt inbox, board adapter and local viewer reconciled. Historical and incomplete runs remain excluded. Billing and whole-epic Actual remain unverified. No production activation, deployment or training approval. All twelve children are Done. #523 retains its separate prerequisites, baseline and training sufficiency gates. The #522 corpus still contributes zero eligible examples.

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

