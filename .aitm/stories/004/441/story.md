---
{
  "blocked-by": [
    438
  ],
  "blocking": [
    444,
    445
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/grok-native-qualification.json",
    "attachments/pr-450-source-review.md",
    "attachments/pr-450-test-mix.json",
    "attachments/timing/435-native-engagement-backfill-20261125-441.json",
    "attachments/trusted-pr-450.json",
    "retro/2026-11-25-delivery-sign-off.md"
  ],
  "id": 441,
  "issue": "https://github.com/kburson/aitm/issues/441",
  "kind": "story",
  "origin": ".aitm/stories/004/426/plan/2026-11-24-agent-effort-cost-implementation-plan.md",
  "parent": 435,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Capture provider-reported Grok Build usage",
  "trips": []
}
---

# Capture provider-reported Grok Build usage

[Issue](https://github.com/kburson/aitm/issues/441)

[GitHub #441](https://github.com/kburson/aitm/issues/441) · [Source plan](https://github.com/kburson/aitm/blob/65951b8f/.aitm/stories/004/426/plan/2026-11-24-agent-effort-cost-implementation-plan.md)

Parent #435. Follow the [#426 implementation plan](https://github.com/kburson/aitm/blob/65951b8f/.aitm/stories/004/426/plan/2026-11-24-agent-effort-cost-implementation-plan.md).

## Acceptance

Normalize per-process and exact retained turn usage. Preserve opaque turn identity, cancellation gaps and native ticks. Qualify supported configured interactive and recovery routes.

## Dependencies

- #438

## Implementation

[PR #450](https://github.com/kburson/aitm/pull/450) contains the portable Grok Build adapter. Exact native evidence, independent review and full-product CI gate delivery.

## Delivery

[PR #450](https://github.com/kburson/aitm/pull/450) merged to `trunk`. GitHub closed #441 and Project 24 read back Done. [Delivery sign-off](retro/2026-11-25-delivery-sign-off.md).

## Refinement

**Size M. Estimate 3 agent-hours.** [Sizing basis and evidence](<../435/plan/2026-11-25-refinement-and-engagement-backfill.md>). [Partial engagement receipt](attachments/timing/435-native-engagement-backfill-20261125-441.json).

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

