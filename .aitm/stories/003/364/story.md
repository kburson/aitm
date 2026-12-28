---
{
  "blocked-by": [],
  "blocking": [
    365
  ],
  "children": [],
  "estimate": null,
  "expansions": [],
  "files": [
    "attachments/2026-11-21-364-storage-examples.json",
    "plan/2026-11-21-364-advisory-store-contract.md",
    "plan/2026-11-21-364-delivery-plan.md",
    "retro/2026-11-21-364-sign-off.md"
  ],
  "id": 364,
  "issue": "https://github.com/kburson/aitm/issues/364",
  "kind": "spike",
  "origin": ".aitm/stories/001/133/plan/2026-11-16-133-decomposition.md",
  "parent": 362,
  "schema": "aitm.story/v1",
  "state": "done",
  "title": "[Spike] Find where a person and an agent can read one flag",
  "trips": []
}
---

# [Spike] Find where a person and an agent can read one flag

[Issue](https://github.com/kburson/aitm/issues/364)

[GitHub issue #364](https://github.com/kburson/aitm/issues/364) · [Parent #362](../362/story.md) · [Decomposition](../../001/133/plan/2026-11-16-133-decomposition.md)

Project 24 Rank 640. Priority P2. Size S.

Choose one durable location for the warning that a person can inspect and an agent can query. Evaluate a dedicated GitHub issue with one versioned record and a generated summary as the leading candidate.

## Acceptance

- Specify how the publisher binds the target, which permissions it needs, and how readers access it. Restrict publication to the one advisory record. Keep the publisher outside the sweep workflow and outside merge and workspace authority.
- Define exact fields for active and clear results, evidence link and UTC time, the persisted #363 ordering watermark, and the response when the record is uninitialized, unavailable or invalid. Keep the decision and watermark in one update.
- Deliver the research receipt via a PR to `planning` with independent Grok PR review on the current candidate before merge. #365 reconciles the storage and evidence contracts at JIT.

[Delivery plan](plan/2026-11-21-364-delivery-plan.md).

[Research receipt](plan/2026-11-21-364-advisory-store-contract.md) and [evidence](attachments/2026-11-21-364-storage-examples.json).

[Delivery sign-off](retro/2026-11-21-364-sign-off.md).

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

