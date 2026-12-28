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
    "plan/reviews/claude-942ad693c30a.json",
    "plan/reviews/claude-942ad693c30a.md",
    "retro/delivery.md",
    "retro/signoff.md"
  ],
  "id": 1209,
  "issue": "https://github.com/kburson/aitm/issues/1209",
  "kind": "story",
  "origin": ".aitm/stories/011/1199/story.md",
  "parent": 1199,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Metrics 10] Show elapsed time, agent activity and cost in the local viewer",
  "trips": []
}
---

# [Metrics 10] Show elapsed time, agent activity and cost in the local viewer

[Issue](https://github.com/kburson/aitm/issues/1209)

[GitHub issue #1209](https://github.com/kburson/aitm/issues/1209) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1225](https://github.com/kburson/aitm/pull/1225) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Present the metrics side by side with an inspectable timeline that explains where wall time went. Keep implementation local and private.

Parent #1199 · Done · P2 · S · Preliminary estimate of 3.5 implementation agent-hours.

**Blocked by** #1207

## Acceptance criteria

- [x] Display gross and net delivery, agent-hours, actor lanes, waits, reviews, CI and shared work on one time axis. Distinguish direct and inclusive scope, measurement quality, estimate basis, and cost type.
- [x] Expose formulas, contributing intervals, cutoff and gap reasons. Calculate average concurrency only for matching complete scopes and positive duration. Make no speedup or extra-cost claim without a comparable baseline.
- [x] Exercise sequential and parallel examples, one shared batch, unassigned intervals, late prices and unknown effort. Check keyboard access and that sanitized output contains no raw session data.

## Verification and handoff

Provide deterministic local previews and parity fixtures for #257 and #259 without requiring hosting.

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

