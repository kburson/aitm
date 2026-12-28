---
{
  "blocked-by": [
    363,
    364
  ],
  "blocking": [
    366
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-11-21-365-trusted-draft-pr-419.json",
    "attachments/2026-11-22-365-activation.json",
    "attachments/2026-11-22-365-trusted-pr-419.json",
    "plan/2026-11-21-365-delivery-plan.md",
    "plan/2026-11-21-365-jit-and-test.md",
    "plan/2026-11-22-365-account-token-spike.md",
    "plan/2026-11-22-365-actions-token-amendment.md",
    "retro/2026-11-22-365-sign-off.md"
  ],
  "id": 365,
  "issue": "https://github.com/kburson/aitm/issues/365",
  "kind": "story",
  "origin": ".aitm/stories/001/133/plan/2026-11-16-133-decomposition.md",
  "parent": 362,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "Record the scheduled-failure flag",
  "trips": []
}
---

# Record the scheduled-failure flag

[Issue](https://github.com/kburson/aitm/issues/365)

[GitHub issue #365](https://github.com/kburson/aitm/issues/365) · [Parent #362](../362/story.md) · [Decomposition](../../001/133/plan/2026-11-16-133-decomposition.md)

Project 24 Rank 650. Priority P2. Size S.

Publish one durable advisory from the authenticated scheduled sweep into the store specified by #364. Begin development after both #363 and #364 receipts are accepted and their ordering and storage contracts agree.

## Acceptance

- A qualifying failure sets or refreshes the alert with the exact attempt and time. A distinct later verified scheduled success clears it. Duplicate, stale, unrelated, cancelled or incomplete events preserve the last verified decision.
- Reconcile from authenticated Actions history. Serialize the two publication triggers and retain the ordering watermark on clear. Fail safely on incomplete history, store errors and ambiguous writes. Verify deterministic replay using an isolated record.
- Bind the publisher to the one advisory store outside the sweep workflow. Verify the deployed record against authentic scheduled history and document recovery for missed updates.
- Deliver the PR to `trunk` with canonical CI, trusted verification and an independent Grok PR review on the current candidate before merging. #366 begins after verified delivery.

[Delivery plan](plan/2026-11-21-365-delivery-plan.md).

[Pickup and candidate verification](plan/2026-11-21-365-jit-and-test.md).

[Owner-approved Actions token amendment](plan/2026-11-22-365-actions-token-amendment.md).

[Verified delivery and sign-off](retro/2026-11-22-365-sign-off.md).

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

