---
{
  "blocked-by": [
    1208,
    1209
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/delivery-checklist.md",
    "plan/live.md",
    "plan/operational-capture.md",
    "plan/qualification.md",
    "plan/reviews/claude-38338f8a47bf.json",
    "plan/reviews/claude-38338f8a47bf.md",
    "retro/delivery.md",
    "retro/signoff.md"
  ],
  "id": 1210,
  "issue": "https://github.com/kburson/aitm/issues/1210",
  "kind": "story",
  "origin": ".aitm/stories/011/1199/story.md",
  "parent": 1199,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Metrics 11] Qualify capture and reporting on representative deliveries",
  "trips": []
}
---

# [Metrics 11] Qualify capture and reporting on representative deliveries

[Issue](https://github.com/kburson/aitm/issues/1210)

[GitHub issue #1210](https://github.com/kburson/aitm/issues/1210) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1227](https://github.com/kburson/aitm/pull/1227) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Demonstrate automatic capture from pickup through delivery on authorized real work, alongside repeatable controlled cases. Verify results independently of the reporting implementation.

Parent #1199 · Done · P2 · M · Preliminary estimate of 4 implementation agent-hours.

**Blocked by** #1208, #1209

## Acceptance criteria

- [x] Cover sequential work, parallel isolated agents with a handoff, and a shared batch. Include independent review, CI delay, approval during other work, interruption and a post-merge retry. Capture real run identifiers and document any missing scenario.
- [x] Compare independent timestamps and provider receipts with the pinned closeout, board readback and local viewer. Reconcile durations before rounding, verify token arithmetic and distinguish unsupported billing. Keep synthetic and retrospective inputs separate.
- [x] Demonstrate safe replay and an intentionally incomplete capture. Require a gap reason and failed qualification for unsupported claims. Report latency, overlap and unclassified time without inferring savings.

## Verification and handoff

Publish sanitized run evidence, expected-versus-observed values and a pass or hold decision. No public deployment is needed.

At pickup, review the scope, estimate, execution strategy and file ownership. Start with isolated unit tests and controlled clocks or provider fakes. Use integration tests only at external API boundaries. Retain sanitized evidence and document any missing coverage.

## Live qualification PASS · 2026-12-17

[Three signed runs, raw timing formulas, token totals and controls](https://github.com/kburson/aitm/blob/planning/.aitm/stories/012/1210/plan/live.md). The private receipt inbox, board adapter and local viewer reconciled. Historical and incomplete runs remain excluded. Billing and whole-epic Actual remain unverified. No production activation, deployment or training approval.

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

