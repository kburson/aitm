---
{
  "blocked-by": [],
  "blocking": [
    1201,
    1202
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/delivery-checklist.md",
    "plan/reviews/claude-f7fca23dc46f.json",
    "plan/reviews/claude-f7fca23dc46f.md",
    "plan/reviews/pr-084fd6994cb1-5.json",
    "plan/reviews/pr-084fd6994cb1-5.md",
    "plan/reviews/pr-40db3ef9d5e0-4.json",
    "plan/reviews/pr-40db3ef9d5e0-4.md",
    "plan/reviews/pr-5c3aa8dc0c92-3.json",
    "plan/reviews/pr-5c3aa8dc0c92-3.md",
    "plan/reviews/pr-abd2807e8790-1.json",
    "plan/reviews/pr-abd2807e8790-2.json",
    "plan/reviews/pr-abd2807e8790-2.md",
    "retro/delivery.md",
    "retro/signoff.md"
  ],
  "id": 1200,
  "issue": "https://github.com/kburson/aitm/issues/1200",
  "kind": "story",
  "origin": ".aitm/stories/011/1199/story.md",
  "parent": 1199,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Metrics 01] Define versioned delivery, effort and cost measures",
  "trips": []
}
---

# [Metrics 01] Define versioned delivery, effort and cost measures

[Issue](https://github.com/kburson/aitm/issues/1200)

[GitHub issue #1200](https://github.com/kburson/aitm/issues/1200) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1212](https://github.com/kburson/aitm/pull/1212) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Give Core, Usage, GitHub and the viewer a common definition for every displayed duration and cost. Publish the contract, migration mapping and executable numerical examples before changing producers.

Parent #1199 · Done · P2 · S · Preliminary estimate of 3.5 implementation agent-hours.

**Blocked by** None

## Acceptance criteria

- [x] Define actor, attempt, assignment, phase, user-only pause, parking, reopen, shared activity and terminal acknowledgment boundaries. Store integer UTC durations with explicit units, provenance and version.
- [x] Specify calendar, net delivery, assignment, engagement, unattended waits and cost independently. Union intersecting exclusions. Deduct no user pause while other work continues. Preserve legacy Delivery v1 and effort without relabeling them.
- [x] Show the same six one-hour tasks sequentially and concurrently. Expect 6 h versus 1 h delivery and 6 agent-hours in either case. Define rounding, coverage, unknown, evidenced zero and safe ratios.

## Verification and handoff

Publish versioned examples and a consumer compatibility matrix against #866 and #1141.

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

