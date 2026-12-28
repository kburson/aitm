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
    "attachments/claude-native-qualification.json",
    "attachments/pr-449-source-review.md",
    "attachments/pr-449-test-mix.json",
    "attachments/timing/435-native-engagement-backfill-20261125-440.json",
    "attachments/trusted-pr-449.json",
    "retro/2026-11-25-delivery-sign-off.md"
  ],
  "id": 440,
  "issue": "https://github.com/kburson/aitm/issues/440",
  "kind": "story",
  "origin": ".aitm/stories/004/426/plan/2026-11-24-agent-effort-cost-implementation-plan.md",
  "parent": 435,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Capture provider-reported Claude Code usage",
  "trips": []
}
---

# Capture provider-reported Claude Code usage

[Issue](https://github.com/kburson/aitm/issues/440)

[GitHub #440](https://github.com/kburson/aitm/issues/440) · [Source plan](https://github.com/kburson/aitm/blob/65951b8f/.aitm/stories/004/426/plan/2026-11-24-agent-effort-cost-implementation-plan.md)

Parent #435. Follow the [#426 implementation plan](https://github.com/kburson/aitm/blob/65951b8f/.aitm/stories/004/426/plan/2026-11-24-agent-effort-cost-implementation-plan.md).

## Acceptance

Normalize per-result usage, deduplicated finalized requests, cache fields and partial cancelled results. Qualify supported configured interactive and recovery routes.

## Dependencies

- #438

## Implementation

[PR #449](https://github.com/kburson/aitm/pull/449) contains the Claude Code usage adapter. Independent review and native qualification passed on the candidate. Hosted CI and the full product unit-test gate precede merge.

## Delivery

[PR #449](https://github.com/kburson/aitm/pull/449) merged to `trunk`. GitHub closed #440 and Project 24 read back Done. [Delivery sign-off](retro/2026-11-25-delivery-sign-off.md).

## Refinement

**Size M. Estimate 2.5 agent-hours.** [Sizing basis and evidence](<../435/plan/2026-11-25-refinement-and-engagement-backfill.md>). [Partial engagement receipt](attachments/timing/435-native-engagement-backfill-20261125-440.json).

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

