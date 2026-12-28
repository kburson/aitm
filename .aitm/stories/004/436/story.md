---
{
  "blocked-by": [],
  "blocking": [
    437,
    438
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/pr-446-source-review.md",
    "attachments/pr-446-test-mix.json",
    "attachments/timing/435-native-engagement-backfill-20261125-436.json",
    "attachments/trusted-pr-446.json",
    "retro/2026-11-24-delivery-sign-off.md"
  ],
  "id": 436,
  "issue": "https://github.com/kburson/aitm/issues/436",
  "kind": "story",
  "origin": ".aitm/stories/004/426/plan/2026-11-24-agent-effort-cost-implementation-plan.md",
  "parent": 435,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Portable receipt schema and transactional store",
  "trips": []
}
---

# Portable receipt schema and transactional store

[Issue](https://github.com/kburson/aitm/issues/436)

[GitHub #436](https://github.com/kburson/aitm/issues/436) · [Source plan](https://github.com/kburson/aitm/blob/65951b8f/.aitm/stories/004/426/plan/2026-11-24-agent-effort-cost-implementation-plan.md)

Parent #435. Follow the [#426 implementation plan](https://github.com/kburson/aitm/blob/65951b8f/.aitm/stories/004/426/plan/2026-11-24-agent-effort-cost-implementation-plan.md).

## Acceptance

Version strict portable receipt and enrollment types. Persist immutable attempts and exact evidence, idempotent replay, pending delivery, valid revision refinement, and conflict isolation. Verify restart, concurrent replay, and rollback.

## Initial implementation

The initial work is scoped to the portable Python API and local project state. Provider capture, user-facing commands, and release qualification are follow-on stories.

## Draft implementation

[PR #446](https://github.com/kburson/aitm/pull/446) covers #436 and #437. The initial Python API passed 20 focused tests on macOS and Linux. The PR is open as a draft.

## Delivery

[PR #446](https://github.com/kburson/aitm/pull/446) merged to `trunk`. GitHub closed this story and Project 24 read back Done. [Delivery sign-off](retro/2026-11-24-delivery-sign-off.md).

## Refinement

**Size M. Estimate 2 agent-hours.** [Sizing basis and evidence](<../435/plan/2026-11-25-refinement-and-engagement-backfill.md>). [Partial engagement receipt](attachments/timing/435-native-engagement-backfill-20261125-436.json).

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

