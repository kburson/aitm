---
{
  "blocked-by": [
    360
  ],
  "blocking": [],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-11-20-361-first-slot-checkpoint.json",
    "attachments/2026-11-20-361-manual-acceptance.json",
    "attachments/2026-11-20-361-trusted-verifier.json",
    "attachments/2026-11-21-361-grok-activation-review.md",
    "attachments/2026-11-21-361-scheduled-acceptance.json",
    "plan/2026-11-20-361-delivery-plan.md",
    "retro/2026-11-21-361-sign-off.md"
  ],
  "id": 361,
  "issue": "https://github.com/kburson/aitm/issues/361",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/2026-11-16-133-decomposition.md",
  "parent": 356,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Schedule the category-shard full sweep",
  "trips": []
}
---

# Schedule the category-shard full sweep

[Issue](https://github.com/kburson/aitm/issues/361)

[GitHub issue #361](https://github.com/kburson/aitm/issues/361) · [Parent #356](../356/story.md) · [Decomposition](../../001/133/plan/2026-11-16-133-decomposition.md)

Project 24 Rank 610. Priority P2. Size S.

Schedule the category-shard full sweep delivered by #360.

## Development

One scheduled workflow runs that sweep. Pull-request test selection, merge holds, workspace pause, and the failure flag stay outside this story. The flag epic is #362. It watches a scheduled run and does not block this story.

Stay blocked until #360 is accepted.

## Acceptance criteria

- Add one scheduled trigger to the accepted #360 workflow on the default branch, with a recorded cadence, overlap policy and a way to disable just the scheduled trigger.
- Observe a real schedule-triggered run. Record expected slot, actual registration and start times, exact source, shard receipts and the aggregate verdict. A manual rehearsal can prove execution wiring.
- Identify how a maintainer recognizes a missed or incomplete slot and finds the corresponding run or absence of one. Leave failure flag, merge hold and workspace pause to their own scope.

[Delivery plan](plan/2026-11-20-361-delivery-plan.md).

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

