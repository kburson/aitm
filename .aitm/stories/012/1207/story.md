---
{
  "blocked-by": [
    1204,
    1205,
    1206
  ],
  "blocking": [
    1208,
    1209,
    1211
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/delivery-checklist.md",
    "plan/reviews/claude-b68b9d1a1145.json",
    "plan/reviews/claude-b68b9d1a1145.md",
    "plan/reviews/claude-e2cf77b8d013.json",
    "plan/reviews/claude-e2cf77b8d013.md",
    "retro/delivery.md",
    "retro/signoff.md"
  ],
  "id": 1207,
  "issue": "https://github.com/kburson/aitm/issues/1207",
  "kind": "story",
  "origin": ".aitm/stories/011/1199/story.md",
  "parent": 1199,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Metrics 08] Reconcile delivery metrics at close and after recovery",
  "trips": []
}
---

# [Metrics 08] Reconcile delivery metrics at close and after recovery

[Issue](https://github.com/kburson/aitm/issues/1207)

[GitHub issue #1207](https://github.com/kburson/aitm/issues/1207) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1223](https://github.com/kburson/aitm/pull/1223) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Integrate the capture and reconciliation steps with closeout. Surface missing evidence while it can still be recovered and avoid circular timing around the final response.

Parent #1199 · Done · P2 · M · Preliminary estimate of 4 implementation agent-hours.

**Blocked by** #1204, #1205, #1206

## Acceptance criteria

- [x] Check expected assignments, releases, reviews, usage and validations before close. Record a pending terminal boundary until the final acknowledgment arrives. Seal the report once and replay safely after interruption.
- [x] Require an explicit reconciliation disposition for each metric. Distinguish delivery status from measurement completeness. Explain missing evidence, owner and recovery route without manufacturing hours or dollars.
- [x] Test post-merge reruns after issue closure, absent terminal acknowledgment, unresolved child effort, a missing price and a corrected receipt. Preserve historical versions and prevent duplicate board writes.

## Verification and handoff

Provide a closeout receipt and an operator recovery procedure that verifies source and readback independently.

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

