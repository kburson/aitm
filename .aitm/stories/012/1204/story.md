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
    "plan/replay.md",
    "plan/reviews/claude-2a5eac677b89.json",
    "plan/reviews/claude-2a5eac677b89.md",
    "plan/reviews/claude-31da6199d547.json",
    "plan/reviews/claude-31da6199d547.md",
    "plan/reviews/claude-bf99c195543e.json",
    "plan/reviews/claude-bf99c195543e.md",
    "retro/delivery.md",
    "retro/signoff.md"
  ],
  "id": 1204,
  "issue": "https://github.com/kburson/aitm/issues/1204",
  "kind": "story",
  "origin": ".aitm/stories/011/1199/story.md",
  "parent": 1199,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Metrics 05] Declare execution strategy and verify story attribution",
  "trips": []
}
---

# [Metrics 05] Declare execution strategy and verify story attribution

[Issue](https://github.com/kburson/aitm/issues/1204)

[GitHub issue #1204](https://github.com/kburson/aitm/issues/1204) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1220](https://github.com/kburson/aitm/pull/1220) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Make each epic plan declare its execution order and isolation boundaries. Compare the planned assignments with the observed delivery record at close.

Parent #1199 · Done · P2 · S · Preliminary estimate of 3 implementation agent-hours.

**Blocked by** #1203

## Acceptance criteria

- [x] Record dependency order, parallel groups, owners, integration points, shared tests and review allocation before pickup. Allow a documented change in strategy with an effective time.
- [x] Classify sequential work, isolated parallel workers, staged handoffs and shared batch implementation using actual assignments. Matching board transitions, branches and PR membership alone prove no independent effort.
- [x] Replay six dependent children in one worktree and six isolated workers with identical board timestamps. Only the second qualifies for independent allocation when supported by engagement evidence.

## Verification and handoff

Include a plan template and discrepancy report showing which child allocations must remain unknown.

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

