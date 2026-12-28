---
{
  "blocked-by": [
    1202
  ],
  "blocking": [
    1204,
    1205,
    1206
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "plan/delivery-checklist.md",
    "plan/reviews/claude-13a0ecb03021.json",
    "plan/reviews/claude-13a0ecb03021.md",
    "retro/delivery.md",
    "retro/signoff.md"
  ],
  "id": 1203,
  "issue": "https://github.com/kburson/aitm/issues/1203",
  "kind": "story",
  "origin": ".aitm/stories/011/1199/story.md",
  "parent": 1199,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Metrics 04] Track worker assignments, handoffs and releases",
  "trips": []
}
---

# [Metrics 04] Track worker assignments, handoffs and releases

[Issue](https://github.com/kburson/aitm/issues/1203)

[GitHub issue #1203](https://github.com/kburson/aitm/issues/1203) · [Parent #1199](https://github.com/kburson/aitm/issues/1199) · Done

[Delivery checklist](plan/delivery-checklist.md)

[Linked PR #1219](https://github.com/kburson/aitm/pull/1219) · [Delivery, activity and signoff](retro/delivery.md)

## Outcome

Give the coordinator a durable roster of who owned each piece of work and when. Bind isolated worktrees where present and represent shared or worktree-free activity explicitly.

Parent #1199 · Done · P2 · S · Preliminary estimate of 3.5 implementation agent-hours.

**Blocked by** #1202

## Acceptance criteria

- [x] Persist stable pseudonymous actor, role, parent, story, assignment, attempt, workspace reference and handoff lineage. Track start, suspend, resume, release, retry and abandonment.
- [x] Distinguish assignment occupancy from engagement. Preserve waits, unclassified gaps and concurrent workers. Prevent a single actor being charged twice across reassignment.
- [x] Test reassignment after failure, an isolated branch merging into a successor, review with no worktree and a late release after restart. Verify original timestamps survive replay.

## Verification and handoff

Produce a synthetic roster and a trace from each reported interval to its assignment.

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

