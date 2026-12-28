---
{
  "blocked-by": [
    1200
  ],
  "blocking": [
    1205
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/delivery-checklist.md",
    "plan/reproduction.md",
    "plan/reviews/claude-5c4e61783d6a.json",
    "plan/reviews/claude-5c4e61783d6a.md",
    "plan/reviews/claude-63b16e15c184.json",
    "plan/reviews/claude-63b16e15c184.md",
    "retro/delivery.md",
    "retro/signoff.md"
  ],
  "id": 1201,
  "issue": "https://github.com/kburson/aitm/issues/1201",
  "kind": "story",
  "origin": ".aitm/stories/011/1199/story.md",
  "parent": 1199,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Metrics 02] Calculate epic elapsed time and cumulative effort independently",
  "trips": []
}
---

# [Metrics 02] Calculate epic elapsed time and cumulative effort independently

[Issue](https://github.com/kburson/aitm/issues/1201)

[GitHub issue #1201](https://github.com/kburson/aitm/issues/1201) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1217](https://github.com/kburson/aitm/pull/1217) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Implement the contract in the timing reducers and shared reporting projection. Prevent overlapping child delivery windows from inflating parent elapsed time.

Parent #1199 · Done · P2 · M · Preliminary estimate of 4 implementation agent-hours.

**Blocked by** #1200

## Acceptance criteria

- [x] Compute one parent delivery window per cycle. Keep queue, approval and reopened gaps independently auditable. A parent starting before its children and reporting after them retains both boundaries.
- [x] Merge overlaps per actor across nested membership and sum distinct actors. De-duplicate receipt IDs. Reject contradictory attribution and repeated or cyclic membership. Keep missing child allocation separate from verified parent activity.
- [x] Prove three waves of two one-hour workers yield 3 h elapsed and 6 agent-hours. Six simultaneous workers plus a concurrent half-hour coordinator yield 1 h and 6.5 agent-hours. Cover empty, partial and zero-duration cases.

## Verification and handoff

Retain before/after reducer fixtures, including shared #522-style status windows and replay of the legacy result.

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

