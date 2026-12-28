---
{
  "blocked-by": [
    436,
    437
  ],
  "blocking": [
    439,
    440,
    441
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/pr-447-source-review.md",
    "attachments/pr-447-test-mix.json",
    "attachments/timing/435-native-engagement-backfill-20261125-438.json",
    "attachments/trusted-pr-447.json",
    "retro/2026-11-24-delivery-sign-off.md"
  ],
  "id": 438,
  "issue": "https://github.com/kburson/aitm/issues/438",
  "kind": "story",
  "origin": ".aitm/stories/004/426/plan/2026-11-24-agent-effort-cost-implementation-plan.md",
  "parent": 435,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Session-scoped capture and exact-recovery interface",
  "trips": []
}
---

# Session-scoped capture and exact-recovery interface

[Issue](https://github.com/kburson/aitm/issues/438)

[GitHub #438](https://github.com/kburson/aitm/issues/438) · [Source plan](https://github.com/kburson/aitm/blob/65951b8f/.aitm/stories/004/426/plan/2026-11-24-agent-effort-cost-implementation-plan.md)

Parent #435. Follow the [#426 implementation plan](https://github.com/kburson/aitm/blob/65951b8f/.aitm/stories/004/426/plan/2026-11-24-agent-effort-cost-implementation-plan.md).

## Acceptance

Expose a bounded Python interface around already-installed provider harnesses and exact recovery. Capture terminal outcomes independently from exit status. Keep sandbox defaults and sign-in intact.

## Dependencies

- #436
- #437

## Implementation

[PR #447](https://github.com/kburson/aitm/pull/447) contains the shared capture and exact-recovery interface. Provider-specific adapters remain in #439–#441.

## Delivery

[PR #447](https://github.com/kburson/aitm/pull/447) merged to `trunk`. GitHub closed #438 and Project 24 read back Done. [Delivery sign-off](retro/2026-11-24-delivery-sign-off.md).

## Refinement

**Size M. Estimate 2.5 agent-hours.** [Sizing basis and evidence](<../435/plan/2026-11-25-refinement-and-engagement-backfill.md>). [Partial engagement receipt](attachments/timing/435-native-engagement-backfill-20261125-438.json).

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

