---
{
  "blocked-by": [
    1207
  ],
  "blocking": [
    1210
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/delivery-checklist.md",
    "plan/projection.md",
    "plan/reviews/claude-7de9db0d3d85.json",
    "plan/reviews/claude-7de9db0d3d85.md",
    "plan/reviews/claude-e28386f461e2.json",
    "plan/reviews/claude-e28386f461e2.md",
    "retro/delivery.md",
    "retro/signoff.md"
  ],
  "id": 1208,
  "issue": "https://github.com/kburson/aitm/issues/1208",
  "kind": "story",
  "origin": ".aitm/stories/011/1199/story.md",
  "parent": 1199,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Metrics 09] Project delivery hours and agent effort to the backlog",
  "trips": []
}
---

# [Metrics 09] Project delivery hours and agent effort to the backlog

[Issue](https://github.com/kburson/aitm/issues/1208)

[GitHub issue #1208](https://github.com/kburson/aitm/issues/1208) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1224](https://github.com/kburson/aitm/pull/1224) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Extend the board projection so delivery owners can compare Actual and Agent Effort alongside Cost with distinct coverage and estimate basis.

Parent #1199 · Done · P2 · S · Preliminary estimate of 3.5 implementation agent-hours.

**Blocked by** #1207

## Acceptance criteria

- [x] Define a field mapping for Actual in delivery hours, Agent Effort in agent-hours, Cost with its basis, and coverage per measure. Preserve estimate basis. Identify unsupported or missing fields before writing.
- [x] Stage changes from a pinned report. Preserve the December 15 historical reconstructions and legacy values with provenance. Prevent silent conversion, zero substitution or overwrite by stale reports.
- [x] Verify round-half-even at four decimals from integer durations, independent updates, interrupted writes, conflict handling, replay and rollback in controlled fixtures. Read back the resulting board values.

## Verification and handoff

Deliver a migration preview, field mapping and reconciliation log for #257 and #259. Live activation remains separately scoped.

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

