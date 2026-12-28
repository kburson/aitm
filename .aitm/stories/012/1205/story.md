---
{
  "blocked-by": [
    1201,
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
    "plan/reviews/claude-bd2182ffc2de.json",
    "plan/reviews/claude-bd2182ffc2de.md",
    "retro/delivery.md",
    "retro/signoff.md"
  ],
  "id": 1205,
  "issue": "https://github.com/kburson/aitm/issues/1205",
  "kind": "story",
  "origin": ".aitm/stories/011/1199/story.md",
  "parent": 1199,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Metrics 06] Attribute shared review, integration and validation once",
  "trips": []
}
---

# [Metrics 06] Attribute shared review, integration and validation once

[Issue](https://github.com/kburson/aitm/issues/1205)

[GitHub issue #1205](https://github.com/kburson/aitm/issues/1205) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1221](https://github.com/kburson/aitm/pull/1221) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Represent work spanning multiple children without multiplying its time or cost. Give each shared activity a durable identity, scope and accountable owner.

Parent #1199 · Done · P2 · S · Preliminary estimate of 3.5 implementation agent-hours.

**Blocked by** #1201, #1203

## Acceptance criteria

- [x] Keep shared orchestration and cross-story changes at the narrowest supported common scope. Retain child references without charging them again. Require evidence for any explicit split and conserve the original total.
- [x] Separate hosted CI elapsed time, reviewer engagement and coordinator activity. Distinguish a genuine rerun from a duplicate receipt. Never derive child shares from estimates or equal division.
- [x] Prove an aggregate PR with six children, one reviewer and a CI retry counts review once, counts distinct new work and excludes unattended CI from effort. Exercise nested epics and late evidence.

## Verification and handoff

Provide direct, descendant and inclusive reconciliation with a duplicate rejection trace.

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

