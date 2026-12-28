---
{
  "blocked-by": [
    365
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-11-22-366-live-check.json",
    "attachments/2026-11-22-366-trusted-pr-421.json",
    "plan/2026-11-21-366-delivery-plan.md",
    "plan/2026-11-22-366-checkpoint.md",
    "retro/2026-11-22-366-sign-off.md"
  ],
  "id": 366,
  "issue": "https://github.com/kburson/aitm/issues/366",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/2026-11-16-133-decomposition.md",
  "parent": 362,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Show the scheduled-failure flag when it is checked",
  "trips": []
}
---

# Show the scheduled-failure flag when it is checked

[Issue](https://github.com/kburson/aitm/issues/366)

[GitHub issue #366](https://github.com/kburson/aitm/issues/366) · [Parent #362](../362/story.md) · [Decomposition](../../001/133/plan/2026-11-16-133-decomposition.md)

Project 24 Rank 660. Priority P2. Size S.

Provide a read-only check of the flag delivered by #365 for both a person and an agent. Begin development after #365 is delivered.

## Acceptance

- Show the exact failing attempt and timestamp when active, a clear statement when clear, and a distinct unavailable result for unreadable, invalid or uninitialized state. Human and machine output share one validated record and document its as-of time.
- Exercise all three results with an isolated record and verify the deployed check against an authentic scheduled run.
- Deliver the PR to `trunk` with canonical CI, trusted verification and an independent Grok PR review on the current candidate before merging. Record readback and replay evidence for epic acceptance.

[Delivery plan](plan/2026-11-21-366-delivery-plan.md).

[Pickup and test checkpoint](plan/2026-11-22-366-checkpoint.md).

[Verified delivery and sign-off](retro/2026-11-22-366-sign-off.md).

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

